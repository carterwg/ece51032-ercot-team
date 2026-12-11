"""Independent matrix solve for numerically difficult revised-rule allocations.

Retain complete day blocks where constraints bind, add another day only if the
all-hour feasibility check fails, and solve the same two allocation objectives.
"""
from __future__ import annotations

import argparse
from functools import partial
from math import fsum, isfinite
from pathlib import Path

import gurobipy as gp
import numpy as np
from scipy.sparse import csr_matrix

from tools.activsg2000 import allocation, dcopf
from w2s2_revised_battery_campaign import run_case


class MatrixDay(allocation._DayModel):
    def _load_gurobi(self, solver_threads):
        # Preserve the same network, battery and site equations as the
        # classroom model. Only the solve method and objective placement differ.
        pass


def add_day(model, day, shared):
    n = len(shared)
    assert day.alpha_columns == list(range(n))
    cols = day._column_data[n:]
    extra = model.addMVar(len(cols), lb=[low for low,_,_ in cols],
                          ub=[0.0 if shed else high for _,high,shed in cols])
    x = gp.MVar.fromlist(shared + extra.tolist())
    senses, rhs, ri, ci, values = [], [], [], [], []

    def emit(sense, limit, coeffs):
        ri.extend([len(senses)] * len(coeffs))
        ci.extend(coeffs)
        values.extend(coeffs.values())
        senses.append(sense)
        rhs.append(limit)

    for lo, hi, coeffs in day._row_data:
        if lo == hi:
            emit('=', lo, coeffs)
        else:
            if isfinite(lo):
                emit('>', lo, coeffs)
            if isfinite(hi):
                emit('<', hi, coeffs)
    matrix = csr_matrix((values, (ri, ci)), shape=(len(senses), n+len(cols)))
    model.addMConstr(matrix, x, np.array(senses), np.array(rhs))


def matrix_allocation(artifact_dir, sites, *, period_indices, solver_backend, screened_hours, quadratic=False,
                      simplex_tangents=False, network_hours=None):
    artifact_dir = Path(artifact_dir).resolve()
    periods = tuple(period_indices)
    blocks = [tuple(range(i, i+24)) for i in range(0,len(periods),24)]
    data = dcopf.load_prepared_artifact(artifact_dir)
    allocation._validate_prepared_demand_schema(data, periods)
    prepared = [tuple(dcopf._prepared_period_inputs(artifact_dir, data, period_index=periods[h],
                                                    validate_artifact=False) for h in indices)
                for indices in blocks]
    reserve = [
        min(fsum(g.p_max_mw for g in gens)+fsum(fixed.values())-fsum(b.demand_mw for b in buses)
            for buses,gens,_,fixed in day)
        for day in prepared
    ]
    tightest_day = min(range(len(reserve)), key=reserve.__getitem__)
    full_offsets = [frozenset(block) for block in blocks]
    initial_offsets = full_offsets[tightest_day]
    if network_hours is not None:
        initial_offsets = frozenset(
            allocation._reserve_order(prepared[tightest_day], blocks[tightest_day])[:network_hours]
        )
    active = {tightest_day: initial_offsets}
    cap = np.array([s.capacity_mw for s in sites])
    w = np.array([allocation.grid_weight_mw(s) for s in sites])
    norm = w / (max(w) or 1.0)
    fixed = np.array([float(s.fixed_full or allocation.is_off_grid(s)) for s in sites])
    unused = {}
    add_model = dict(base_mva=100, time_step_hours=1, solver_backend='gurobi', solver_threads=1)
    for cycle in range(1, len(periods) + 1):
        with gp.Model('revised_shared_alpha') as m:
            m.Params.OutputFlag = 0
            m.Params.Method = 2
            m.Params.Threads = 2
            m.Params.Crossover = int(simplex_tangents)
            m.Params.BarConvTol = 1e-9
            m.Params.FeasibilityTol = 1e-9
            m.Params.OptimalityTol = 1e-8
            alpha = m.addMVar(len(sites), lb=fixed, ub=1.0)
            shared = alpha.tolist()
            for i in sorted(active):
                add_day(m, MatrixDay(prepared[i], sites, blocks[i], active_offsets=active[i], **add_model), shared)
            objective = norm @ alpha
            m.setObjective(objective, gp.GRB.MAXIMIZE)
            m.optimize()
            if m.Status != gp.GRB.OPTIMAL:
                raise ValueError(f'Combined daily LP status {m.Status}')
            best = float(w @ alpha.X)
            stage_one_total = float(cap @ alpha.X)
            print('matrix stage 1',sorted(active),round(best,6),flush=True)
            m.addConstr(objective >= m.ObjVal * (1-allocation.TOTAL_RELATIVE_TOLERANCE))
            variable_indices = [i for i in range(len(sites)) if not fixed[i]]
            if quadratic:
                loss = gp.quicksum(float(norm[i]) * (1-shared[i]) * (1-shared[i]) for i in variable_indices)
                m.setObjective(loss, gp.GRB.MINIMIZE)
                m.optimize()
                if m.Status == gp.GRB.NUMERIC:
                    m.reset()
                    m.Params.NumericFocus = 2
                    m.Params.ScaleFlag = 2
                    m.Params.BarConvTol = 1e-8
                    m.optimize()
                if m.Status == gp.GRB.OPTIMAL:
                    x = np.clip(alpha.X, 0, 1).tolist()
                else:
                    x = tangent_solution(m, alpha, shared, norm, variable_indices, simplex_tangents)
            else:
                x = tangent_solution(m, alpha, shared, norm, variable_indices, simplex_tangents)
        shed = {}
        activate = {}
        for i in range(len(blocks)):
            if active.get(i) == full_offsets[i]:
                # The joint LP has all of this day's constraints and no shed.
                continue
            if i not in unused:
                unused[i] = allocation._DayModel(prepared[i], sites, blocks[i], **add_model)
                unused[i]._model.Params.Crossover = 0
            test_day = unused[i]
            test_day._model.Params.Method = 2
            shed[i] = test_day.shed(x)[0]
            if shed[i] > allocation.SHED_TOLERANCE_MWH:
                expanded = full_offsets[i]
                if network_hours is not None:
                    included = active.get(i, frozenset())
                    shed_offsets = frozenset(
                        hour for hour, deficit in test_day.hour_shed().items()
                        if deficit > allocation.HOUR_SHED_TOLERANCE_MWH
                    )
                    if shed_offsets - included:
                        expanded = included | shed_offsets
                activate[i] = expanded
        maximum = max(shed.values(),default=0.0)
        print('matrix full check',sorted(active),shed,flush=True)
        if maximum <= allocation.SHED_TOLERANCE_MWH:
            return allocation.AllocationResult(
                {s.key: a for s,a in zip(sites,x)}, stage_one_total, float(cap @ x), fsum(cap),
                cycle, 0, maximum, cycle, sum(map(len, active.values())), best)
        active.update(activate)
    raise ValueError('Matrix fallback did not pass all recourse checks.')


def tangent_solution(model, alpha, shared, norm, variable_indices, simplex):
    loss = model.addVars(len(shared), lb=0)

    def tangent(i, at):
        mass = float(norm[i])
        model.addConstr(loss[i] >= mass * (1-at)**2 + 2*mass*(at-1)*(shared[i]-at))

    for i in variable_indices:
        for j in range(33):
            tangent(i, j/32)
    model.setObjective(loss.sum(), gp.GRB.MINIMIZE)
    model.Params.Method = 1 if simplex else 2
    model.Params.BarConvTol = 1e-9
    for refinement in range(35):
        model.optimize()
        if model.Status != gp.GRB.OPTIMAL:
            raise ValueError(f'Combined tie-break LP status {model.Status}')
        x = np.clip(alpha.X, 0, 1).tolist()
        gaps = {i: max(0.0, float(norm[i])*(1-x[i])**2-loss[i].X) for i in variable_indices}
        total_gap = fsum(gaps.values())
        if refinement % 5 == 0:
            print('matrix tie-break gap', refinement, total_gap, flush=True)
        if total_gap <= 8e-8:
            return x
        for i, gap in gaps.items():
            if gap > 1e-9:
                tangent(i,x[i])
    raise ValueError(f'Combined tie-break objective gap is {total_gap}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--quadratic', action='store_true')
    parser.add_argument('--simplex-tangents', action='store_true')
    parser.add_argument('--network-hours', type=int, choices=range(1, 25), metavar='1-24')
    parser.add_argument('scenarios', nargs='+')
    args = parser.parse_args()
    allocation.allocate_sites = partial(
        matrix_allocation, quadratic=args.quadratic, simplex_tangents=args.simplex_tangents,
        network_hours=args.network_hours,
    )
    for name in args.scenarios:
        try:
            result = run_case(args.output.resolve(), name, 'gurobi', 4, True, False)
            print('RESULT', name, result['our_award_mw'], result['our_rank'], result['first_place'], flush=True)
        except Exception as error:
            print('FAILED', name, type(error).__name__, str(error), flush=True)
