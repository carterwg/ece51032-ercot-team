"""Run standalone and electrical corridor screens for five fixed 300 MW bids."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.spatial.distance import pdist
from scipy.spatial.distance import squareform

WEEK2 = Path(__file__).resolve().parent
ROOT = WEEK2.parents[1]
OUT = ROOT / "runs/week2-five-bus-prescreen"

from line_siting import Ramp, SCREEN_HOURS, TOPOLOGIES, setup
from team_strategy.clustering.groups import ptdf_features
from tools.activsg2000 import dcopf

TARGET = 300.0
TOLERANCE = 1e-5
GROUP_COUNT = 15


def read_csv(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def check_borderline(bus_id, periods):
    buses, generators, branches, _ = periods[0]
    network = dcopf.GurobiReusableDCOPFModel(
        buses=buses, generators=generators, branches=branches, base_mva=100
    )
    assert all(g == generators and lines == branches for _, g, lines, _ in periods)
    network._model.Params.FeasibilityTol = 1e-8
    failed = []
    try:
        for hour, (buses, generators, branches, injections) in enumerate(periods):
            demand = {bus.bus_id: bus.demand_mw for bus in buses}
            demand[bus_id] += TARGET
            try:
                network.solve(None, injections, demand_mw_by_bus=demand, return_result=False)
            except dcopf.DCOPFInfeasible:
                failed.append(hour)
    finally:
        network._model.dispose()
    return failed


def corridor_groups(features, count):
    """Split dispersed groups along their strongest electrical differences."""
    groups = [list(range(len(features)))]
    while len(groups) < count:
        # Split the group with greatest total within-group scatter.
        index = max(range(len(groups)), key=lambda k: float(
            np.square(features[groups[k]] - features[groups[k]].mean(axis=0)).sum()
        ))
        group = groups.pop(index)
        points = features[group]
        centered = points - points.mean(axis=0)
        _, _, directions = np.linalg.svd(centered, full_matrices=False)
        axis = directions[0]
        if axis[np.argmax(abs(axis))] < 0:
            axis = -axis
        order = np.argsort(centered @ axis, kind="stable")
        ordered = points[order]
        prefix = np.cumsum(ordered, axis=0)
        # Require each child to keep at least one quarter of its parent.
        minimum = max(2, int(np.ceil(len(group) / 4)))
        choices = np.arange(minimum, len(group) - minimum + 1)
        left = prefix[choices - 1]
        right = prefix[-1] - left
        explained = (np.square(left).sum(axis=1) / choices +
                     np.square(right).sum(axis=1) / (len(group) - choices))
        cut = int(choices[np.argmax(explained)])
        groups.extend([sorted(group[i] for i in order[:cut]), sorted(group[i] for i in order[cut:])])
    return sorted(groups, key=lambda group: group[0])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    context, periods = setup()
    data = {r["bus_id"]: r for r in read_csv(WEEK2 / "bus_screening_metrics_all_2000.csv")}
    manifest = json.loads((WEEK2 / "bus_ranking_manifest.json").read_text())
    assert manifest["scenario_sha256"] == context.scenario_fingerprint
    assert {b.bus_id for b in periods[0][0]} == set(data)
    ids = []
    stage1 = {}
    borderline = {}
    for bus, row in sorted(data.items(), key=lambda pair: int(pair[0])):
        low = float(row["hosting_capacity_lower_bound_mw"])
        high = float(row["hosting_capacity_upper_bound_mw"])
        if low >= TARGET:
            stage1[bus] = "pass_by_bound"
            ids.append(bus)
        elif high < TARGET:
            stage1[bus] = "below_300_by_bound"
        else:
            failed = check_borderline(bus, periods)
            borderline[bus] = failed
            stage1[bus] = "borderline_failed_dispatch" if failed else "pass_by_120_period_dispatch"
            if not failed:
                ids.append(bus)
    print("Standalone:", Counter(stage1.values()), borderline, flush=True)

    branch_data = periods[109][2]
    branches = {line.branch_id: line for line in branch_data}
    neighbors = defaultdict(set)
    ratings = defaultdict(list)
    for line in branch_data:
        for at, adjacent in ((line.from_bus_id, line.to_bus_id), (line.to_bus_id, line.from_bus_id)):
            neighbors[at].add(adjacent)
            if line.thermal_limit_mw > 0:
                ratings[at].append(line.thermal_limit_mw)

    archive = WEEK2 / "results/line_siting"
    prior = json.loads((archive / "screened_bids.json").read_text())
    assert prior["scenario_sha256"] == context.scenario_fingerprint
    line_fields = defaultdict(set)
    for row in read_csv(WEEK2 / "results/five_bus_prescreen/limiting_lines.csv"):
        if float(row["gain_from_1mw_rating_increase_mw"]) > 1e-5:
            line_fields[f'{row["branch"]}:{row["direction"]}'].add(row["field"])
    reference = manifest["ptdf_reference_bus"]
    # Compute each physical branch once. Opposite directions carry the same
    # distance information, so weight the union of fields for that branch.
    branch_fields = defaultdict(set)
    for signature, fields in line_fields.items():
        branch_fields[signature.split(":")[0]].update(fields)
    archive_branch_count = len(branch_fields)
    prior_rows = read_csv(WEEK2 / "bus_ptdf_diversified_top20.csv")
    prior_rows += read_csv(WEEK2 / "bus_diversified_top20.csv")
    for row in prior_rows:
        for signature in filter(None, row["materially_limiting_signed_branches"].split(";")):
            branch_fields.setdefault(signature.split(":")[0], set())
    features = ptdf_features(SimpleNamespace(buses=periods[109][0], branches=branch_data),
                             ids, [f"{branch}:upper" for branch in branch_fields], reference_bus=reference)
    branch_names = [name.split(":")[0] for name in features["signatures"]]
    flow = TARGET * np.array(features["rating_normalized_load_ptdf"])
    weights = np.array([1 + len(branch_fields[name]) for name in branch_names], dtype=float)
    # Keep signed branch differences while moderating unusually large local impacts.
    damped = 0.20 * np.arcsinh(flow / 0.20)
    weighted = damped * np.sqrt(weights / weights.sum())
    distances = squareform(pdist(weighted))
    clusters = corridor_groups(weighted, GROUP_COUNT)
    assert len(clusters) == GROUP_COUNT
    diversity_rank = {row["bus_id"]: int(row["ptdf_diversity_order"])
                      for row in read_csv(WEEK2 / "bus_ptdf_diversified_top20.csv")}

    all_probes = []
    extra_hub_probes = []
    summary = []
    membership = {}
    settings = [(field, hour) for field in TOPOLOGIES for hour in SCREEN_HOURS]
    models = {}
    try:
        for field, hour in settings:
            models[field, hour] = Ramp(periods[hour], field)
        for number, group in enumerate(clusters, 1):
            center = weighted[group].mean(axis=0)
            center_dist = {i: float(np.linalg.norm(weighted[i] - center)) for i in group}
            medoid_order = sorted(group, key=lambda i: (float(distances[i, group].mean()), int(ids[i])))
            hosting_order = sorted(group, key=lambda i: (-float(data[ids[i]]["hosting_capacity_lower_bound_mw"]), int(ids[i])))
            incident_order = sorted(group, key=lambda i: (-sum(ratings[ids[i]]), -len(neighbors[ids[i]]), int(ids[i])))
            prior_order = sorted((i for i in group if ids[i] in diversity_rank), key=lambda i: diversity_rank[ids[i]])
            # Include the most typical buses and alternatives picked by separate evidence.
            controls = {"8087", "3048", "7209", "5262", "8155", "5179", "5263", "2011", "6254", "6141", "1081", "3041", "3058"}
            control_members = [i for i in group if ids[i] in controls]
            candidates = list(dict.fromkeys(
                medoid_order[:3] + hosting_order[:2] + incident_order[:1] + prior_order[:1] + control_members
            ))
            results = {}

            def probe(i):
                if i in results:
                    return
                bus = ids[i]
                cases = []
                for (field, hour), model in models.items():
                    maximum = float(model.evaluate((bus,)))
                    active = sorted(((abs(row.Pi), name) for name, row in model.rows.items()
                                     if abs(row.Pi) > 1e-6), reverse=True)
                    case = dict(group=number, bus_id=bus, field=field, period=hour,
                                max_incremental_mw=round(maximum, 6), supports_300=maximum >= TARGET - TOLERANCE,
                                limiting_signed_lines=";".join(name for _, name in active[:4]))
                    cases.append(case)
                    all_probes.append(case)
                results[i] = cases

            for i in candidates:
                probe(i)
            if max(sum(r["supports_300"] for r in cases) for cases in results.values()) < len(settings):
                for i in list(dict.fromkeys(medoid_order[:10] + hosting_order[:8] + incident_order[:3])):
                    probe(i)

            def rank(i):
                cases = results[i]
                return (-sum(r["supports_300"] for r in cases),
                        -round(min(r["max_incremental_mw"] for r in cases), 3),
                        center_dist[i], -float(data[ids[i]]["hosting_capacity_lower_bound_mw"]),
                        -sum(ratings[ids[i]]), -len(neighbors[ids[i]]), int(ids[i]))

            seed_winner = min(results, key=rank)
            hub = ("hub_mix", 109)
            seed_worst = min(results[seed_winner], key=lambda r: r["max_incremental_mw"])
            if sum(r["supports_300"] for r in results[seed_winner]) == 5 and (seed_worst["field"], seed_worst["period"]) == hub:
                # Any other bus that misses this one probe must beat the
                # incumbent's worst MW to win. Also verify close alternatives.
                for i in medoid_order:
                    if i in results:
                        continue
                    maximum = float(models[hub].evaluate((ids[i],)))
                    extra_hub_probes.append(dict(group=number, bus_id=ids[i], field=hub[0], period=hub[1],
                                                 max_incremental_mw=round(maximum, 6)))
                    if maximum >= seed_worst["max_incremental_mw"] - 25:
                        probe(i)
            finalists = sorted(results, key=rank)
            winner = finalists[0]
            runner = finalists[1] if len(finalists) > 1 else None
            bus = ids[winner]
            lower = float(data[bus]["hosting_capacity_lower_bound_mw"])
            primary = sorted(range(len(branch_names)), key=lambda j: -abs(flow[winner, j]) * weights[j])[:3]
            impacts = []
            for j in primary:
                line = branches[branch_names[j]]
                arrow = (line.from_bus_id, line.to_bus_id) if flow[winner, j] >= 0 else (line.to_bus_id, line.from_bus_id)
                impacts.append(f"{line.branch_id} {arrow[0]}→{arrow[1]} {abs(flow[winner,j])*100:.1f}%")
            worst = min(results[winner], key=lambda r: r["max_incremental_mw"])
            runner_worst = min((r["max_incremental_mw"] for r in results[runner]), default=None) if runner is not None else None
            worst_gap = worst["max_incremental_mw"] - runner_worst if runner_worst is not None else None
            pass_count = sum(r["supports_300"] for r in results[winner])
            runner_passes = sum(r["supports_300"] for r in results[runner]) if runner is not None else None
            diameter = float(distances[np.ix_(group, group)].max())
            flag = []
            if pass_count < len(settings):
                flag.append("representative below 300 in at least one rival probe")
            if runner is None:
                flag.append("single eligible bus in this group")
            elif runner_passes == pass_count and abs(worst_gap) <= 25:
                flag.append("runner-up within 25 MW")
            summary.append(dict(group=number, group_size=len(group), probed_buses=len(results),
                                representative=bus, runner_up=ids[runner] if runner is not None else "",
                                medoid=ids[medoid_order[0]], standalone_lower_bound_mw=lower,
                                stressed_passes=pass_count, stressed_total=len(settings),
                                worst_probe_mw=worst["max_incremental_mw"], worst_field=worst["field"],
                                worst_period=worst["period"], runner_up_passes=runner_passes,
                                runner_up_worst_mw=runner_worst, worst_probe_limiters=worst["limiting_signed_lines"],
                                signed_ptdf_impacts_300mw="; ".join(impacts), neighbor_count=len(neighbors[bus]),
                                incident_rating_sum_mw=round(sum(ratings[bus]), 3),
                                incident_rating_min_mw=round(min(ratings[bus]), 3),
                                incident_rating_max_mw=round(max(ratings[bus]), 3),
                                diameter_pct_rating_weighted=round(100*diameter, 4),
                                rep_to_medoid_pct_rating_weighted=round(100*distances[winner, medoid_order[0]], 4),
                                overlapping_previous_ptdf_shortlist=len(prior_order), flags="; ".join(flag)))
            for i in group:
                membership[ids[i]] = dict(group=number,
                                          role="representative" if i == winner else "runner_up" if i == runner else
                                               "probed" if i in results else "mapped_only",
                                          distance_to_representative_pct=round(100*distances[i, winner], 5))
            print("Group", number, "size", len(group), "selected", bus, "pass", pass_count, "worst",
                  round(worst["max_incremental_mw"], 2), flush=True)
    finally:
        for model in models.values():
            model.model.dispose()

    threshold = float(np.quantile([row["diameter_pct_rating_weighted"] for row in summary], .75))
    for row in summary:
        if row["diameter_pct_rating_weighted"] > threshold:
            row["flags"] = "; ".join(filter(None, [row["flags"], "group diameter in upper quartile"]))
    mapping = []
    for bus in sorted(data, key=int):
        r = data[bus]
        mapping.append(dict(bus_id=bus, stage1=stage1[bus],
                            standalone_lower_bound_mw=r["hosting_capacity_lower_bound_mw"],
                            standalone_upper_bound_mw=r["hosting_capacity_upper_bound_mw"],
                            composite_rank=r["overall_rank"], neighbor_count=len(neighbors[bus]),
                            incident_rating_sum_mw=round(sum(ratings[bus]), 3),
                            **membership.get(bus, {"group": "", "role": "", "distance_to_representative_pct": ""})))
    write_csv(OUT / "standalone_and_group_mapping.csv", mapping)
    write_csv(OUT / "corridor_shortlist.csv", summary)
    write_csv(OUT / "stress_probes.csv", all_probes)
    if extra_hub_probes:
        write_csv(OUT / "additional_hub_probes.csv", extra_hub_probes)
    metadata = dict(scenario_sha256=context.scenario_fingerprint, standalone_counts=dict(Counter(stage1.values())),
                    borderline_failed_periods=borderline, critical_branch_count=len(branch_names),
                    branches_from_rival_ramps=archive_branch_count,
                    critical_branch_field_weights={name: 1 + len(branch_fields[name]) for name in branch_names},
                    distance_transform="0.20 * asinh(signed change / rating / 0.20)",
                    group_method="divisive first principal component with a 25% minimum child share",
                    reference_bus=reference, max_nodal_residual=features["max_nodal_residual"],
                    groups=len(clusters), probe_fields_hours=settings,
                    distinct_probed_buses=len({r["bus_id"] for r in all_probes}),
                    full_set_probe_count=len(all_probes),
                    additional_hub_probe_count=len(extra_hub_probes),
                    previous_ptdf_overlap=[row["representative"] for row in summary if row["representative"] in diversity_rank])
    (OUT / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")


if __name__ == "__main__":
    main()
