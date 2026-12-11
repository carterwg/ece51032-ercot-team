"""Promote diversified W3S1 candidates using the allocation proxy and exact replay."""

import argparse
from collections import defaultdict
import json
from statistics import mean

from w3s1_bus_screen import OUT, read_csv, write_csv
from w3s1_summarize import points


def rank_candidates(proxy, results, candidates):
    exact = defaultdict(dict)
    for row in results:
        if (row["level"] == "L0" and row["modifier"] == "E0" and "-gfull" not in row["field_id"]
                and int(row["seed"]) in (0, 200, 201, 202, 203)):
            if row["status"] == "ok":
                exact[row["candidate_id"]][row["field_id"]] = row
    records = defaultdict(lambda: defaultdict(dict))
    for row in proxy:
        field_results = records[row["candidate"]][row["level"]]
        seed = int(row["seed"])
        if seed not in field_results or field_results[seed]["status"] != "ok" or row["status"] == "ok":
            field_results[seed] = row
    summaries = []
    for name, family, layout in candidates:
        row = {"candidate": name, "family": family, "sites": len(layout),
               "buses": " ".join(bus for bus, _ in layout), "mw": " ".join(str(mw) for _, mw in layout)}
        base = list(exact[name].values())
        row["L0_n"] = len(base)
        row["L0_bill"] = mean(float(r["our_energy_cost"]) for r in base) if base else ""
        row["L0_points"] = mean(points(int(r["our_rank"])) for r in base) if base else ""
        for level in ("L1", "L2", "L3", "L4"):
            cases = list(records[name][level].values())
            valid = [case for case in cases if case["status"] == "ok"]
            full = [r for r in valid if float(r["award"]) >= 1499]
            row[f"{level}_n"] = len(cases)
            row[f"{level}_resolved"] = len(valid)
            row[f"{level}_full"] = len(full)
            row[f"{level}_worst_award"] = min(float(r["award"]) for r in valid) if valid else ""
            row[f"{level}_bill_full"] = mean(float(r["bill"]) for r in full) if full else ""
            row[f"{level}_points"] = mean(points(int(r["rank"])) for r in valid) if valid else ""
        row["proxy_gate"] = (row["L1_n"] > 0 and row["L1_full"]/row["L1_n"] >= .98
                             and row["L3_n"] > 0 and row["L3_full"]/row["L3_n"] >= .85)
        row["proxy_J"] = (.30*(row["L0_points"] or 5) + .40*(row["L1_points"] or 0)
                          + .20*(row["L2_points"] or 0) + .10*(row["L3_points"] or 0))
        summaries.append(row)
    def order(row):
        bill = row["L1_bill_full"] or float("inf")
        if row["proxy_gate"]:
            return (0, -row["proxy_J"], bill)
        return (1, -row["L1_full"] / max(row["L1_n"], 1),
                -row["L3_full"] / max(row["L3_n"], 1), -row["proxy_J"], bill)

    return sorted(summaries, key=order)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proxy", nargs="+", default=["proxy_round_a.csv"])
    parser.add_argument("--candidates", default="mutations.json")
    parser.add_argument("--count", type=int, default=8)
    parser.add_argument("--output", default="promoted")
    args = parser.parse_args()
    candidates = json.loads((OUT / args.candidates).read_text())
    rows = rank_candidates([row for path in args.proxy for row in read_csv(OUT / path)],
                           read_csv(OUT / "results.csv"), candidates)
    write_csv(OUT / f"{args.output}_summary.csv", rows)
    by_name = {candidate[0]: candidate for candidate in candidates}
    picked = []
    signatures = set()
    for row in rows:
        key = (row["family"], row["buses"])
        if key in signatures:
            continue
        signatures.add(key)
        picked.append(by_name[row["candidate"]])
        if len(picked) >= args.count:
            break
    (OUT / f"{args.output}.json").write_text(json.dumps(picked, indent=2))
    for row in rows[:18]:
        print(row["candidate"], row["buses"], row["proxy_gate"], round(row["proxy_J"], 3),
              " ".join(f"{level}:{row[f'{level}_full']}/{row[f'{level}_n']}" for level in ("L1", "L2", "L3")))


if __name__ == "__main__":
    main()
