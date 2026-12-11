"""Evaluate a diversified W2S2 battery bid on the nine-rival seed library."""

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import json
from math import fsum
import os
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp
from time import monotonic

from five_bus_search import allocation_master, load_saved_field
from team_strategy.context import file_fingerprint, load_context
from team_strategy.contracts import NamedPlan, Plan, RoundKey, Scenario, SiteProposal
from team_strategy.evaluation.campaign import BatchEvaluator, save_json
from team_strategy.submissions.csv_export import export_plan

ROOT = Path(__file__).resolve().parents[2]
SEEDS = ROOT / 'runs/week2-s2-initial'
RELEASE = ROOT / 'configs/rounds/week2_release_1500mw.json'
DEFAULT_OUTPUT = ROOT / 'runs/week2-s2-15site-battery5'


def inputs(site_count=15):
    ranking = json.loads((SEEDS / 'bus_ranking.json').read_text())
    library = json.loads((SEEDS / 'scenario_library.json').read_text())
    context = load_context(release_file=RELEASE, scenario_dir=SEEDS / 'carried-grid',
                           round=RoundKey(2, 2), team_id='team07')
    if context.scenario_fingerprint != ranking['manifest']['carried_sha256']:
        raise ValueError('The candidate and library must use the recorded carried grid.')
    representatives = ranking['shortlist']
    if site_count == 50:
        all_buses = {row['bus_id']: row for row in ranking['buses_by_peak_rank']}
        group_members = {row['corridor']: [] for row in representatives}
        for bus in ranking['full_horizon_order']:
            row = all_buses[bus]
            if row['corridor'] in group_members and row['robust_minimum_mw'] >= 30.0:
                group_members[row['corridor']].append(bus)
        # Three sites per corridor, plus one more in the five strongest corridors.
        selected = [bus for i, row in enumerate(representatives)
                    for bus in group_members[row['corridor']][:(4 if i < 5 else 3)]]
        bids = tuple(SiteProposal(bus, 30.0, 0.0, 1.0, 4.0) for bus in selected)
    else:
        bids = tuple(SiteProposal(row['bus_id'], 100.0, 0.0, 5.0, 20.0) for row in representatives)
    if len(bids) != site_count or len({site.bus_id for site in bids}) != site_count:
        raise ValueError(f'The bid requires {site_count} distinct screened buses.')
    return context, Plan(bids), library


def run_case(output, name, backend, use_gurobi_master, site_count):
    context, ours, library = inputs(site_count)
    rivals = load_saved_field(library[name]).rivals
    scenario = Scenario(name, tuple(NamedPlan(team, plan) for team, (_, plan) in rivals.items()), 0)
    case = output / 'cases' / name
    start = monotonic()
    with allocation_master(use_gurobi_master):
        result = BatchEvaluator(case, workers=1, solver_backend=backend, storage_solver='monolithic').evaluate_round(
            context=context, our_plan=ours, scenario=scenario)
    if file_fingerprint(result.input_files[context.team_id]) != file_fingerprint(output / 'candidate.csv'):
        raise ValueError('The evaluated CSV differs from the frozen candidate.')
    awards = {site.bus_id: row['allocated_connection_mw']
              for site, row in zip(ours.sites, result.summary['site_allocations'], strict=True)}
    payload = dict(field=name, status='valid', awarded_mw=fsum(awards.values()),
                   award_by_bus=awards, score_usd=result.summary['score_usd'],
                   class_awarded_mw=fsum(s.connection_capacity_mw for p in result.evaluation.evaluated_plans for s in p.sites),
                   competition_scope=result.summary['competition_scope'], backend=backend,
                   allocation_master='gurobi' if use_gurobi_master else 'course_default',
                   wall_time_s=round(monotonic() - start, 2))
    save_json(case / 'result.json', payload)


def attempt(output, field, timeout, site_count):
    case = output / 'cases' / field
    case.mkdir(parents=True, exist_ok=True)
    result_path = case / 'result.json'
    if result_path.exists():
        saved = json.loads(result_path.read_text())
        if saved['status'] == 'valid':
            return saved
    if (output / 'stop_after_failure.json').exists():
        return dict(field=field, status='skipped_after_failure')
    trials = []
    preferred_master = field == 'grid_only__w2s1_hotspots'
    for backend, master in [('gurobi', preferred_master), ('highs', True)]:
        trial = Path(mkdtemp(prefix=f'{backend}-attempt-', dir=case))
        log = trial / 'run.log'
        command = [sys.executable, str(Path(__file__).resolve()), '--output', str(trial),
                   '--case', field, '--backend', backend, '--frozen-bid', str(output / 'candidate.csv'),
                   '--sites', str(site_count)]
        if master:
            command.append('--gurobi-master')
        env = {**os.environ, 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}
        try:
            with log.open('w') as stream:
                process = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                                         timeout=timeout, env=env, check=False)
            if process.returncode == 0:
                payload = json.loads((trial / 'cases' / field / 'result.json').read_text())
                if payload['status'] == 'skipped_after_failure' and trials:
                    return dict(field=field, status='unresolved', attempts=trials)
                save_json(result_path, payload)
                return payload
            trials.append(dict(backend=backend, reason=f'exit {process.returncode}', log=str(log.relative_to(output))))
        except subprocess.TimeoutExpired:
            trials.append(dict(backend=backend, reason=f'timed out after {timeout} seconds', log=str(log.relative_to(output))))
    return dict(field=field, status='unresolved', attempts=trials)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--workers', type=int, default=5)
    parser.add_argument('--timeout', type=int, default=150)
    parser.add_argument('--sites', type=int, choices=(15, 50), default=15)
    parser.add_argument('--case')
    parser.add_argument('--backend', choices=('gurobi', 'highs'))
    parser.add_argument('--gurobi-master', action='store_true')
    parser.add_argument('--frozen-bid', type=Path)
    args = parser.parse_args()
    if args.case:
        if (args.frozen_bid.parent / 'stop_after_failure.json').exists():
            case = args.output / 'cases' / args.case
            case.mkdir(parents=True, exist_ok=True)
            save_json(case / 'result.json', dict(field=args.case, status='skipped_after_failure'))
            return
        path = args.output / 'candidate.csv'
        path.write_bytes(args.frozen_bid.read_bytes())
        run_case(args.output, args.case, args.backend, args.gurobi_master, args.sites)
        return
    args.output = args.output.absolute()
    if args.sites == 50 and args.output == DEFAULT_OUTPUT:
        parser.error('Supply a fresh --output directory for the 50-site bid.')
    args.output.mkdir(parents=True, exist_ok=True)
    context, plan, library = inputs(args.sites)
    candidate = args.output / 'candidate.csv'
    if not candidate.exists():
        export_plan(plan, context, candidate)
    manifest = dict(carried_sha256=context.scenario_fingerprint,
                    library_sha256=file_fingerprint(SEEDS / 'scenario_library.json'),
                    candidate_sha256=file_fingerprint(candidate), horizon=context.horizon,
                    full_award_threshold_mw=1499.99, previous_qualification_threshold_mw=1490.0)
    manifest_path = args.output / 'manifest.json'
    if manifest_path.exists() and json.loads(manifest_path.read_text()) != manifest:
        raise ValueError('Experiment inputs changed. Choose a fresh output directory.')
    save_json(manifest_path, manifest)
    priority = ('battery750__top_ranked', 'grid_only__w2s1_hotspots', 'full_generation__top_ranked')
    ordered_fields = [*priority, *(name for name in sorted(library) if name not in priority)]
    threshold = manifest['full_award_threshold_mw' if args.sites == 50 else 'previous_qualification_threshold_mw']
    stop = args.output / 'stop_after_failure.json'
    results = []
    with ThreadPoolExecutor(args.workers) as executor:
        fields = iter(ordered_fields)
        pending = set()

        def queue_case():
            name = next(fields, None)
            if name is not None:
                pending.add(executor.submit(attempt, args.output, name, args.timeout, args.sites))

        for _ in range(args.workers):
            queue_case()
        while pending:
            done, pending = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                result = future.result()
                results.append(result)
                message = f'{result["awarded_mw"]:.3f} MW' if result['status'] == 'valid' else result['status']
                print(f'{len(results)}/{len(library)}  {result["field"]}  {message}', flush=True)
                if result['status'] == 'valid' and result['awarded_mw'] < threshold and not stop.exists():
                    save_json(stop, dict(field=result['field'], awarded_mw=result['awarded_mw'], threshold_mw=threshold))
            save_json(args.output / 'results.json', sorted(results, key=lambda row: row['field']))
            if not stop.exists():
                for _ in done:
                    queue_case()
    completed = {row['field'] for row in results}
    for field in ordered_fields:
        if field not in completed:
            results.append(attempt(args.output, field, args.timeout, args.sites))
    save_json(args.output / 'results.json', sorted(results, key=lambda row: row['field']))


if __name__ == '__main__':
    main()
