"""Build the W2S2 nine-rival library from seed and saved stress fields."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from math import fsum, isclose
from pathlib import Path
from tempfile import TemporaryDirectory

from ercot_game.csv_validator import validate_csv_submission
from team_strategy.context import file_fingerprint, load_context, scenario_fingerprint
from team_strategy.contracts import Plan, RoundKey, SiteProposal
from team_strategy.submissions.csv_export import plan_csv
from tools.activsg2000 import dcopf
from w2s2_bus_ranking import HORIZON, NATIVE, ROOT, read_rows, write_json

RELEASE = ROOT / 'configs/rounds/week2_release_1500mw.json'
REALISTIC_FIELDS = Path(__file__).with_name('w2s2_realistic_grid_only_fields.json')
SMART_GENERATION = (1350, 1375, 1400, 1425, 1450, 1450)
SITE_FIELDS = ('bus', 'request_mw', 'generator_mw', 'battery_mw', 'battery_mwh')
EQUIPMENT = {
    'grid_only': (0, 0, 'Grid-only control.'),
    'full_generation': (1500, 0, 'Each rival has generation equal to its connection request.'),
    'generation1000': (1000, 0, 'Generator-only control for the 1,000 MW matched cases.'),
    'generation1000_battery250': (1000, 250, 'Each rival has G=1,000 MW and a 250 MW / 1,000 MWh battery.'),
    'generation1000_battery500': (1000, 500, 'Each rival has G=1,000 MW and a 500 MW / 2,000 MWh battery.'),
    'generation750_battery750': (750, 750, 'Battery-heavy hybrid with G=750 MW and P=750 MW / E=3,000 MWh.'),
    'battery750': (0, 750, 'Battery-only stress with P=750 MW / E=3,000 MWh.'),
    'six_hybrid_three_exposed': (None, None, 'Six high-generation hybrids and three rivals with 500 MW fully backed plus 1,000 MW grid-only.'),
}


def placements(ranking, public_rows):
    records = {row['bus_id']: row for row in ranking['buses_by_peak_rank']}
    leaders = ranking['full_horizon_order']
    spread = [row['bus_id'] for row in ranking['shortlist']]
    if len(spread) < 9:
        raise ValueError('At least nine verified corridor representatives are needed.')
    clustered = next((members for corridor in ranking['shortlist']
                      if len(members := [bus for bus in leaders
                                         if records[bus]['corridor'] == corridor['corridor']]) >= 3), None)
    if not clustered:
        raise ValueError('No corridor has three full-horizon buses for the crowding field.')
    counts = (1, 1, 1, 2, 2, 2, 5, 5, 5)
    hotspot = sorted(public_rows, key=lambda row: (-float(row['load_mw']), int(row['bus_id'])))
    return {
        'top_ranked': tuple((bus,) for bus in leaders[:9]),
        'corridor_spread': tuple((bus,) for bus in spread[:9]),
        'corridor_crowd': tuple((clustered[i % 3],) for i in range(9)),
        'mixed_layouts': tuple(tuple(spread[(i * 4 + j * 2) % len(spread)] for j in range(count))
                               for i, count in enumerate(counts)),
        'w2s1_hotspots': tuple((row['bus_id'],) for row in hotspot[:9]),
    }


def site(bus, request, generation=0.0, battery=0.0):
    return dict(bus=bus, request_mw=request, generator_mw=generation,
                battery_mw=battery, battery_mwh=4 * battery)


def make_bid(layout, family, index):
    generation, battery, _ = EQUIPMENT[family]
    if family == 'six_hybrid_three_exposed':
        if index >= 6:
            grid_buses = layout[:-1] or layout
            return [site(layout[-1], 500.0, 500.0),
                    *(site(bus, 1000.0 / len(grid_buses)) for bus in grid_buses)]
        generation = SMART_GENERATION[index]
        battery = 1500 - generation
    count = len(layout)
    return [site(bus, 1500.0 / count, generation / count, battery / count) for bus in layout]


def signature(rivals):
    return tuple(sorted(tuple(sorted(tuple(row[key] for key in SITE_FIELDS) for row in rows))
                        for rows in rivals.values()))


def make_library(ranking, public):
    library = {}
    for location, layouts in placements(ranking, public).items():
        for family, (_, _, description) in EQUIPMENT.items():
            bids = {f'rival-{i + 1:02d}': make_bid(layout, family, i) for i, layout in enumerate(layouts)}
            library[f'{family}__{location}'] = dict(category='qualifying', description=description, rivals=bids)
    stress_fields = json.loads(REALISTIC_FIELDS.read_text())
    if overlap := library.keys() & stress_fields.keys():
        raise ValueError(f'Duplicate scenario names: {sorted(overlap)}')
    library.update(stress_fields)
    if len({signature(field['rivals']) for field in library.values()}) != len(library):
        raise ValueError('Duplicate rival field after ignoring team labels.')
    return library


def validate_bids(library, carried):
    context = load_context(release_file=RELEASE, scenario_dir=carried, round=RoundKey(2, 2), team_id='rival-01')
    seen = set()
    count = 0
    with TemporaryDirectory(prefix='w2s2-library-') as tmp:
        path = Path(tmp) / 'rival.csv'
        for field in library.values():
            rivals = field['rivals']
            if len(rivals) != 9:
                raise ValueError('Each field needs nine rivals.')
            for owner, rows in rivals.items():
                count += 1
                if not isclose(fsum(row['request_mw'] for row in rows), 1500.0, abs_tol=1e-6):
                    raise ValueError(f'{owner} does not request the full 1,500 MW.')
                key = tuple(tuple(row[field] for field in SITE_FIELDS) for row in rows)
                if key in seen:
                    continue
                seen.add(key)
                plan = Plan(tuple(SiteProposal(*values) for values in key))
                path.write_text(plan_csv(plan, replace(context, team_id=owner)), encoding='utf-8')
                result = validate_csv_submission(path, artifact_dir=carried, horizon=HORIZON,
                                                 max_generator_to_connection_ratio=1.0,
                                                 max_team_connection_capacity_mw=1500.0)
                if not result.valid:
                    raise ValueError(f'{owner}: ' + '; '.join(issue.display() for issue in result.issues))
    return dict(bids=count, distinct_bids_checked=len(seen))


def check_informed_fields(library, carried_dir, public, workers):
    """Prove the six full requests can fit with their batteries idle and the others partially served."""
    mixes = {name: field for name, field in library.items() if name.startswith('six_hybrid_three_exposed')}
    native, carried = dcopf.load_prepared_artifact(NATIVE), dcopf.load_prepared_artifact(carried_dir)
    gross = {r['bus_id']: float(r['load_mw']) for r in public}
    profiles = {}
    for name, field in mixes.items():
        protected = Counter()
        exposed = Counter()
        for i, rows in enumerate(field['rivals'].values()):
            for row in rows:
                target = protected if i < 6 else exposed
                target[row['bus']] += row['request_mw'] - row['generator_mw']
        profiles[name] = (protected, exposed)

    def check(hour):
        buses, generators, lines, fixed = dcopf.prepared_period_inputs(carried_dir, carried, period_index=hour)
        native_buses, _, _, native_fixed = dcopf.prepared_period_inputs(NATIVE, native, period_index=hour)
        bases = {'reconstructed': ({b.bus_id: b.demand_mw for b in buses}, fixed),
                 'gross_load': ({b.bus_id: b.demand_mw + gross.get(b.bus_id, 0) for b in native_buses}, native_fixed)}
        network = dcopf.GurobiReusableDCOPFModel(buses=buses, generators=generators, branches=lines, base_mva=100)
        model = network._model
        model.Params.Method = 1
        model.Params.FeasibilityTol = 1e-7
        fraction = model.addVar(lb=0, ub=1, name='exposed_award_fraction')
        model.setObjective(fraction, network._gp.GRB.MAXIMIZE)
        previous = ()
        result = {}
        try:
            for name, (protected, exposed) in profiles.items():
                for bus in previous:
                    model.chgCoeff(network._balance_rows[bus], fraction, 0)
                for bus, mw in exposed.items():
                    model.chgCoeff(network._balance_rows[bus], fraction, -mw)
                previous = exposed
                for label, (demand, injections) in bases.items():
                    network._set_rhs(None, injections, {bus: mw + protected.get(bus, 0) for bus, mw in demand.items()})
                    try:
                        network._optimize()
                        result[name, label] = max(0.0, min(1.0, fraction.X))
                    except dcopf.DCOPFInfeasible:
                        result[name, label] = None
        finally:
            model.dispose()
        return hour, result

    with ThreadPoolExecutor(workers) as executor:
        hours = dict(executor.map(check, range(HORIZON)))
    report = {}
    for name in mixes:
        report[name] = {}
        for base in ('reconstructed', 'gross_load'):
            valid = {hour: values[name, base] for hour, values in hours.items() if values[name, base] is not None}
            worst = min(valid, key=valid.get) if valid else None
            report[name][base] = dict(
                full_hybrid_dispatch_feasible_all_hours=len(valid) == HORIZON,
                infeasible_periods=sorted(set(hours) - set(valid)),
                minimum_exposed_grid_award_mw_per_rival=round(1000 * valid[worst], 3) if worst is not None else None,
                limiting_period=worst,
            )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--carried-scenario', type=Path, required=True)
    parser.add_argument('--public-installations', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    ranking = json.loads((args.output / 'bus_ranking.json').read_text())
    if ranking['manifest']['carried_sha256'] != scenario_fingerprint(args.carried_scenario):
        raise ValueError('The candidate ranking was built on a different carried grid.')
    if ranking['manifest']['gross_bus_totals_sha256'] != file_fingerprint(args.public_installations):
        raise ValueError('The candidate ranking was built with different public bus totals.')
    public = read_rows(args.public_installations)
    library = make_library(ranking, public)
    library_path = args.output / 'scenario_library.json'
    if library_path.exists():
        previous = json.loads(library_path.read_text())
        if any(library.get(name) != field for name, field in previous.items()):
            raise ValueError('Use a new output directory when changing or removing existing fields.')
    validation = validate_bids(library, args.carried_scenario)
    print(f'Validated {len(library)} distinct fields and {validation}.', flush=True)
    physical = check_informed_fields(library, args.carried_scenario, public, args.workers)
    if not all(case['full_hybrid_dispatch_feasible_all_hours'] for field in physical.values() for case in field.values()):
        raise ValueError(f'A six-hybrid seed did not support 1,500 MW for each equipped rival: {physical}')
    write_json(library_path, library)
    write_json(args.output / 'library_validation.json', dict(
        carried_sha256=ranking['manifest']['carried_sha256'], distinct_fields=len(library), **validation,
        hybrid_six=dict(method='Standby generators run at full output and new batteries stay idle. Hold the six hybrid requests and three fully backed tranches fixed. Use the lowest hourly maximum equal award to the three remaining 1,000 MW tranches as the feasible award across all 120 periods.',
                        results=physical)))
    print(json.dumps(physical, indent=2), flush=True)


if __name__ == '__main__':
    main()
