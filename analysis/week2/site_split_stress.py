"""Run matched grid-only site-count experiments for Week 2 Submission 1.

The main field moves one full-size rival per step, first onto the two-site
layout and then onto the new third site. The secondary fields test a different
background and joint crowding around alternative locations.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from dataclasses import replace
from hashlib import sha256
from math import fsum
from pathlib import Path

import joint_competition as joint
from maximin import make_field
from team_strategy.context import load_context
from team_strategy.contracts import RoundKey
from tools.activsg2000 import dcopf


BASELINE = tuple("3053 6062 2002 5049 5204 6003 6197 8057 8112".split())
FIELDS = {
    "baseline": BASELINE,
    "crowd_two": ("8087", *BASELINE[1:]),
    "crowd_three": ("8087", "7209", *BASELINE[2:]),
    "crowd_three_other_background": tuple("8087 7209 2127 3058 5049 5358 6197 6254 8126".split()),
    "crowd_hubs": tuple("5179 5358 8043 8057 3048 3046 3058 5260 5263".split()),
}
LAYOUTS = {
    "nested_2": ("8087", "3048"),
    "nested_3": ("8087", "3048", "7209"),
    "nested_4": ("8087", "3048", "7209", "5262"),
    "nested_5": ("8087", "3048", "7209", "5262", "8155"),
    "nested_6": ("8087", "3048", "7209", "5262", "8155", "5179"),
    "alternate_1": ("5179",),
    "alternate_1_8155": ("8155",),
    "alternate_2": ("5262", "5263"),
    "relocate_1_of_2": ("3048", "5262"),
    "relocate_1_of_3": ("8087", "3048", "5262"),
    "low_capacity_3": ("8087", "3048", "3051"),
}


def run(output, cases, workers):
    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = {}
        for field, layout in cases:
            assert len(FIELDS[field]) == len(set(FIELDS[field])) == 9
            job = (output, field, layout, 0, 0, False)
            future = executor.submit(joint.evaluate, job, make_field(FIELDS[field]), LAYOUTS[layout])
            futures[future] = (field, layout)
        results = {}
        for future in as_completed(futures):
            case = futures[future]
            result = future.result()
            if result["status"] != "valid":
                raise RuntimeError(f"{case}: {result['error']}")
            results[case] = result
            print(*case, round(result["allocated_mw"], 6), round(result["wall_time_s"], 2), flush=True)
    return results


def report(output, results):
    rows = []
    hashes = {}
    for (field, layout), data in sorted(results.items()):
        inputs = output / f"{field}__{layout}__g0_p0" / "inputs"
        rival_hashes = [sha256(path.read_bytes()).hexdigest() for path in sorted(inputs.glob("rival-*.csv"))]
        if len(rival_hashes) != 9 or rival_hashes != hashes.setdefault(field, rival_hashes):
            raise RuntimeError(f"Rival input mismatch in {field}")
        rows.append({
            "field": field,
            "layout": layout,
            "sites": len(LAYOUTS[layout]),
            "buses": " ".join(LAYOUTS[layout]),
            "rival_buses": " ".join(FIELDS[field]),
            "our_award_mw": round(data["allocated_mw"], 6),
            "our_site_awards_mw": " ".join(
                f'{site["bus_id"]}={site["connection_capacity_mw"]:.6f}' for site in data["our_sites"]
            ),
            "class_award_mw": round(data["class_allocated_mw"], 6),
            "scope": data["competition_scope"],
            "scenario_sha256": data["scenario_sha256"],
            "rules_sha256": data["rules_sha256"],
        })
    with (output / "matrix.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    joint.save_json(output / "rival_input_sha256.json", hashes)


def transmission_check(output):
    """Change only branch ratings at the full 15 GW request."""
    context = load_context(release_file=joint.RELEASE, round=RoundKey(2, 1), team_id="our-team")
    artifact = dcopf.load_prepared_artifact(context.scenario_dir)
    periods = [
        dcopf.prepared_period_inputs(context.scenario_dir, artifact, period_index=index)
        for index in range(context.horizon)
    ]
    _, generators, branches, _ = periods[0]
    for _, hour_generators, hour_branches, _ in periods:
        if (hour_generators, hour_branches) != (generators, branches):
            raise ValueError("The transmission check requires a static network and generation limits")
    reserve, reserve_period = min(
        (fsum(unit.p_max_mw for unit in generators) + fsum(injections.values())
         - fsum(bus.demand_mw for bus in buses) - 15_000, index)
        for index, (buses, _, _, injections) in enumerate(periods)
    )
    result = {
        "horizon": context.horizon,
        "scenario_sha256": context.scenario_fingerprint,
        "full_class_grid_request_mw": 15_000,
        "minimum_generation_reserve_mw": reserve,
        "minimum_reserve_period": reserve_period,
        "cases": [],
    }
    cases = (
        ("crowd_two", "nested_2", "b03134", "8087"),
        ("crowd_three", "nested_3", "b02709", "7209"),
        ("crowd_three_other_background", "nested_3", "b02709", "7209"),
    )
    for field, layout, branch_id, target_bus in cases:
        locations = LAYOUTS[layout]
        additional = Counter({bus: 1500 for bus in FIELDS[field]})
        additional.update({bus: 1500 / len(locations) for bus in locations})
        branch = next(item for item in branches if item.branch_id == branch_id)
        local_capacity = min(
            fsum(unit.p_max_mw for unit in generators if unit.bus_id == target_bus)
            + injections.get(target_bus, 0)
            - next(bus.demand_mw for bus in buses if bus.bus_id == target_bus)
            for buses, _, _, injections in periods
        )
        case = {
            "field": field,
            "layout": layout,
            "bus": target_bus,
            "branch": branch_id,
            "branch_rating_mw": branch.thermal_limit_mw,
            "local_generation_net_of_base_demand_mw": local_capacity,
            "new_demand_at_bus_mw": additional[target_bus],
            "shortfall_at_minimum_local_capacity_mw": max(
                0, additional[target_bus] - local_capacity - branch.thermal_limit_mw
            ),
        }
        for label, loosen in (
            ("rated", set()), ("target_branch_relaxed", {branch_id}),
            ("all_branch_ratings_relaxed", {item.branch_id for item in branches}),
        ):
            ratings = tuple(
                replace(item, thermal_limit_mw=100_000) if item.branch_id in loosen else item
                for item in branches
            )
            model = dcopf.GurobiReusableDCOPFModel(
                buses=periods[0][0], generators=generators, branches=ratings, base_mva=100.0
            )
            failed = []
            try:
                for index, (buses, _, _, injections) in enumerate(periods):
                    demands = {bus.bus_id: bus.demand_mw + additional[bus.bus_id] for bus in buses}
                    try:
                        model.solve(None, injections, demand_mw_by_bus=demands, return_result=False)
                    except dcopf.DCOPFInfeasible:
                        failed.append(index)
            finally:
                model._model.dispose()
            case[label] = {"feasible_hours": context.horizon - len(failed), "infeasible_periods": failed}
        result["cases"].append(case)
        print(field, layout, {key: case[key]["feasible_hours"] for key in (
            "rated", "target_branch_relaxed", "all_branch_ratings_relaxed"
        )}, flush=True)
    output.mkdir(parents=True, exist_ok=True)
    joint.save_json(output / "transmission_check.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--jobs", default=4, type=int)
    parser.add_argument("--case", nargs=2, metavar=("FIELD", "LAYOUT"), action="append")
    parser.add_argument("--transmission-check", action="store_true")
    args = parser.parse_args()
    if args.transmission_check:
        transmission_check(args.output)
        return
    cases = args.case or [
        ("baseline", "nested_2"),
        ("crowd_two", "nested_2"),
        ("crowd_two", "nested_3"),
        ("crowd_two", "low_capacity_3"),
        ("crowd_three", "nested_2"),
        ("crowd_three", "nested_3"),
        ("crowd_three", "nested_4"),
        ("crowd_three", "nested_5"),
        ("crowd_three", "nested_6"),
        ("crowd_three", "relocate_1_of_3"),
        *((field, alternate)
          for field in ("baseline", "crowd_two", "crowd_three")
          for alternate in ("alternate_1", "alternate_1_8155", "alternate_2", "relocate_1_of_2")),
        *(("crowd_three_other_background", layout)
          for layout in ("nested_3", "nested_4", "nested_5", "nested_6",
                         "alternate_1", "alternate_1_8155", "alternate_2")),
        *(("crowd_hubs", layout)
          for layout in ("nested_2", "nested_4", "alternate_1", "alternate_1_8155", "alternate_2")),
    ]
    report(args.output, run(args.output, cases, args.jobs))


if __name__ == "__main__":
    main()
