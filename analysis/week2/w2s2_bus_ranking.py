"""Rank standalone W2S2 sites on the carried grid and select corridor representatives."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from team_strategy.clustering.groups import ptdf_features
from team_strategy.context import file_fingerprint, scenario_fingerprint
from tools.activsg2000 import dcopf

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / 'ercot-connection-game/data/processed/activsg2000_representative_v1'
PRIOR = ROOT / 'runs/week2-five-bus-prescreen'
PEAK = 109
HORIZON = 120


def read_rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def score_period(inputs, native_inputs, gross, bus_ids):
    buses, generators, branches, injections = inputs
    network = dcopf.GurobiReusableDCOPFModel(buses=buses, generators=generators, branches=branches, base_mva=100)
    model = network._model
    model.Params.Method = 1
    model.Params.FeasibilityTol = 1e-7
    capacity = model.addVar(lb=0, name='additional_grid_load')
    model.setObjective(capacity, network._gp.GRB.MAXIMIZE)
    values = {}
    previous = None
    try:
        for case, demand, fixed in (
            ('reconstructed', {bus.bus_id: bus.demand_mw for bus in buses}, injections),
            ('gross_load', {bus.bus_id: bus.demand_mw + gross.get(bus.bus_id, 0.0)
                            for bus in native_inputs[0]}, native_inputs[3]),
        ):
            network._set_rhs(None, fixed, demand)
            current = {}
            for bus in bus_ids:
                if previous is not None:
                    model.chgCoeff(network._balance_rows[previous], capacity, 0)
                model.chgCoeff(network._balance_rows[bus], capacity, -1)
                network._optimize()
                current[bus] = max(0.0, capacity.X)
                previous = bus
            values[case] = current
    finally:
        model.dispose()
    return values


def electrical_groups(inputs, bus_ids):
    buses, generators, branches, injections = inputs
    archive = importlib.util.spec_from_file_location('w2s1_prescreen', PRIOR / 'prescreen.py')
    prescreen = importlib.util.module_from_spec(archive)
    archive.loader.exec_module(prescreen)
    prior_counts = Counter()
    for row in read_rows(ROOT / 'runs/week2-line-siting/limiting_lines.csv'):
        if float(row['gain_from_1mw_rating_increase_mw']) > 1e-5:
            prior_counts[row['branch']] += 1
    network = dcopf.GurobiReusableDCOPFModel(buses=buses, generators=generators, branches=branches, base_mva=100)
    try:
        dispatch = network.solve(None, injections, demand_mw_by_bus={bus.bus_id: bus.demand_mw for bus in buses})
    finally:
        network._model.dispose()
    thermal = {line.branch_id: abs(dispatch.flow_mw_by_branch[line.branch_id]) / line.thermal_limit_mw
               for line in branches if line.thermal_limit_mw > 0}
    critical = sorted(set(prior_counts) | {line for line, ratio in thermal.items() if ratio >= .90})
    prior_manifest = json.loads((ROOT / 'analysis/week2/bus_ranking_manifest.json').read_text())
    features = ptdf_features(SimpleNamespace(buses=buses, branches=branches), bus_ids,
                             [f'{line}:upper' for line in critical],
                             reference_bus=prior_manifest['ptdf_reference_bus'])
    weights = np.array([2 if thermal[name.split(':')[0]] >= .98 else 1 for name in features['signatures']])
    flows = 300 * np.array(features['rating_normalized_load_ptdf'])
    normalized = (.20 * np.arcsinh(flows / .20)) * np.sqrt(weights / weights.sum())
    return [tuple(bus_ids[i] for i in group) for group in prescreen.corridor_groups(normalized, 15)], critical


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--carried-scenario', type=Path, required=True)
    parser.add_argument('--public-installations', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    gross = {row['bus_id']: float(row['load_mw']) for row in read_rows(args.public_installations)}
    carried = dcopf.load_prepared_artifact(args.carried_scenario)
    native = dcopf.load_prepared_artifact(NATIVE)

    def inputs(hour):
        return (dcopf.prepared_period_inputs(args.carried_scenario, carried, period_index=hour),
                dcopf.prepared_period_inputs(NATIVE, native, period_index=hour))

    carried_peak, native_peak = inputs(PEAK)
    bus_ids = sorted((bus.bus_id for bus in carried_peak[0]), key=int)
    peak = score_period(carried_peak, native_peak, gross, bus_ids)
    peak_floor = {bus: min(case[bus] for case in peak.values()) for bus in bus_ids}
    orders = sorted(bus_ids, key=lambda bus: (-round(peak_floor[bus], 5), int(bus)))
    eligible = [bus for bus in bus_ids if peak_floor[bus] >= 300 - 1e-5]
    print(f'Peak screen complete for {len(bus_ids)} buses; {len(eligible)} clear 300 MW in both bases.', flush=True)
    groups, critical = electrical_groups(carried_peak, eligible)
    group_for = {bus: number for number, group in enumerate(groups, 1) for bus in group}
    old = [row['representative'] for row in read_rows(PRIOR / 'corridor_shortlist.csv')]
    submitted = [row['bus_id'] for row in read_rows(ROOT / 'submissions/week2/team07_week2_sub1.csv')]
    checks = set(orders[:24]) | set(old) | set(submitted) | {'6197', '7076', '7414', '8087'}
    for group in groups:
        checks.update(sorted(group, key=lambda bus: (-round(peak_floor[bus], 5), int(bus)))[:5])
    checks = tuple(sorted(checks, key=int))
    print(f'Checking {len(checks)} buses across both 120-hour bases.', flush=True)

    def check(hour):
        return (hour, score_period(*inputs(hour), gross, checks))

    with ThreadPoolExecutor(args.workers) as executor:
        hours = dict(executor.map(check, range(HORIZON)))
    full = {}
    for bus in checks:
        result = {}
        for case in peak:
            hour = min(hours, key=lambda i: hours[i][case][bus])
            result[f'{case}_minimum_mw'] = round(hours[hour][case][bus], 6)
            result[f'{case}_limiting_period'] = hour
        result['robust_minimum_mw'] = min(result[f'{case}_minimum_mw'] for case in peak)
        full[bus] = result
    ranked = sorted(checks, key=lambda bus: (-round(full[bus]['robust_minimum_mw'], 4),
                      -round(full[bus]['reconstructed_minimum_mw'], 4), int(bus)))
    full_order = {bus: rank for rank, bus in enumerate(ranked, 1)}
    records = {bus: {'bus_id': bus, 'peak_rank': rank, 'corridor': group_for.get(bus),
                     'previous_representative': bus in old,
                     **{f'{name}_peak_mw': round(case[bus], 6) for name, case in peak.items()},
                     **({'full_horizon_rank': full_order[bus], **full[bus]} if bus in full else {})}
               for rank, bus in enumerate(orders, 1)}
    shortlist = []
    for corridor, group in enumerate(groups, 1):
        members = [bus for bus in ranked if bus in group and full[bus]['robust_minimum_mw'] >= 300 - 1e-5]
        if not members:
            print(f'Corridor {corridor} lacks a verified 300 MW representative.', flush=True)
            continue
        winner = dict(records[members[0]])
        winner['runner_up_bus_id'] = members[1] if len(members) > 1 else None
        shortlist.append(winner)
    shortlist.sort(key=lambda row: row['full_horizon_rank'])
    manifest = dict(peak_period=PEAK, horizon=HORIZON, buses_screened=len(orders),
                    buses_checked_full_horizon=len(checks), peak_eligible_buses=len(eligible),
                    critical_branch_count=len(critical), shortlist_count=len(shortlist),
                    carried_sha256=scenario_fingerprint(args.carried_scenario),
                    gross_bus_totals_sha256=file_fingerprint(args.public_installations),
                    ranking='Minimum single-bus MW across the reconstructed and gross-load bases; all shortlisted sites checked across 120 periods.')
    write_json(args.output / 'bus_ranking.json', dict(manifest=manifest, shortlist=shortlist,
               full_horizon_order=ranked, buses_by_peak_rank=[records[bus] for bus in orders]))
    print(json.dumps(dict(manifest=manifest, shortlist=shortlist), indent=2), flush=True)


if __name__ == '__main__':
    main()
