"""Warm Gurobi daily LPs, retaining course matrices and score attribution.

The hook replaces only the numerical horizon optimizer of the imported adapter
within one worker. Plan normalization, model construction, generator tie-breaks,
team attribution and scoring stay on the course implementation.
"""
from contextlib import contextmanager

import gurobipy as gp
import numpy as np
from scipy.sparse import csc_matrix, csr_matrix

from tools.activsg2000 import dcopf, plan_adapter

from ..w3s1_miqp.inputs import TEAM


class WarmDay:
    def __init__(self, prepared, storage, owners, candidate_buses, env):
        self.state = state = dcopf.solve_dcopf_horizon(
            periods=[(b,g,l) for b,g,l,_ in prepared],
            fixed_injection_mw_by_period=[fixed for _,_,_,fixed in prepared],
            owner_load_mw_by_team=owners,storage_assets=storage,base_mva=100,
            terminal_soc_policy="exact_half",_return_model=True,
        )
        lp = state._highs.getLp()
        mat = lp.a_matrix_
        triplet = (mat.value_,mat.index_,mat.start_)
        shape = (lp.num_row_,lp.num_col_)
        mat = (csc_matrix(triplet,shape=shape).tocsr() if str(mat.format_) == "MatrixFormat.kColwise"
               else csr_matrix(triplet,shape=shape))
        self.model = model = gp.Model(env=env)
        model.Params.Threads = 1
        model.Params.DualReductions = 0
        model.Params.Method = 2
        model.Params.TimeLimit = 45
        model.Params.FeasibilityTol = 1e-8
        model.Params.OptimalityTol = 1e-8
        self.x = model.addMVar(lp.num_col_,lb=lp.col_lower_,ub=lp.col_upper_,obj=lp.col_cost_)
        lo, hi = np.asarray(lp.row_lower_),np.asarray(lp.row_upper_)
        eq = np.flatnonzero(lo == hi)
        le = np.flatnonzero((lo != hi) & np.isfinite(hi))
        ge = np.flatnonzero((lo != hi) & np.isfinite(lo))
        self.equal = model.addMConstr(mat[eq],self.x,"=",hi[eq])
        model.addMConstr(mat[le],self.x,"<",hi[le])
        model.addMConstr(mat[ge],self.x,">",lo[ge])
        model.update()
        self.equal_index = {r:i for i,r in enumerate(eq)}
        eq_rows = self.equal.tolist()
        self.updates = [(t,b,eq_rows[self.equal_index[state._balance_row_indices[t,b]]],
                         hi[state._balance_row_indices[t,b]])
                        for t in range(len(prepared)) for b in candidate_buses]
        state._highs = None
        self.previous = {}

    def solve(self, ours):
        changed = {b for b in ours if ours[b] != self.previous.get(b,0.)}
        if changed:
            rows, rhs = [], []
            for _,b,con,base in self.updates:
                if b in changed:
                    rows.append(con)
                    rhs.append(base+ours[b])
            self.model.setAttr("RHS",rows,rhs)
        self.previous = ours.copy()
        self.model.optimize()
        if self.model.Status == gp.GRB.INFEASIBLE:
            self.model.Params.Method = 1
            raise dcopf.DCOPFInfeasible("Gurobi proved a frozen-award representative day infeasible")
        if self.model.Status != gp.GRB.OPTIMAL:
            raise dcopf.DCOPFUnresolved(f"frozen Gurobi representative day status {self.model.Status}")
        self.model.Params.Method = 1
        state = self.state
        xs = self.x.X
        pis = self.equal.Pi
        result = []
        for h,(buses,ref,gens,branches,_) in enumerate(state._model_inputs):
            raw_angles = {b: (0. if b == ref else
                          xs[state._angle_columns[h,b].index]/state._angle_scale) for b in buses}
            gen = {g.generator_id:round(float(xs[state._generator_columns[h,g.generator_id].index]),10)
                   for g in gens}
            net = {s.storage_id:float(xs[state._storage_power_columns[h,s.storage_id].index])
                   for s in state._storage_assets}
            result.append(dcopf.DCOPFResult(
                status="optimal",objective_cost=sum(gen[g.generator_id]*g.marginal_cost_per_mwh for g in gens),
                generation_mw=gen,angle_by_bus={b:round(float(a),10) for b,a in raw_angles.items()},
                flow_mw_by_branch={l.branch_id:round(float(l.susceptance_pu*state._base_mva*
                        (raw_angles[l.from_bus_id]-raw_angles[l.to_bus_id])),10) for l in branches},
                balance_dual_by_bus={b:round(float(pis[self.equal_index[state._balance_row_indices[h,b]]]),10)
                                     for b in buses},
                storage_charge_mw={s:round(max(-v,0.),10) for s,v in net.items()},
                storage_discharge_mw={s:round(max(v,0.),10) for s,v in net.items()},
                storage_soc_mwh={s.storage_id:round(float(xs[state._soc_columns[h,s.storage_id].index]),10)
                                 for s in state._storage_assets},
            ))
        return result


class WarmField:
    def __init__(self, signature, buses):
        self.signature = signature
        self.buses = tuple(buses)
        self.env = gp.Env(empty=True)
        self.env.setParam("OutputFlag",0)
        self.env.start()
        self.days = {}

    def close(self):
        for day in self.days.values():
            day.model.dispose()
        self.env.dispose()

    def __call__(self, *, artifact_dir, period_indices, additional_demand_mw_by_period,
                 additional_generators_by_period, storage_assets, owner_load_mw_by_team,
                 time_step_hours, storage_solver, block_hours):
        assert block_hours == 24 and len(period_indices) == 120 and time_step_hours == 1
        assert all(a.team_id != TEAM for a in storage_assets)
        own = owner_load_mw_by_team[TEAM][0]
        assert all(v == own for v in owner_load_mw_by_team[TEAM]) and set(own) <= set(self.buses)
        vector = {b:own.get(b,0.) for b in self.buses}
        result = [None]*5
        artifact = dcopf.load_prepared_artifact(artifact_dir)
        for i in (4,1,0,2,3):
            end = (i+1)*24
            start = i*24
            if i not in self.days:
                prepared = []
                for j in range(start,end):
                    # Recompute passive demand from the rivals rather than subtracting a
                    # theoretically equal total and introducing rounding at a tight bus.
                    demand = {b:sum(owner_load_mw_by_team[t][j].get(b,0.)
                                    for t in owner_load_mw_by_team if t != TEAM)
                              for b in additional_demand_mw_by_period[j]}
                    prepared.append(dcopf._prepared_period_inputs(
                        artifact_dir,artifact,period_index=period_indices[j],
                        additional_demand_mw_by_bus=demand,
                        additional_generators=additional_generators_by_period[j],validate_artifact=False))
                owners = {t:v[start:end] for t,v in owner_load_mw_by_team.items() if t != TEAM}
                self.days[i] = WarmDay(prepared,storage_assets,owners,self.buses,self.env)
            result[i] = self.days[i].solve(vector)
        periods = tuple(p for day in result for p in day)
        return dcopf.DCOPFHorizonResult("optimal",periods,periods[-1].storage_soc_mwh)


_cache = None


@contextmanager
def warm_course(signature, buses):
    global _cache
    if _cache is None or (_cache.signature,_cache.buses) != (signature,tuple(buses)):
        if _cache is not None:
            _cache.close()
        _cache = WarmField(signature,buses)
    original = plan_adapter.solve_prepared_daily_blocks
    plan_adapter.solve_prepared_daily_blocks = _cache
    try:
        yield
    finally:
        plan_adapter.solve_prepared_daily_blocks = original
