"""Run additional plausible rival fields against the frozen five-site bid."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from math import fsum, isclose
from pathlib import Path

from five_bus_search import (
    Field, OUTPUT, field_payload, layout_key, read_results, run_batch, save_library, write_results,
)
from joint_competition import RELEASE, load_context
from team_strategy.contracts import Plan, RoundKey, SiteProposal
from team_strategy.submissions.csv_export import plan_csv

FROZEN = OUTPUT / "final-5358"
DEFAULT_OUTPUT = OUTPUT / "followup-15"
FULL_TOLERANCE_MW = 1e-6


def bid(buses, *, battery=0, generator=0):
    buses = buses.split()
    count = len(buses)
    if len(set(buses)) != count:
        raise ValueError(f"Duplicate bus in rival bid: {buses}")
    return Plan(tuple(SiteProposal(bus, 1500 / count, generator / count,
                                   battery / count, 4 * battery / count) for bus in buses))


def field(description, bids):
    return Field({f"rival-{i:02d}": ("follow-up rival", plan) for i, plan in enumerate(bids, 1)},
                 "followup", description)


def followup_fields():
    # A mix of single sites and split bids away from most of our five buses.
    background = (
        bid("3048"), bid("5045 5295"), bid("2127 5360 6003"), bid("5049"),
        bid("5262 6254"), bid("6141 6292 8126"), bid("2096 3041 5451 7209 8112"),
    )
    fields = {}
    for target, companion in (
        ("2011", "2017 5204"), ("5015", "5063 5350"), ("5179", "5260 8043"),
        ("5358", "5239 2096"), ("8155", "8082 8043"),
    ):
        for power in (0, 10):
            bids = (bid(target, battery=power), bid(companion, battery=power), *background)
            name = f"joint_{target}_" + ("battery10" if power else "grid")
            equipment = ("Both focused rivals have 10 MW / 40 MWh of storage each."
                         if power else "Both focused rivals are grid-only.")
            fields[name] = field(f"One 1,500 MW rival at {target} plus a second rival at "
                                 f"{companion.replace(' ', ' and ')}. {equipment}", bids)
    fields["dual_2011_5358"] = field(
        "Single-site grid-only rivals at 2011 and 5358, with seven rivals on other bids.",
        (bid("2011"), bid("5358"), *background),
    )
    fields["dual_5015_8155_hybrid"] = field(
        "Separate single-site rivals at 5015 and 8155. The 8155 rival has 50 MW / 200 MWh of storage.",
        (bid("5015"), bid("8155", battery=50), *background),
    )
    fields["two_distributed_imitators"] = field(
        "Two five-site rivals each reuse four of our five buses, with different fifth sites.",
        (bid("2011 5015 5179 5358 6292"), bid("2011 5015 5179 8155 8082"), *background),
    )
    fields["split_overlap_storage"] = field(
        "Three rivals place split bids across six buses around 5179, 5358 and 8155. "
        "Two of the three have 25 MW / 100 MWh each.",
        (bid("5179 8043", battery=25), bid("5358 5239"), bid("8155 8082", battery=25), *background[:6]),
    )
    fields["split_overlap_local_supply"] = field(
        "Three rivals split their bids across seven buses. One has 150 MW of local generation "
        "and 25 MW / 100 MWh of storage, and another has 30 MW / 120 MWh of storage.",
        (bid("2011 5015", battery=25, generator=150), bid("5179 5358 8155", battery=30),
         bid("5063 5239"), *background[:6]),
    )
    return fields


def rival_signature(rivals):
    columns = ("bus", "request_mw", "generator_mw", "battery_mw", "battery_mwh")
    return tuple(sorted(tuple(sorted(tuple(site[k] for k in columns) for site in sites))
                        for sites in rivals.values()))


def check_scenarios(fields, *, prior_runs=()):
    signatures = set()
    for run in (FROZEN, *prior_runs):
        saved = json.loads((run / "scenario_library.json").read_text())
        signatures.update(rival_signature(spec["rivals"]) for spec in saved.values())
    for name, field in fields.items():
        rivals = field_payload(field)
        if len(rivals) != 9 or any(not isclose(fsum(s["request_mw"] for s in sites), 1500,
                                               abs_tol=1e-6, rel_tol=0) for sites in rivals.values()):
            raise ValueError(f"{name}: expected nine 1,500 MW rival requests")
        signature = rival_signature(rivals)
        if signature in signatures:
            raise ValueError(f"{name}: duplicates a frozen or follow-up scenario")
        signatures.add(signature)
        at_bus = Counter()
        teams_at_bus = Counter()
        for sites in rivals.values():
            for s in sites:
                at_bus[s["bus"]] += s["request_mw"]
                teams_at_bus[s["bus"]] += 1
        if max(at_bus.values()) > 2250 or max(teams_at_bus.values()) > 3:
            raise ValueError(f"{name}: exceeds the follow-up concentration limit")


def check_bid():
    manifest = json.loads((FROZEN / "verified_bid.json").read_text())
    raw = (FROZEN / manifest["file"]).read_bytes()
    if sha256(raw).hexdigest() != manifest["sha256"]:
        raise ValueError("Frozen bid hash changed")
    rows = tuple(csv.DictReader(raw.decode().splitlines()))
    context = load_context(release_file=RELEASE, round=RoundKey(2, 1), team_id="our-team")
    buses = tuple(row["bus_id"] for row in rows)
    expected = Plan(tuple(SiteProposal(bus, 300.0) for bus in buses))
    if len(buses) != 5 or len(set(buses)) != 5 or plan_csv(expected, context).encode() != raw:
        raise ValueError("Follow-up must submit the exact frozen grid-only bid")
    return buses, raw, context


def report(output, fields, buses, raw, context):
    result_by_name = {row["field"]: row for row in read_results(output)}
    valid = []
    unresolved = []
    for name, field in fields.items():
        row = result_by_name.get(name, {})
        case = output / "cases" / f"{name}__{layout_key(buses)}__g0_p0" / "inputs" / "our-team.csv"
        if not case.is_file() or case.read_bytes() != raw:
            raise ValueError(f"{name}: evaluated bid differs from the frozen CSV")
        if (row.get("status") != "valid" or row.get("scenario_sha256") != context.scenario_fingerprint
                or row.get("rules_sha256") != context.rules_fingerprint
                or row.get("competition_scope") not in {"joint", "joint_projection"}
                or len(row.get("team_scores", ())) != 10):
            unresolved.append({"scenario": name, "error": row.get("error", "Invalid or missing joint result")})
            continue
        values = {site["bus_id"]: site["connection_capacity_mw"] for site in row["our_sites"]}
        awards = {bus: values.get(bus, 0.0) for bus in buses}
        if not isclose(fsum(awards.values()), row["allocated_mw"], abs_tol=1e-6, rel_tol=0):
            raise ValueError(f"{name}: site award sum differs from the evaluator total")
        valid.append({"scenario": name, "description": field.description,
                      "awarded_mw": row["allocated_mw"], "class_awarded_mw": row["class_allocated_mw"],
                      "awards_by_bus_mw": awards})
    shortfalls = [row for row in valid if row["awarded_mw"] < 1500 - FULL_TOLERANCE_MW]
    summary = {"frozen_bid_sha256": sha256(raw).hexdigest(), "horizon_hours": context.horizon,
               "scenarios": len(fields), "full_awards": len(valid) - len(shortfalls),
               "valid_evaluations": len(valid), "minimum_mw": min((r["awarded_mw"] for r in valid), default=None),
               "shortfalls": sorted(shortfalls, key=lambda r: r["awarded_mw"]),
               "unresolved": unresolved, "results": valid}
    (output / "followup_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2), flush=True)
    return unresolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    buses, raw, context = check_bid()
    fields = followup_fields()
    check_scenarios(fields)
    save_library(args.output, fields)
    # Run paired cases together so the role of storage can be checked promptly.
    run_batch(args.output, [(name, field, buses) for name, field in fields.items()],
              args.workers, use_gurobi=True)
    write_results(args.output)
    if report(args.output, fields, buses, raw, context):
        raise SystemExit("At least one follow-up scenario needs a valid joint result")


if __name__ == "__main__":
    main()
