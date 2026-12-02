"""Compare fixed Week 2 S1 bids across matched nine-rival stress fields."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2, copytree

import joint_competition as joint
from team_strategy.contracts import Plan, SiteProposal

REQUEST_MW = 1500
AWARD_TOLERANCE_MW = 1e-5


@dataclass(frozen=True)
class Candidate:
    name: str
    location: str
    generator_mw: float = 0
    battery_mw: float = 0
    buses: tuple[str, ...] | None = None

    def case_name(self, field):
        return f"{field}__{self.location}__g{self.generator_mw:g}_p{self.battery_mw:g}"


CANDIDATES = (
    Candidate("Diversified 10-site grid-only", "ten_sites_joint"),
    Candidate("Top standalone 10-site grid-only", "ten_sites"),
    Candidate("Bus 6003 grid-only", "6003"),
    Candidate("Bus 8155 grid-only", "8155"),
    Candidate("Plan 1", "5033", battery_mw=5.5),
    Candidate("Bus 5033 with 85 MW battery", "5033", battery_mw=85),
    Candidate("Bus 5033 with full local generation", "5033", generator_mw=1500),
    Candidate("Diversified 6-site grid-only", "six_sites",
              buses=("3058", "5358", "6197", "6254", "8043", "8126")),
    Candidate("Bus 3048 grid-only", "3048"),
    Candidate("Two-bus grid-only at 5394 and 5263", "5394_5263", buses=("5394", "5263")),
    Candidate("Two-bus grid-only at 5262 and 5263", "5262_5263", buses=("5262", "5263")),
)

FIELD_DESCRIPTIONS = {
    "balanced": "Mixed equipment and broadly distributed locations.",
    "rank_crowd": "Mixed equipment and rivals clustered around top standalone buses.",
    "ptdf_adoption": "Mixed equipment and rivals favoring less-correlated buses.",
    "all_at_5033": "Nine grid-only teams at 5033.",
    "all_at_5033_with_batteries": "Nine teams at 5033 with 5.5 MW / 22 MWh each.",
    "all_at_5033_with_85mw_batteries": "Nine teams at 5033 with 85 MW / 340 MWh each.",
    "all_at_5033_with_generators": "Nine teams at 5033 with 300 MW local generation each.",
    "crowd_6003_8155": "Five grid-only rivals at 6003 and four at 8155.",
    "crowd_portfolio_buses": "Three grid-only rivals each at 2127, 5049, and 8057.",
    "crowd_3048_5045": "Six grid-only rivals at 3048 and three at 5045.",
}


def make_field(buses, generation=0):
    return {
        f"rival-{index:02d}": (
            "concentrated single-site rival",
            Plan((SiteProposal(bus, REQUEST_MW, generation, 0, 0),)),
        )
        for index, bus in enumerate(buses, 1)
    }


EXTRA_FIELDS = {
    "all_at_5033_with_generators": make_field(("5033",) * 9, generation=300),
    "crowd_6003_8155": make_field(("6003",) * 5 + ("8155",) * 4),
    "crowd_portfolio_buses": make_field(("2127",) * 3 + ("5049",) * 3 + ("8057",) * 3),
    "crowd_3048_5045": make_field(("3048",) * 6 + ("5045",) * 3),
}

CACHE_RUNS = (
    "week2-joint-competition",
    "week2-5033-equal-batteries",
    "week2-5033-battery-counter",
    "week2-nash-deviation-check",
)


def seed_case_cache(output, case):
    target = output / case
    if target.exists():
        return
    for directory in CACHE_RUNS:
        source = joint.ROOT / "runs" / directory / case
        result_file = source / "result.json"
        if result_file.is_file() and json.loads(result_file.read_text())["status"] == "valid":
            copytree(source / "inputs", target / "inputs")
            copy2(result_file, target / "result.json")
            return


def matched_inputs(output, field):
    hashes = None
    for candidate in CANDIDATES:
        directory = output / candidate.case_name(field) / "inputs"
        current = {
            path.name: sha256(path.read_bytes()).hexdigest()
            for path in sorted(directory.glob("rival-*.csv"))
        }
        if len(current) != 9 or (hashes is not None and current != hashes):
            raise ValueError(f"Rival inputs differ across candidates in {field}")
        hashes = current
    return hashes


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def report(output, results):
    rows = [
        {
            "candidate": candidate.name,
            "field": field,
            "status": result["status"],
            "allocated_mw": result.get("allocated_mw"),
            "score_usd": result.get("score_usd"),
            "class_allocated_mw": result.get("class_allocated_mw"),
            "competition_scope": result.get("competition_scope"),
            "case": candidate.case_name(field),
            "error": result.get("error"),
        }
        for candidate in CANDIDATES
        for field in FIELD_DESCRIPTIONS
        if (result := results.get((candidate, field))) is not None
    ]
    write_csv(output / "matrix.csv", rows)
    summaries = []
    for candidate in CANDIDATES:
        valid = [row for row in rows if row["candidate"] == candidate.name and row["status"] == "valid"]
        if len(valid) != len(FIELD_DESCRIPTIONS):
            continue
        lowest_score = min(valid, key=lambda row: row["score_usd"])
        lowest_load = min(valid, key=lambda row: row["allocated_mw"])
        full = sum(row["allocated_mw"] >= REQUEST_MW - AWARD_TOLERANCE_MW for row in valid)
        summaries.append({
            "candidate": candidate.name,
            "worst_score_usd": lowest_score["score_usd"],
            "worst_score_field": lowest_score["field"],
            "worst_award_mw": lowest_load["allocated_mw"],
            "worst_award_field": lowest_load["field"],
            "full_award_fields": full,
            "fields": len(valid),
        })
    if len(summaries) != len(CANDIDATES):
        raise RuntimeError(f"Complete coverage for {len(summaries)}/{len(CANDIDATES)} candidates. See matrix.csv.")
    ranked = sorted(summaries, key=lambda row: row["worst_score_usd"], reverse=True)
    full_award = [row for row in ranked if row["full_award_fields"] == len(FIELD_DESCRIPTIONS)]
    fallback = max(ranked, key=lambda row: (row["worst_award_mw"], row["worst_score_usd"]))
    first_result = next(iter(results.values()))
    write_csv(output / "ranking.csv", ranked)
    joint.save_json(output / "summary.json", {
        "week": 2,
        "submission": 1,
        "horizon": 120,
        "request_mw": REQUEST_MW,
        "full_award_tolerance_mw": AWARD_TOLERANCE_MW,
        "evaluator": first_result["evaluator"],
        "scenario_sha256": first_result["scenario_sha256"],
        "rules_sha256": first_result["rules_sha256"],
        "valid_cases": len(rows),
        "fields": FIELD_DESCRIPTIONS,
        "rival_input_sha256": {field: matched_inputs(output, field) for field in FIELD_DESCRIPTIONS},
        "candidates": [
            asdict(candidate) | {
                "buses": candidate.buses or joint.PORTFOLIOS.get(candidate.location, (candidate.location,)),
                "battery_mwh": 4 * candidate.battery_mw,
            }
            for candidate in CANDIDATES
        ],
        "unconstrained_maximin": ranked[0],
        "full_service_maximin_ties": [
            row["candidate"] for row in full_award
            if abs(row["worst_score_usd"] - full_award[0]["worst_score_usd"]) < 0.01
        ],
        "winner": full_award[0] if full_award else fallback,
        "ranking": ranked,
    })


def run_cases(output, pairs, jobs):
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    with ProcessPoolExecutor(max_workers=jobs) as executor:
        futures = {}
        for field, candidate in pairs:
            rivals = EXTRA_FIELDS[field] if field in EXTRA_FIELDS else joint.rival_plans(field)
            seed_case_cache(output, candidate.case_name(field))
            use_precheck = bool(candidate.battery_mw) or any(
                site.storage_power_mw > 0 for _, plan in rivals.values() for site in plan.sites
            )
            job = (output, field, candidate.location, candidate.generator_mw, candidate.battery_mw, use_precheck)
            futures[executor.submit(joint.evaluate, job, rivals, candidate.buses)] = candidate, field
        for future in as_completed(futures):
            candidate, field = futures[future]
            result = future.result()
            results[candidate, field] = result
            print(field, candidate.name, result["status"], result.get("allocated_mw"),
                  result.get("score_usd"), result.get("wall_time_s"), result.get("error", ""), flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    pairs = [(field, candidate) for field in FIELD_DESCRIPTIONS for candidate in CANDIDATES]
    report(args.output, run_cases(args.output, pairs, args.jobs))


if __name__ == "__main__":
    main()
