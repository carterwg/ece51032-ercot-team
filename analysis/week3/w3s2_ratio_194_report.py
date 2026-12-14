"""Audit each outcome and summarize the W3S2 five-site storage ratio trials."""

import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path
from statistics import fmean, median
from tempfile import TemporaryDirectory

from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS
from ercot_game.csv_validator import validate_csv_submission
from w3s2_compare_194_report import audit, match, stats
from w3s2_grid import NATIVE, S1, read
from w3s2_ratio_194 import BUSES, DEST, FS, OURS, TOTALS, get, layout, result, trial
from w3s2_results import write_csv

MODES = ("switch", "together")


def verify_inputs():
    prior = {r["site_id"] for r in read(S1 / "inputs" / "team-000.csv")}
    checks = []
    with TemporaryDirectory() as folder:
        path = Path(folder) / "team07_week3_sub2.csv"
        for total in TOTALS:
            with path.open("w", newline="") as out:
                w = csv.writer(out)
                w.writerow(CANONICAL_CSV_COLUMNS)
                for i, (b, c, g, p) in enumerate(layout(total), 1):
                    site = f"w3-s2-{i:04}"
                    assert site not in prior
                    w.writerow(["team07", site, b, c, g, p, Decimal(str(p)) * 4])
            check = validate_csv_submission(
                path,
                artifact_dir=NATIVE,
                horizon=120,
                max_team_connection_capacity_mw=1500,
            )
            assert check.valid and check.site_count == 5
            assert sum(Decimal(x["storage_power_mw"]) for x in read(path)) == Decimal(
                total
            )
            checks.append(
                {"battery_mw": total, "valid": check.valid, "sites": check.site_count}
            )
    write_csv(DEST / "input_checks.csv", checks)


def compare(mode, total, baselines):
    rows = []
    errors = []
    for f in FS:
        team, g, j = trial(mode, total, f)
        solved = get(mode, total, f)
        errors.append(audit(solved, team, g))
        base = baselines[f["id"]] if mode == "switch" else solved
        x = match(g, j, solved, base)
        assert ([team] + g["teams"])[j] == layout(total)
        assert len(layout(total)) == 5 and all(c == 300 for _, c, _, _ in layout(total))
        assert abs(x["five_mw"] - sum(x["five_mw_at_" + b] for b in BUSES)) < 1e-5
        assert (
            abs(x["five_score_m"] - x["nine_score_m"] + x["nine_minus_five_m"]) < 1e-6
        )
        equal = int(x["nine_full"] and x["five_full"])
        cost = (1504.2 - float(total)) * 1.4
        extra = x["five_bill_m"] - x["nine_bill_m"]
        if equal:
            assert abs(cost - extra + x["nine_minus_five_m"]) < 1e-6
        rows.append(
            dict(
                mode=mode,
                battery_mw=total,
                ratio_percent=float(total) / 15,
                per_bus_mw=float(total) / 5,
                **x,
                both_full=equal,
                battery_saving_if_full_m=cost,
                five_extra_bill_if_both_full_m=extra if equal else None,
                five_cumulative_rank_change=x["five_cumulative_rank"]
                - x["nine_cumulative_rank"],
                five_score_change_m=-x["nine_minus_five_m"],
            )
        )
    return rows, errors


def summarize(mode, total, rows, subset):
    nine, five = stats(mode, subset, rows)
    both = [x for x in rows if x["both_full"]]

    def changes(direction, metric):
        return [
            x["scenario"]
            for x in rows
            if (x["five_" + metric] - x["nine_" + metric]) * direction > 0
        ]

    lost = changes(-1, "cumulative_win")
    gained = changes(1, "cumulative_win")
    assert len(gained) - len(lost) == five["cumulative_wins"] - nine["cumulative_wins"]
    meanextra = (
        fmean(x["five_extra_bill_if_both_full_m"] for x in both) if both else None
    )
    return {
        "mode": mode,
        "subset": subset,
        "battery_mw": total,
        "ratio_percent": rows[0]["ratio_percent"],
        "per_bus_mw": rows[0]["per_bus_mw"],
        "scenarios": len(rows),
        "five_cumulative_wins": five["cumulative_wins"],
        "nine_cumulative_wins": nine["cumulative_wins"],
        "five_round_wins": five["round_wins"],
        "nine_round_wins": nine["round_wins"],
        "five_beat_nine": five["beat_other"],
        "nine_beat_five": nine["beat_other"],
        "five_fourth_or_worse": five["fourth_or_worse"],
        "nine_fourth_or_worse": nine["fourth_or_worse"],
        "five_wins_minus_twice_severe": five["cumulative_wins_less_two_severe"],
        "nine_wins_minus_twice_severe": nine["cumulative_wins_less_two_severe"],
        "five_full": five["full"],
        "nine_full": nine["full"],
        "five_zero": five["zero"],
        "nine_zero": nine["zero"],
        "five_mean_mw": five["mean_mw"],
        "nine_mean_mw": nine["mean_mw"],
        "five_min_mw": five["min_mw"],
        "nine_min_mw": nine["min_mw"],
        "five_mean_score_m": five["mean_score_m"],
        "nine_mean_score_m": nine["mean_score_m"],
        "five_mean_delta_m": fmean(x["five_score_change_m"] for x in rows),
        "five_median_delta_m": median(x["five_score_change_m"] for x in rows),
        "both_full": len(both),
        "five_cheaper_bill_if_both_full": sum(
            x["five_bill_m"] < x["nine_bill_m"] for x in both
        ),
        "five_better_score_if_both_full": sum(x["winner"] == "five" for x in both),
        "battery_saving_if_full_m": rows[0]["battery_saving_if_full_m"],
        "five_mean_extra_bill_if_both_full_m": meanextra,
        "five_mean_score_change_if_both_full_m": fmean(
            x["five_score_change_m"] for x in both
        )
        if both
        else None,
        "gained_count": len(gained),
        "lost_count": len(lost),
        "gained": " ".join(gained),
        "lost": " ".join(lost),
        "five_higher_score_in": " ".join(
            x["scenario"] for x in rows if x["winner"] == "five"
        ),
    }


def report(modes, totals):
    assert json.loads((DEST / "layouts.json").read_text()) == {
        t: layout(t) for t in TOTALS
    }
    base = {f["id"]: result("original", OURS, f) for f in FS}
    errors = [audit(base[f["id"]], OURS, f) for f in FS]
    complete = []
    rows = []
    other = []
    for mode in modes:
        for total in totals:
            block, err = compare(mode, total, base)
            errors.extend(err)
            rows.extend(block)
            summary = summarize(mode, total, block, "all")
            complete.append(summary)
            for subset, cases in (
                ("without_194", [x for x in block if x["scenario"] != "holdout_194"]),
                ("capped", block[:46]),
                ("new_five", block[42:]),
                ("shared", [x for x in block if x["others_on_five_mw"] > 0]),
                ("unshared", [x for x in block if x["others_on_five_mw"] == 0]),
            ):
                other.append(summarize(mode, total, cases, subset))
            print(
                mode,
                total,
                *[
                    summary[k]
                    for k in (
                        "five_cumulative_wins",
                        "nine_cumulative_wins",
                        "five_round_wins",
                        "nine_round_wins",
                        "five_beat_nine",
                        "five_full",
                        "five_fourth_or_worse",
                        "gained_count",
                        "lost_count",
                    )
                ],
                round(summary["five_mean_mw"], 2),
                round(summary["five_mean_score_m"], 1),
                flush=True,
            )
    print(
        "verified", len(errors), "records, maximum bill error in dollars", max(errors)
    )
    if tuple(modes) == MODES and tuple(totals) == TOTALS:
        assert len(rows) == 846 and len(complete) == 18
        verify_inputs()
        write_csv(DEST / "summary.csv", complete)
        write_csv(DEST / "subsets.csv", other)
        write_csv(DEST / "cases.csv", rows)
        site_summary = []
        for mode in modes:
            for total in totals:
                applied = [
                    x for x in rows if x["mode"] == mode and x["battery_mw"] == total
                ]
                for b in BUSES:
                    awards = [x["five_mw_at_" + b] for x in applied]
                    site_summary.append(
                        {
                            "mode": mode,
                            "battery_mw": total,
                            "bus": b,
                            "request_mw": 300,
                            "full": sum(v == 300 for v in awards),
                            "zero": sum(v == 0 for v in awards),
                            "mean_mw": fmean(awards),
                            "mean_cut_mw": 300 - fmean(awards),
                            "min_mw": min(awards),
                        }
                    )
        write_csv(DEST / "site_summary.csv", site_summary)
        write_csv(
            DEST / "changed_wins.csv",
            [
                x
                for x in rows
                if x["mode"] == "switch"
                and x["five_cumulative_win"] != x["nine_cumulative_win"]
            ],
        )
        write_csv(
            DEST / "previous_losses.csv",
            [x for x in rows if x["mode"] == "switch" and not x["nine_cumulative_win"]],
        )
        write_csv(
            DEST / "layouts.csv",
            [
                {
                    "ratio_percent": float(t) / 15,
                    "battery_mw": t,
                    "bus": b,
                    "load_mw": c,
                    "gen_mw": g,
                    "battery_power_mw": p,
                    "energy_mwh": 4 * Decimal(str(p)),
                }
                for t in TOTALS
                for b, c, g, p in layout(t)
            ],
        )
    return complete, rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--modes", nargs="+", choices=MODES, default=MODES)
    cli.add_argument("--totals", nargs="+", choices=TOTALS, default=TOTALS)
    args = cli.parse_args()
    report(args.modes, args.totals)
