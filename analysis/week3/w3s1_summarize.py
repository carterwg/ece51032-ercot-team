"""Summarize comparable W3S1 scenarios and the allocation gates."""

import argparse
from collections import defaultdict
from math import ceil
from statistics import mean, stdev

from w3s1_bus_screen import OUT, read_csv, write_csv

WEIGHTS = {"L0": .30, "L1": .40, "L2": .20, "L3": .10}


def points(rank):
    """Single-round proxy for the instructor's final cumulative rank points."""
    return 6 - ceil(rank / 2) + max(0, 4-rank)


def summarize(rows):
    latest = {}
    for row in rows:
        key = (row["candidate_id"], row["modifier"], row["level"], row["seed"])
        if key not in latest or latest[key]["status"] != "ok" or row["status"] == "ok":
            latest[key] = row
    cases = defaultdict(lambda: defaultdict(list))
    for (candidate, mod, level, _), result in latest.items():
        cases[candidate, mod][level].append(result)
    summaries = []
    for (candidate, mod), levels in cases.items():
        first = next(iter(levels.values()))[0]
        summary = {"candidate": candidate, "modifier": mod, "family": first["family"],
                   "buses": first["buses"], "mw_split": first["mw_split"]}
        weighted, variance = 0, 0
        for level in (*WEIGHTS, "L4"):
            results = levels[level]
            completed = [r for r in results if r["status"] == "ok"]
            full = [r for r in completed if float(r["our_award_mw"]) >= 1499-1e-6]
            ranks = [int(r["our_rank"]) for r in completed]
            pts = [points(rank) for rank in ranks]
            n = len(results)
            metrics = {
                "n": n, "resolved": len(completed), "full": len(full),
                "p_full": len(full)/len(completed) if completed else "",
                "p_full_lower": len(full)/n if n else "",
                "p_full_upper": (len(full)+n-len(completed))/n if n else "",
                "mean_bill": mean(float(r["our_energy_cost"]) for r in completed) if completed else "",
                "mean_full_bill": mean(float(r["our_energy_cost"]) for r in full) if full else "",
                "mean_score": mean(float(r["our_score"]) for r in completed) if completed else "",
                "min_award": min(float(r["our_award_mw"]) for r in completed) if completed else "",
                "p_first": ranks.count(1)/len(ranks) if ranks else "",
                "p_top2": sum(rank <= 2 for rank in ranks)/len(ranks) if ranks else "",
                "points": mean(pts) if pts else "",
            }
            summary.update({f"{level}_{key}": value for key, value in metrics.items()})
            if pts and level in WEIGHTS:
                weighted += WEIGHTS[level]*mean(pts)
                if len(pts) > 1:
                    variance += (WEIGHTS[level]*stdev(pts))**2/len(pts)
        summary["J"] = weighted if all(summary[f"{l}_resolved"] for l in WEIGHTS) else ""
        summary["J_se"] = variance**.5 if summary["J"] != "" else ""
        gate_pass = (summary["L1_p_full_lower"] != "" and summary["L1_p_full_lower"] >= .98 and
                     summary["L3_p_full_lower"] != "" and summary["L3_p_full_lower"] >= .85)
        gate_fail = any(summary[f"{l}_p_full_upper"] != "" and summary[f"{l}_p_full_upper"] < threshold
                        for l, threshold in (("L1", .98), ("L3", .85)))
        summary["award_gate"] = "failed" if gate_fail else "sampled pass" if gate_pass else "unresolved"
        summaries.append(summary)
    return sorted(summaries, key=lambda r: ({"sampled pass": 0, "unresolved": 1, "failed": 2}[r["award_gate"]],
                                             -(r["J"] if r["J"] != "" else -1),
                                             r["L1_mean_bill"] or float("inf")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exclude", nargs="*", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--min-seed", type=int, default=0)
    parser.add_argument("--exclude-status", nargs="*", default=["deferred"])
    args = parser.parse_args()
    rows = [r for r in read_csv(OUT / "results.csv") if int(r["seed"]) >= args.min_seed and
            int(r["seed"]) not in args.exclude and not 100 <= int(r["seed"]) < 200 and
            "-gfull" not in r["field_id"] and r["status"] not in args.exclude_status]
    summaries = summarize(rows)
    write_csv(OUT / "summary.csv", summaries)
    for row in summaries:
        print(row["candidate"], row["modifier"], row["award_gate"], row["J"],
              " ".join(f"{level}={row[f'{level}_full']}/{row[f'{level}_resolved']}/{row[f'{level}_n']}"
                       for level in WEIGHTS))


if __name__ == "__main__":
    main()
