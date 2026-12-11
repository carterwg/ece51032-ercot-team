"""Compare four storage treatments on the reconstructed W2S1 bids."""

import argparse
import csv
import json
from math import fsum, isclose
from pathlib import Path
from time import monotonic

from five_bus_search import gurobi_master
from ercot_game import batch_evaluation
from team_strategy.context import file_fingerprint, load_context
from team_strategy.contracts import NamedPlan, Plan, RoundKey, Scenario, SiteProposal
from team_strategy.evaluation.campaign import BatchEvaluator, save_json
from tools.activsg2000 import allocation, dcopf

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / 'runs/week2-s2-repeat-battery'
CASES = {1: (False, False), 2: (True, False), 3: (False, True), 4: (True, True)}


def load_plans(case):
    our_storage, rival_storage = CASES[case]
    plans, prior, provenance = {}, {}, {}
    for source in sorted((RUN / 'reconstructed-w2s1-inputs').glob('*.csv')):
        with source.open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        team = rows[0]['team_id']
        requested = fsum(float(row['connection_capacity_mw']) for row in rows)
        if not isclose(requested, 1500, abs_tol=1e-6):
            raise ValueError(f'{team} does not request 1,500 MW.')
        battery = our_storage if team == 'team07' else rival_storage
        sites = []
        for row in rows:
            capacity = float(row['connection_capacity_mw'])
            power = 500 * capacity / requested if battery else 0.0
            sites.append(SiteProposal(row['bus_id'], capacity, float(row['generator_capacity_mw']), power, 4 * power))
        plans[team] = Plan(tuple(sites))
        prior[team] = frozenset(row['site_id'] for row in rows)
        provenance[team] = file_fingerprint(source)
    ours = plans['team07']
    if len(plans) != 10 or len(ours.sites) != 5 or any(s.connection_mw != 300 for s in ours.sites):
        raise ValueError('Expected our five 300 MW sites and nine reconstructed rival bids.')
    return plans, prior, provenance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=int, choices=CASES)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--backend', choices=('gurobi','highs'), default='gurobi')
    parser.add_argument('--standard-master', action='store_true')
    parser.add_argument('--screen-infeasible-full-request', action='store_true')
    parser.add_argument('--suffix', default='')
    args = parser.parse_args()
    context = load_context(release_file=ROOT / 'configs/rounds/week2_release_1500mw.json',
                           scenario_dir=ROOT / 'runs/week2-s2-initial/carried-grid',
                           round=RoundKey(2, 2), team_id='team07')
    plans, prior, provenance = load_plans(args.case)
    case_name = f'case-{args.case}{args.suffix}'
    base = RUN / case_name
    print(case_name, 'starting', flush=True)
    our_plan = plans[context.team_id]
    rivals = tuple(NamedPlan(team, plan) for team, plan in plans.items() if team != context.team_id)
    facts = {team: dict(request_mw=fsum(s.connection_mw for s in plan.sites),
                        generator_mw=fsum(s.generator_mw for s in plan.sites),
                        battery_mw=fsum(s.storage_power_mw for s in plan.sites),
                        battery_mwh=fsum(s.storage_energy_mwh for s in plan.sites),
                        site_count=len(plan.sites)) for team, plan in plans.items()}
    base.mkdir(parents=True, exist_ok=True)
    save_json(base / 'case_inputs.json', dict(case=args.case, carried_sha256=context.scenario_fingerprint,
                                             baseline_sha256_by_team=provenance, equipment_by_team=facts))
    original = allocation._solve_master
    original_dispatch = batch_evaluation._dispatch_plans
    count = 0

    if args.screen_infeasible_full_request:
        artifact = dcopf.load_prepared_artifact(context.scenario_dir)
        buses, generators, _, injections = dcopf.prepared_period_inputs(context.scenario_dir, artifact, period_index=109)
        generation_headroom = (fsum(g.p_max_mw for g in generators) + fsum(injections.values())
                               - fsum(bus.demand_mw for bus in buses))
        full_demand = fsum(f['request_mw'] for f in facts.values())
        local_supply = fsum(f['generator_mw'] + f['battery_mw'] for f in facts.values())

        def checked_dispatch(artifact_dir, dispatch_plans, *args, **kwargs):
            if (len(dispatch_plans) == len(plans)
                    and isclose(fsum(c.capacity_mw for p in dispatch_plans for c in p.connections), full_demand)
                    and full_demand > generation_headroom + local_supply + 1e-5):
                raise dcopf.DCOPFInfeasible('The full bid exceeds all available generation and battery discharge at period 109.')
            return original_dispatch(artifact_dir, dispatch_plans, *args, **kwargs)

        batch_evaluation._dispatch_plans = checked_dispatch

    def observed_master(weights, cuts, *, minimum_total=None, off_grid=None):
        nonlocal count
        count += 1
        if count in (1, 10) or count % 25 == 0:
            print(case_name, 'master', count, 'cuts', len(cuts),
                  'allocation' if minimum_total is None else 'tie-break', flush=True)
        solve = original if args.standard_master else gurobi_master
        return solve(weights, cuts, minimum_total=minimum_total, off_grid=off_grid)

    allocation._solve_master = observed_master
    start=monotonic()
    try:
        engine = BatchEvaluator(base, workers=args.workers, solver_backend=args.backend, storage_solver='monolithic')
        result = engine.evaluate_round(context=context, our_plan=our_plan,
                                       scenario=Scenario(case_name, rivals, 0), reserved_by_team=prior)
    finally:
        allocation._solve_master = original
        batch_evaluation._dispatch_plans = original_dispatch
    our_awards = {s.bus_id: a['allocated_connection_mw'] for s,a in
                  zip(our_plan.sites,result.summary['site_allocations'],strict=True)}
    allocation_by_team = {p.team_id: fsum(s.connection_capacity_mw for s in p.sites)
                          for p in result.evaluation.evaluated_plans}
    score_by_team = {s['team_id']: s['score'] for s in result.summary['team_scores']}
    payload = dict(case=args.case, our_award_mw=fsum(our_awards.values()), award_by_our_bus=our_awards,
                   class_award_mw=fsum(allocation_by_team.values()), allocation_by_team=allocation_by_team,
                   our_score_usd=result.summary['score_usd'], score_by_team=score_by_team,
                   score_breakdown=result.summary['score_breakdown'], horizon=result.summary['horizon'],
                   competition_scope=result.summary['competition_scope'], master_calls=count,
                   wall_time_s=round(monotonic()-start,2), backend=args.backend,
                   allocation_master='standard' if args.standard_master else 'gurobi')
    save_json(base / 'result.json', payload)
    print(case_name, json.dumps(payload), flush=True)


if __name__ == '__main__':
    main()
