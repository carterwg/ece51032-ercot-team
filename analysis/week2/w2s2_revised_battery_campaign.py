"""Run a bid on the revised Week 2 rules and the 54 saved fields."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from dataclasses import replace
from functools import lru_cache, partial
import json
from math import fsum
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic

from ercot_game.batch_evaluation import load_scoring_rules
from ercot_game.csv_validator import validate_csv_submission
from five_bus_search import gurobi_master, load_saved_field
from team_strategy.context import file_fingerprint, load_context
from team_strategy.contracts import NamedPlan, Plan, RoundKey, SiteProposal
from team_strategy.evaluation.revised_week2 import (
    CarriedSite, physics_sites, read_carried_bus_csv, reserve_cuts, retained_sites_from_reconstruction,
    score_awards,
)
from team_strategy.submissions.csv_export import plan_csv
from tools.activsg2000 import allocation
from w2s2_fifteen_site_trial import ROOT, SEEDS, RELEASE

NATIVE = ROOT/'ercot-connection-game/data/processed/activsg2000_representative_v1'
S1_RECONSTRUCTION = ROOT/'runs/week2-s2-repeat-battery/reconstructed-w2s1-inputs'
REVISED_PUBLIC = Path(__file__).with_name('public_results')/'new_installations_by_bus_w2s1.csv'


def atomic_json(path, data):
    with NamedTemporaryFile('w', dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    Path(f.name).replace(path)


def read_json(path):
    return json.loads(path.read_text())


def freeze(path, content):
    if path.exists():
        if path.read_text() != content:
            raise ValueError(f'Input {path.name} changed. Use a new run directory.')
        return
    path.write_text(content)


def prepare(output, revised_csv, *, buses=None, site_mw=100.0, battery_mw=100.0):
    output.mkdir(parents=True, exist_ok=True)
    bus_totals = read_carried_bus_csv(revised_csv)
    retained = retained_sites_from_reconstruction(S1_RECONSTRUCTION, bus_totals)
    assert abs(fsum(site.net_load_mw for site in retained) - 12750.0) < 1e-6
    if buses is None:
        buses = [row['bus_id'] for row in read_json(SEEDS/'bus_ranking.json')['shortlist']]
    if len(buses) != len(set(buses)):
        raise ValueError('The candidate must use distinct buses.')
    bids = Plan(tuple(SiteProposal(bus, site_mw, 0.0, battery_mw, 4 * battery_mw) for bus in buses))
    # In this evaluator the retained projects enter the joint LP explicitly.
    # Load the original grid and use a Submission 2 ID scope for new CSV rows.
    context = replace(load_context(release_file=RELEASE, scenario_dir=NATIVE,
                                   round=RoundKey(2, 1), team_id='team07'), round=RoundKey(2, 2))
    freeze(output/'candidate.csv', plan_csv(bids, context))
    validation = validate_csv_submission(output/'candidate.csv', artifact_dir=NATIVE, horizon=context.horizon,
                                         max_generator_to_connection_ratio=1.0, max_team_connection_capacity_mw=1500.0)
    if not validation.valid:
        raise ValueError([issue.display() for issue in validation.issues])
    prior = ROOT/'submissions/week2/team07_week2_sub1.csv'
    with prior.open() as stream:
        old_ids = {r['site_id'] for r in csv.DictReader(stream)}
    with (output/'candidate.csv').open() as stream:
        new_ids = {r['site_id'] for r in csv.DictReader(stream)}
    if old_ids & new_ids:
        raise ValueError('A candidate site reuses a Submission 1 ID.')
    freeze(output/'scenario_library.json', (SEEDS/'scenario_library.json').read_text())
    freeze(output/'s1_public_bus_totals.json', json.dumps([vars(row) for row in bus_totals], indent=2)+'\n')
    freeze(output/'s1_retained_site_assets.json', json.dumps([vars(row) for row in retained], indent=2)+'\n')
    manifest = dict(
        baseline_mw=fsum(s.net_load_mw for s in retained),
        retained_storage_mw=fsum(s.storage_mw for s in retained),
        retained_storage_mwh=fsum(s.storage_mwh for s in retained),
        carried_csv=revised_csv.name, carried_csv_sha256=file_fingerprint(revised_csv),
        carried_csv_provenance='instructor revised net totals',
        retained_battery_layout='inferred per-site assets matching published per-bus totals',
        new_csv_validation='VALID', candidate_sha256=file_fingerprint(output/'candidate.csv'),
        scenario_library_sha256=file_fingerprint(output/'scenario_library.json'),
        base_grid_sha256=context.scenario_fingerprint, scoring_rules_sha256=file_fingerprint(context.rules_file),
        site_discharge_limit='site load remaining after must-run generation',
        horizon=context.horizon, scenarios=len(read_json(output/'scenario_library.json')),
    )
    freeze(output/'manifest.json', json.dumps(manifest, indent=2)+'\n')
    (output/'cases').mkdir(exist_ok=True)
    return manifest


@lru_cache(maxsize=2)
def inputs(output):
    retained = tuple(CarriedSite(**row) for row in read_json(output/'s1_retained_site_assets.json'))
    with (output/'candidate.csv').open() as stream:
        candidate = NamedPlan('team07', Plan(tuple(
            SiteProposal(
                row['bus_id'], float(row['connection_capacity_mw']), float(row['generator_capacity_mw']),
                float(row['storage_power_mw']), float(row['storage_energy_mwh']),
            )
            for row in csv.DictReader(stream)
        )))
    # In this evaluator the retained projects enter the joint LP explicitly.
    # Load the original grid and use a Submission 2 ID scope for new CSV rows.
    context = replace(load_context(release_file=RELEASE, scenario_dir=NATIVE,
                                   round=RoundKey(2, 1), team_id='team07'), round=RoundKey(2, 2))
    rules = load_scoring_rules(context.rules_file, artifact_dir=NATIVE, horizon=context.horizon)
    return retained, candidate, context.horizon, rules, read_json(output/'scenario_library.json')


def run_case(output, name, backend, screened_hours, direct=True, seeded=True, warm_base=False,
             method='benders'):
    path = output/'cases'/f'{name}.json'
    if path.exists():
        return read_json(path)
    print('START', name, flush=True)
    started = monotonic()
    retained, candidate, horizon, rules, library = inputs(output)
    field = load_saved_field(library[name])
    bidders = (candidate, *(NamedPlan(owner, plan) for owner, (_, plan) in field.rivals.items()))
    sites, mappings = physics_sites(retained, bidders, horizon)
    bounds = reserve_cuts(NATIVE, sites, horizon) if seeded and method == 'benders' else []
    old_master, old_step = allocation._solve_master, allocation.IN_OUT_STEP
    old_day_model = allocation._DayModel
    original_allocate = allocation.allocate_sites

    class BaseWarmStart(old_day_model):
        def __init__(self, prepared_periods, sites, *args, **kwargs):
            super().__init__(prepared_periods, sites, *args, **kwargs)
            self.shed([1.0 if site.fixed_full else 0.0 for site in sites])

    def solve_master(weights, congestion_cuts, *, minimum_total=None, off_grid=None):
        return gurobi_master(weights, bounds + congestion_cuts, minimum_total=minimum_total, off_grid=off_grid)

    try:
        allocation._solve_master = solve_master
        if direct:
            allocation.IN_OUT_STEP = 1.0
        if warm_base:
            allocation._DayModel = BaseWarmStart
        if method == 'matrix':
            from w2s2_revised_matrix_retry import matrix_allocation

            allocation.allocate_sites = partial(matrix_allocation, quadratic=True)
        result = allocation.allocate_sites(NATIVE, sites, period_indices=tuple(range(horizon)),
                                           solver_backend=backend, screened_hours=screened_hours)
    finally:
        allocation._solve_master = old_master
        allocation.IN_OUT_STEP = old_step
        allocation._DayModel = old_day_model
        allocation.allocate_sites = original_allocate
    if result is None or result.max_shed_mwh > allocation.SHED_TOLERANCE_MWH:
        raise ValueError('No full-horizon allocation with the retained sites fixed.')
    retained_fractions = [result.alpha_by_site[s.key] for s in sites if s.fixed_full]
    if not all(abs(fraction - 1.0) < 1e-8 for fraction in retained_fractions):
        raise ValueError('An existing site was scaled back.')
    ranked = score_awards(mappings, result.alpha_by_site, rules, horizon)
    assert len(ranked) == 10
    top = ranked[0]
    team = next(r for r in ranked if r['team_id'] == 'team07')
    report = dict(field=name, our_award_mw=team['awarded_mw'], our_rank=team['rank'], first_place=top['team_id'],
                  our_score_usd=team['score_usd'], first_place_score_usd=top['score_usd'],
                  class_new_award_mw=fsum(r['awarded_mw'] for r in ranked),
                  class_new_grid_request_served_mw=result.max_grid_capacity_mw,
                  horizon=horizon, max_shed_mwh=result.max_shed_mwh, full_checks=result.full_checks,
                  days_iterations=result.iterations, seconds=round(monotonic()-started, 2),
                  all_teams=ranked)
    atomic_json(path, report)
    return report


def summarize(output, failures):
    names = read_json(output/'scenario_library.json').keys()
    reports = {path.stem: read_json(path) for path in (output/'cases').glob('*.json')}
    fields = ['field', 'status', 'our_award_mw', 'our_rank', 'first_place', 'our_score_usd', 'first_place_score_usd',
              'first_place_margin_usd', 'also_tied_for_first', 'class_new_award_mw', 'class_new_grid_request_served_mw',
              'horizon', 'max_shed_mwh']
    with NamedTemporaryFile('w', dir=output, newline='', delete=False) as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for name in sorted(names, key=lambda k: (reports.get(k, {}).get('our_award_mw', float('inf')), k)):
            report = reports.get(name, {}).copy()
            if report:
                first, second, *other_teams = report['all_teams']
                report['first_place_margin_usd'] = first['score_usd'] - second['score_usd']
                report['also_tied_for_first'] = ', '.join(
                    team['team_id'] for team in (second, *other_teams) if team['score_usd'] == first['score_usd']
                )
            writer.writerow(dict(field=name, status='solved' if report else 'unresolved' if name in failures else 'pending',
                                 **{key: report[key] for key in fields[2:] if key in report}))
    Path(f.name).replace(output/'scenario_awards_and_ranks.csv')
    atomic_json(output/'results.json', dict(
        provenance=read_json(output/'manifest.json')['carried_csv_provenance'],
        scenario_count=len(names), completed=len(reports), unresolved={k:v for k,v in failures.items() if k not in reports},
        pending=sorted(names-reports.keys()-failures.keys()), results=list(reports.values()),
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--revised-csv', type=Path, default=REVISED_PUBLIC)
    parser.add_argument('--buses', nargs='+', help='Buses for the new sites. Defaults to the 15-site shortlist.')
    parser.add_argument('--site-mw', type=float, default=100.0)
    parser.add_argument('--battery-mw', type=float, default=100.0)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--screened-hours', type=int, default=3)
    parser.add_argument('--backend', choices=('gurobi','highs'), default='gurobi')
    parser.add_argument('--method', choices=('benders', 'matrix'), default='benders')
    parser.add_argument('--in-out', action='store_true')
    parser.add_argument('--unseeded', action='store_true')
    parser.add_argument('--warm-base', action='store_true')
    parser.add_argument('--only', nargs='+')
    args = parser.parse_args()
    if args.method == 'matrix' and args.backend != 'gurobi':
        parser.error('The matrix solve requires the Gurobi backend.')
    output = args.output.resolve()
    manifest = prepare(output, args.revised_csv, buses=args.buses, site_mw=args.site_mw, battery_mw=args.battery_mw)
    print(json.dumps(manifest), flush=True)
    library = read_json(output/'scenario_library.json')
    controls = ('grid_only__top_ranked', 'battery750__mixed_layouts', 'generation750_battery750__mixed_layouts',
                'grid_only__realistic_flexible_sizing_overlap_3_19', 'full_generation__top_ranked')
    names = args.only or [*controls, *(n for n in library if n not in controls)]
    failures = {}
    summarize(output, failures)
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(run_case, output, name, args.backend, args.screened_hours,
                                   not args.in_out, not args.unseeded, args.warm_base, args.method): name for name in names}
        for future in as_completed(futures):
            name = futures[future]
            try:
                row = future.result()
                print('RESULT', name, f"{row['our_award_mw']:.5f} MW", row['our_rank'], row['first_place'], flush=True)
            except Exception as exc:
                failures[name] = f'{type(exc).__name__}: {exc}'
                print('FAILED', name, failures[name], flush=True)
            summarize(output, failures)


if __name__ == '__main__':
    main()
