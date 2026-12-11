"""Exact full-award DCOPF with reusable daily RHS updates.

The course's monolithic model constructs every constraint. We transfer its
matrix unchanged to Gurobi and update only Team 07's nodal demand. Allocation
and scorer attribution are deliberately left to the independent batch API.
"""
from collections import Counter
from functools import cached_property, lru_cache
from pathlib import Path

import gurobipy as gp
import numpy as np
from scipy.sparse import csc_matrix, csr_matrix

from ercot_game.batch_evaluation import _scaled_plan, collect_csv_submissions, load_scoring_rules
from tools.activsg2000 import dcopf
from tools.activsg2000.plan_adapter import normalize_plan_for_adapter, _student_generators
from .inputs import ARTIFACT, RULES, HOURS, TOTAL, rival_files


@lru_cache(maxsize=1)
def rules():
    return load_scoring_rules(RULES, artifact_dir=ARTIFACT, horizon=HOURS)


class FullAwardInfeasible(ValueError):
    def __init__(self, day, coefficients=None, lower=None):
        self.day = day
        self.coefficients, self.lower = coefficients, lower
        super().__init__(f"representative day {day + 1} is infeasible at full award")


class DailyLP:
    def __init__(self, prepared, assets, loads, buses, day, env, certificates=False):
        self.day = day
        periods = [(b, g, lines) for b, g, lines, _ in prepared]
        fixed = [inj for _, _, _, inj in prepared]
        state = dcopf.solve_dcopf_horizon(
            periods=periods, storage_assets=assets, fixed_injection_mw_by_period=fixed,
            owner_load_mw_by_team={team: (load,) * 24 for team, load in loads.items()},
            base_mva=100, terminal_soc_policy="exact_half", _return_model=True,
        )
        lp = state._highs.getLp()
        sp = lp.a_matrix_
        values = (sp.value_, sp.index_, sp.start_)
        shape = (lp.num_row_, lp.num_col_)
        if str(sp.format_) == "MatrixFormat.kColwise":
            matrix = csc_matrix(values, shape=shape).tocsr()
        else:
            matrix = csr_matrix(values, shape=shape)
        model = self.model = gp.Model(env=env)
        model.Params.Threads = 1
        model.Params.DualReductions = 0
        model.Params.Method = 2
        model.Params.TimeLimit = 45 if certificates else 180
        model.Params.FeasibilityTol = 1e-8
        model.Params.OptimalityTol = 1e-8
        self.certificates = certificates
        if certificates:
            model.Params.InfUnbdInfo = 1
        x = model.addMVar(lp.num_col_, lb=lp.col_lower_, ub=lp.col_upper_, obj=lp.col_cost_)
        lower, upper = np.asarray(lp.row_lower_), np.asarray(lp.row_upper_)
        eq = np.flatnonzero(lower == upper)
        le = np.flatnonzero((lower != upper) & np.isfinite(upper))
        ge = np.flatnonzero((lower != upper) & np.isfinite(lower))
        equality = model.addMConstr(matrix[eq], x, "=", upper[eq])
        model.addMConstr(matrix[le], x, "<", upper[le])
        model.addMConstr(matrix[ge], x, ">", lower[ge])
        model.update()
        index = np.searchsorted(eq, [[state._balance_row_indices[t, b] for b in buses] for t in range(24)])
        self.rows = equality[index.ravel()].tolist()
        self.balance_all_indices = np.searchsorted(eq, list(state._balance_row_indices.values()))
        self.balance_probe_indices = index.ravel()
        self.base = upper[eq[index]].copy()
        self.previous = None
        self.feasibility = None

    def _phase_one(self, mw):
        """Minimize nodal balance slack; a positive optimum separates this load."""
        if self.feasibility is None:
            phase = self.model.copy()
            phase.setObjective(0.)
            constraints = phase.getConstrs()
            for i in self.balance_all_indices:
                row = constraints[i]
                phase.addVar(obj=1., column=gp.Column([1.],[row]))
                phase.addVar(obj=1., column=gp.Column([-1.],[row]))
            phase.Params.Method = 2
            phase.Params.BarHomogeneous = 1
            phase.Params.Crossover = 0
            phase.Params.TimeLimit = 90
            phase.Params.NumericFocus = 1
            self.feasibility = (phase, [constraints[i] for i in self.balance_probe_indices])
        phase, rows = self.feasibility
        phase.setAttr("RHS",rows,(self.base+mw).ravel())
        phase.optimize()
        if phase.Status != gp.GRB.OPTIMAL:
            return
        if phase.ObjVal > 1e-3:
            # v(x) is convex and v(y)=0 for any physically feasible y.
            # Hence v(x) + g·(y−x) <= 0 is necessary for feasibility.
            a = -np.asarray(phase.getAttr("Pi",rows)).reshape(24,len(mw)).sum(axis=0)
            scale = float(np.max(np.abs(a)))
            if scale > 1e-10:
                raise FullAwardInfeasible(self.day,a/scale,float(a@mw+phase.ObjVal)/scale)
            raise FullAwardInfeasible(self.day)

    def close(self):
        if self.feasibility is not None:
            self.feasibility[0].dispose()
        self.model.dispose()

    def solve(self, mw, *, phase1_first=False):
        if self.previous is None:
            updates = np.arange(len(mw))
        else:
            updates = np.flatnonzero(mw != self.previous)
        if len(updates):
            indices = (np.arange(24)[:, None] * len(mw) + updates).ravel()
            self.model.setAttr("RHS", [self.rows[i] for i in indices], (self.base[:, updates] + mw[updates]).ravel())
        fresh = self.previous is None
        self.previous = mw.copy()
        if fresh and phase1_first:
            self.model.update()
            self._phase_one(mw)
        self.model.optimize()
        status = self.model.Status
        if self.certificates and status == gp.GRB.TIME_LIMIT:
            # Some award-frozen grids sit right on a congested corner.
            # Retry a stalled barrier with simplex, or a stalled simplex
            # with the homogeneous barrier variant, before calling it unresolved.
            self._phase_one(mw)
            was_barrier = self.model.Params.Method == 2
            self.model.reset()
            self.model.Params.Method = 1 if was_barrier else 2
            self.model.Params.BarHomogeneous = 1
            self.model.Params.NumericFocus = 2
            self.model.Params.TimeLimit = 90
            self.model.optimize()
            status = self.model.Status
        if status == gp.GRB.INFEASIBLE:
            self.model.Params.Method = 1
            if self.certificates:
                try:
                    dual = self.model.getAttr("FarkasDual", self.rows)
                except (gp.GurobiError, AttributeError):
                    # A barrier-based infeasibility conclusion does not
                    # always leave a simplex certificate for the caller.
                    self.model.reset()
                    self.model.optimize()
                    if self.model.Status != gp.GRB.INFEASIBLE:
                        raise RuntimeError(f"day {self.day+1}: inconsistent infeasibility statuses")
                    dual = self.model.getAttr("FarkasDual", self.rows)
                pi = np.asarray(dual).reshape(24, len(mw)).sum(axis=0)
                scale = float(np.max(np.abs(pi)))
                if scale > 1e-10 and self.model.FarkasProof / scale > 1e-5:
                    raise FullAwardInfeasible(self.day, pi/scale,
                                              float(pi @ mw + self.model.FarkasProof)/scale)
            raise FullAwardInfeasible(self.day)
        if status != gp.GRB.OPTIMAL:
            raise RuntimeError(f"day {self.day + 1}: Gurobi status {status}")
        self.model.Params.Method = 1  # warm-start the basis after the initial crossover
        pi = np.array(self.model.getAttr("Pi", self.rows)).reshape(24, len(mw))
        return np.clip(pi, 0, rules().energy_price_cap_per_mwh)


class FieldDispatch:
    def __init__(self, path: Path, buses, *, fractions=None, certificates=False, phase1_first=False):
        rival_files(path)
        collection = collect_csv_submissions(
            path, horizon=HOURS, default_generator_cost_per_mwh=rules().default_generator_cost_per_mwh,
            max_generator_to_connection_ratio=rules().max_generator_to_connection_ratio,
            max_team_connection_capacity_mw=TOTAL,
        )
        if len(collection.accepted) != 9 or collection.rejected:
            raise ValueError(f"invalid rival inputs at {path}: {collection.rejected}")
        self.buses = buses
        self.certificates = certificates
        self.phase1_first = phase1_first
        self.loads, self.assets = {}, []
        self.gen = []
        for record in sorted(collection.accepted, key=lambda r: r.team_id):
            plan = record.submission.plan
            if fractions:
                plan = _scaled_plan(plan, fractions.get(record.team_id, {}))
            plan = normalize_plan_for_adapter(plan, horizon=HOURS)
            connections = {c.connection_id: c for c in plan.connections}
            load = Counter()
            for c in plan.connections:
                if c.profile and any(abs(v - 1) > 1e-12 for v in c.profile):
                    raise ValueError("expected flat site CSV loads")
                load[c.bus_id] += c.capacity_mw
            if fractions is None and abs(load.total() - TOTAL) > 1e-5:
                raise ValueError(f"expected {TOTAL} MW for {plan.team_id}")
            self.loads[plan.team_id] = load
            self.gen.extend(_student_generators(
                sorted(plan.generators, key=lambda g: g.generator_id), connections, load,
                id_prefix=(plan.team_id,),
            ))
            for s in plan.storages:
                self.assets.append(dcopf.StorageDispatchAsset(
                    storage_id=f"{plan.team_id}:{s.storage_id}", team_id=plan.team_id,
                    bus_id=connections[s.connection_id].bus_id, power_mw=s.power_mw,
                    energy_mwh=s.energy_mwh, initial_soc_mwh=s.energy_mwh / 2,
                ))
        self.demand = sum(self.loads.values(), Counter())
        self.days = {}
        self.env = gp.Env(empty=True)
        self.env.setParam("OutputFlag", 0)
        self.env.start()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, value, traceback):
        for lp in self.days.values():
            lp.close()
        self.env.dispose()

    @cached_property
    def artifact(self):
        return dcopf.load_prepared_artifact(ARTIFACT)

    def _day(self, day):
        if day not in self.days:
            prepared = [dcopf._prepared_period_inputs(
                ARTIFACT, self.artifact, period_index=t, additional_demand_mw_by_bus=self.demand,
                additional_generators=tuple(self.gen), validate_artifact=False,
            ) for t in range(day * 24, (day + 1) * 24)]
            self.days[day] = DailyLP(prepared, self.assets, self.loads, self.buses, day, self.env, self.certificates)
        return self.days[day]

    def solve(self, mw):
        values = [None] * 5
        for day in (4, 1, 0, 2, 3):  # stress day first, return in chronological order
            values[day] = self._day(day).solve(mw, phase1_first=self.phase1_first and day == 4)
        return np.concatenate(values)
