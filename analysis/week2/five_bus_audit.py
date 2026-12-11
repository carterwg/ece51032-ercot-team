"""Summarize five-bus campaigns and validate a frozen candidate export."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

from five_bus_search import DESIRED_MW, FULL_MW, OUTPUT, benchmarks, layout_key, read_results, write_results
from joint_competition import EVALUATOR_VERSION, RELEASE, load_context
from team_strategy.contracts import RoundKey


def read_campaign(output):
    fields = json.loads((output / "scenario_library.json").read_text())
    results = defaultdict(dict)
    for result in read_results(output):
        results[result["location"]][result["field"]] = result
    return fields, results


def records_for(by_field, names):
    return [by_field[name] for name in sorted(names) if by_field.get(name, {}).get("status") == "valid"]


def metrics(results):
    if not results:
        return {"valid_cases": 0}
    awards = [case["allocated_mw"] for case in results]
    worst = min(results, key=lambda case: (case["allocated_mw"], case["field"]))
    return {"valid_cases": len(awards), "minimum_mw": min(awards), "worst_field": worst["field"],
            "full_awards": sum(mw >= FULL_MW for mw in awards), "mean_mw": fsum(awards) / len(awards),
            "fields_below_target": {case["field"]: case["allocated_mw"] for case in results
                                    if case["allocated_mw"] < DESIRED_MW}}


def bid_path(output, layout, field):
    return output / "cases" / f"{field}__{layout}__g0_p0" / "inputs/our-team.csv"


def summarize(output):
    fields, results = read_campaign(output)
    categories = ("qualifying", "holdout", "diagnostic")
    names = {cat: [name for name, field in fields.items() if field["category"] == cat]
             for cat in categories}
    complete = {}
    definitions = {layout_key(buses): name for name, buses in benchmarks().items()}
    for layout, cases in results.items():
        complete[layout] = {"role": definitions.get(layout, "candidate")}
        for category, category_names in names.items():
            category_results = records_for(cases, category_names)
            summary = metrics(category_results)
            summary["pending"] = sorted(set(category_names) - {result["field"] for result in category_results})
            complete[layout][category] = summary
    return complete


def freeze_layout(output, layout):
    fields, results = read_campaign(output)
    qualifying = sorted(name for name, field in fields.items() if field["category"] == "qualifying")
    holdouts = sorted(name for name, field in fields.items() if field["category"] == "holdout")
    if any(name in results[layout] for name in holdouts):
        raise ValueError("Freeze the candidate before opening the holdout results")
    rows = records_for(results[layout], qualifying)
    if len(rows) != len(qualifying) or any(row["allocated_mw"] < DESIRED_MW for row in rows):
        raise ValueError("A candidate must pass every qualifying case before being frozen")
    bid_hashes = {sha256(bid_path(output, layout, name).read_bytes()).hexdigest()
                  for name in qualifying}
    if len(bid_hashes) != 1:
        raise ValueError("The qualifying cases used different candidate CSVs")
    library = json.loads((output / "scenario_library.json").read_text())
    relevant = {name: library[name] for name in qualifying + holdouts}
    payload = {"layout": layout, "qualifying": qualifying, "holdouts": holdouts,
               "scenario_sha256": sha256(json.dumps(relevant, sort_keys=True).encode()).hexdigest(),
               "bid_sha256": bid_hashes.pop(),
               "qualification": metrics(rows)}
    path = output / f"frozen_{layout}.json"
    with path.open("x") as stream:
        json.dump(payload, stream, indent=2)
        stream.write("\n")
    return payload


def validate_bid(output, layout, holdouts):
    fields, results = read_campaign(output)
    qualifying = {name for name, field in fields.items() if field["category"] == "qualifying"}
    diagnostics = {name for name, field in fields.items() if field["category"] == "diagnostic"}
    used_holdouts = set(holdouts)
    if not used_holdouts or any(fields.get(name, {}).get("category") != "holdout" for name in used_holdouts):
        raise ValueError("Name the frozen holdout fields used to verify this bid")
    frozen = json.loads((output / f"frozen_{layout}.json").read_text())
    relevant = {name: fields[name] for name in sorted(qualifying | used_holdouts)}
    if (frozen["layout"] != layout or set(frozen["qualifying"]) != qualifying
            or set(frozen["holdouts"]) != used_holdouts
            or frozen["scenario_sha256"] != sha256(json.dumps(relevant, sort_keys=True).encode()).hexdigest()):
        raise ValueError("Verification fields differ from the frozen qualifying and holdout suite")
    cases = results[layout]
    names = sorted(qualifying | used_holdouts | diagnostics)
    expected_buses = set(layout.split("_"))
    request_hashes = set()
    request = None
    context = load_context(release_file=RELEASE, round=RoundKey(2, 1), team_id="our-team")
    for name in names:
        result = cases.get(name, {})
        if (result.get("status") != "valid" or result.get("competition_scope") not in {"joint", "joint_projection"}
                or result.get("scenario_sha256") != context.scenario_fingerprint
                or result.get("rules_sha256") != context.rules_fingerprint
                or result.get("evaluator") != EVALUATOR_VERSION):
            raise ValueError(f"Missing current, valid joint evaluation in {name}")
        if name not in diagnostics and result["allocated_mw"] < DESIRED_MW:
            raise ValueError(f"{layout} received {result['allocated_mw']:.6f} MW in {name}")
        raw = bid_path(output, layout, name).read_bytes()
        request_hashes.add(sha256(raw).hexdigest())
        request = raw
        award = result["our_sites"]
        if (not set(site["bus_id"] for site in award) <= expected_buses
                or abs(fsum(site["connection_capacity_mw"] for site in award) - result["allocated_mw"]) > 1e-5):
            raise ValueError(f"Site awards disagree with the case total in {name}")
    if request_hashes != {frozen["bid_sha256"]} or request is None:
        raise ValueError("Evaluation used candidate files that differ from the frozen CSV")
    bids = list(csv.DictReader(request.decode().splitlines()))
    if (len(bids) != 5 or len({row["site_id"] for row in bids}) != 5
            or {row["bus_id"] for row in bids} != expected_buses
            or any(float(row["connection_capacity_mw"]) != 300 for row in bids)
            or any(float(row[key]) != 0 for row in bids for key in
                   ("generator_capacity_mw", "storage_power_mw", "storage_energy_mwh"))):
        raise ValueError("The frozen bid is not five distinct grid-only 300 MW sites")
    path = output / f"verified_{layout}.csv"
    checker = Path(sys.executable).with_name("ercot-game-check-csv")
    with NamedTemporaryFile("wb", dir=output, suffix=".csv", delete=False) as stream:
        stream.write(request)
    temporary = Path(stream.name)
    try:
        result = subprocess.run([str(checker), "--file", str(temporary), "--artifact-dir", str(context.scenario_dir),
                                 "--horizon", str(context.horizon), "--json"],
                                check=True, capture_output=True, text=True)
        check = json.loads(result.stdout)
        if not check["valid"] or check["site_count"] != 5 or check["horizon"] != 120:
            raise ValueError(f"Course CSV checker rejected the frozen candidate: {check}")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    check["path"] = str(path)
    report = {"file": path.name, "sha256": request_hashes.pop(), "checker": check,
              "qualifying": metrics(records_for(cases, qualifying)),
              "holdout": metrics(records_for(cases, used_holdouts)),
              "diagnostics": metrics(records_for(cases, diagnostics))}
    (output / "verified_bid.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--verify-layout", help="Sorted candidate key from the matrix.")
    parser.add_argument("--freeze-layout", help="Record the candidate and scenario suite before holdout runs.")
    parser.add_argument("--holdouts", nargs="+", default=[])
    args = parser.parse_args()
    if args.freeze_layout:
        print(json.dumps(freeze_layout(args.output, args.freeze_layout), indent=2))
        return
    write_results(args.output)
    summary = summarize(args.output)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    if args.verify_layout:
        print(json.dumps(validate_bid(args.output, args.verify_layout, args.holdouts), indent=2))
    else:
        for name, categories in summary.items():
            result = categories["qualifying"]
            print(name, result.get("minimum_mw"), result.get("valid_cases"), result["fields_below_target"] if result["valid_cases"] else {})


if __name__ == "__main__":
    main()
