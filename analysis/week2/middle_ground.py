"""Screen Week 2 S1 equipment and siting alternatives against direct crowding."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
import json
from math import fsum
from pathlib import Path

import joint_competition as joint
import maximin
from team_strategy.contracts import Plan, SiteProposal


@dataclass(frozen=True)
class Bid:
    key: str
    plan: Plan


def uniform_bid(key, buses, generator=0, battery=0):
    connection = maximin.REQUEST_MW / len(buses)
    return Bid(key, Plan(tuple(
        SiteProposal(bus, connection, generator, battery, battery * 4) for bus in buses
    )))


PAIR = ("5262", "5263")
FOUR = ("5394", "3046", "6292", "8082")
SIX = (*PAIR, *FOUR)


def backed_four(key, backed_mw):
    return Bid(key, Plan((
        *(SiteProposal(bus, backed_mw, backed_mw, 0, 0) for bus in FOUR[:3]),
        SiteProposal(FOUR[3], maximin.REQUEST_MW - 3 * backed_mw, 0, 0, 0),
    )))


def alternate_grid_bid(key, backed_mw, grid_sites):
    return Bid(key, Plan((
        *(SiteProposal(bus, backed_mw, backed_mw, 0, 0) for bus in FOUR[:3]),
        *(SiteProposal(bus, connection, 0, 0, 0) for bus, connection in grid_sites),
    )))


BIDS = (
    uniform_bid("pair_partial_generation", PAIR, generator=300),
    uniform_bid("pair_battery", PAIR, battery=150),
    uniform_bid("four_grid_only", FOUR),
    uniform_bid("four_hybrid", FOUR, generator=100, battery=25),
    uniform_bid("six_grid_only", SIX),
    Bid("six_selective_generation", Plan(tuple(
        SiteProposal(bus, 250, 250 if bus in PAIR else 0, 0, 0) for bus in SIX
    ))),
    backed_four("four_targeted_450", 150),
    backed_four("four_targeted_750", 250),
    alternate_grid_bid("alternate_four_900", 300, (("5179", 600),)),
    alternate_grid_bid("alternate_five_750", 250, (("5179", 450), ("5350", 300))),
)
BACKGROUND = ("6003", "8155", "3048", "8043", "6197")
PAIR_CROWD = "direct_5262_5263"
FIXED_CROWD = {
    PAIR_CROWD: maximin.make_field(("5262", "5262", "5263", "5263", *BACKGROUND)),
    "direct_5394_3046": maximin.make_field(("5394", "5394", "3046", "3046", *BACKGROUND)),
    "direct_6292_8082": maximin.make_field(("6292", "6292", "8082", "8082", *BACKGROUND)),
    "broad_four": maximin.make_field((*FOUR, *BACKGROUND)),
    "broad_six": maximin.make_field((*SIX, *BACKGROUND[:3])),
    "direct_8082_heavy": maximin.make_field(("8082",) * 4 + BACKGROUND),
    "direct_5179_heavy": maximin.make_field(("5179",) * 4 + BACKGROUND),
    "direct_5350_heavy": maximin.make_field(("5350",) * 4 + BACKGROUND),
    "direct_5179_5350": maximin.make_field(("5179", "5179", "5350", "5350", *BACKGROUND)),
    "broad_alternate_four": maximin.make_field((*FOUR[:3], "5179", *BACKGROUND)),
    "broad_alternate_five": maximin.make_field((*FOUR[:3], "5179", "5350", *BACKGROUND[:4])),
}
BATTERY_CROWD = "direct_5394_3046_with_batteries"
FIXED_CROWD[BATTERY_CROWD] = {
    team: (label, Plan(tuple(
        SiteProposal(site.bus_id, site.connection_mw, 0, 85, 340)
        if site.bus_id in FOUR[:2] else site for site in plan.sites
    )))
    for team, (label, plan) in FIXED_CROWD["direct_5394_3046"].items()
}


def screening_fields(bid):
    if bid.key.startswith("pair_"):
        return (PAIR_CROWD,)
    if bid.key.startswith("alternate_"):
        fields = ("direct_5179_heavy", "direct_5394_3046", "direct_6292_8082")
        if bid.key == "alternate_four_900":
            return (*fields, "broad_alternate_four", PAIR_CROWD)
        return (*fields, "direct_5350_heavy", "direct_5179_5350", "broad_alternate_five", PAIR_CROWD)
    broad = "broad_four" if bid.key.startswith("four_") else "broad_six"
    return (PAIR_CROWD, "direct_5394_3046", "direct_6292_8082", broad)


def fields_for_phase(bids, phase):
    for bid in bids:
        if phase == "screen":
            fields = screening_fields(bid)
        else:
            fields = (*maximin.FIELD_DESCRIPTIONS, BATTERY_CROWD, "direct_8082_heavy")
        for field in fields:
            yield bid, field


def rivals_for(field):
    if field in FIXED_CROWD:
        return FIXED_CROWD[field]
    if field in maximin.EXTRA_FIELDS:
        return maximin.EXTRA_FIELDS[field]
    return joint.rival_plans(field)


def evaluate(output, bid, field):
    rivals = rivals_for(field)
    generator = fsum(site.generator_mw for site in bid.plan.sites)
    battery = fsum(site.storage_power_mw for site in bid.plan.sites)
    uses_storage = battery > 0 or any(
        site.storage_power_mw > 0 for _, plan in rivals.values() for site in plan.sites
    )
    job = (output, field, bid.key, generator, battery, uses_storage)
    return joint.evaluate(job, rivals, our_plan=bid.plan)


def report(output, bids):
    rows = []
    summaries = []
    for bid in bids:
        generator = fsum(site.generator_mw for site in bid.plan.sites)
        battery = fsum(site.storage_power_mw for site in bid.plan.sites)
        fields = (*screening_fields(bid), *maximin.FIELD_DESCRIPTIONS, BATTERY_CROWD, "direct_8082_heavy")
        observed = []
        for field in fields:
            case = f"{field}__{bid.key}__g{generator:g}_p{battery:g}"
            path = output / case / "result.json"
            if not path.is_file():
                continue
            result = json.loads(path.read_text())
            row = {
                "candidate": bid.key,
                "field": field,
                "status": result["status"],
                "allocated_mw": result.get("allocated_mw"),
                "score_usd": result.get("score_usd"),
                "case": case,
                "error": result.get("error"),
            }
            rows.append(row)
            if row["status"] == "valid":
                observed.append(row)
        if not observed:
            continue
        minimum_load = min(observed, key=lambda row: row["allocated_mw"])
        minimum_score = min(observed, key=lambda row: row["score_usd"])
        full_service = minimum_load["allocated_mw"] >= maximin.REQUEST_MW - maximin.AWARD_TOLERANCE_MW
        summaries.append({
            "candidate": bid.key,
            "valid_fields": len(observed),
            "expected_fields": len(fields),
            "sites": len(bid.plan.sites),
            "generator_mw": generator,
            "battery_mw": battery,
            "observed_minimum_mw": minimum_load["allocated_mw"],
            "minimum_load_field": minimum_load["field"],
            "observed_minimum_usd": minimum_score["score_usd"],
            "minimum_score_field": minimum_score["field"],
            "full_service_verified": full_service and len(observed) == len(fields),
            "full_service_disproved": not full_service,
        })
    if rows:
        maximin.write_csv(output / "matrix.csv", rows)
        maximin.write_csv(output / "ranking.csv", summaries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--phase", required=True, choices=("screen", "confirm"))
    parser.add_argument("--bid", action="append", choices=[bid.key for bid in BIDS])
    parser.add_argument("--field", action="append", choices=[*maximin.FIELD_DESCRIPTIONS, *FIXED_CROWD])
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    chosen = [bid for bid in BIDS if not args.bid or bid.key in args.bid]
    with ProcessPoolExecutor(max_workers=args.jobs) as executor:
        futures = {
            executor.submit(evaluate, args.output, bid, field): (bid.key, field)
            for bid, field in fields_for_phase(chosen, args.phase)
            if not args.field or field in args.field
        }
        for future in as_completed(futures):
            bid, field = futures[future]
            result = future.result()
            print(bid, field, result["status"], result.get("allocated_mw"),
                  result.get("score_usd"), result.get("wall_time_s"), result.get("error", ""), flush=True)
    report(args.output, BIDS)


if __name__ == "__main__":
    main()
