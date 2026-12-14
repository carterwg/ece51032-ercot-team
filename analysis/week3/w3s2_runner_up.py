"""Track the same rivals across 300, 300.84 and 301 MW at the five scenario 194 buses."""

from math import fsum
from statistics import fmean

from w3s2_compare_194_report import audit
from w3s2_ratio_194 import DEST, FS, OURS, get, layout, result
from w3s2_results import EPS, write_csv

OUT = DEST / "runner_up"


def name(j):
    return f"R{j}" if j else "Team 07"


def ranks(r, cumulative):
    scores = [
        s - (g if cumulative else 0)
        for s, g in zip(r["scores"], [0] + r["gaps"], strict=True)
    ]
    rank = [1 + sum(y > x + EPS for y in scores) for x in scores]
    assert rank.count(1) == rank.count(2) == 1
    if cumulative:
        assert rank[0] == r["rank"]
    return rank, scores


def runner(f, x, y, cumulative):
    a, v = ranks(x, cumulative)
    b, w = ranks(y, cumulative)
    j = b.index(2)
    h = a.index(1)
    assert sum(s[1] for s in y["team"]) == 1500
    u, z = x["awards"], y["awards"]
    return {
        "scenario": f["id"],
        "our_rank": b[0],
        "our_mw": z[0],
        "winner": name(b.index(1)),
        "second": name(j),
        "second_mw": z[j],
        "second_full": int(z[j] == 1500),
        "second_shortfall_mw": 1500 - z[j],
        "same_team_previous_mw": u[j],
        "same_team_change_mw": z[j] - u[j],
        "same_team_previous_rank": a[j],
        "our_previous_mw": u[0],
        "our_change_mw": z[0] - u[0],
        "our_previous_rank": a[0],
        "new_win": int(b[0] == 1 and a[0] != 1),
        "previous_winner": name(h),
        "previous_winner_then_mw": u[h],
        "previous_winner_now_mw": z[h],
        "previous_winner_change_mw": z[h] - u[h],
        "previous_winner_new_rank": b[h],
        "our_old_margin_m": (v[0] - max(v[1:])) / 1e6,
        "our_new_margin_m": (w[0] - max(w[1:])) / 1e6,
        "our_new_score_vs_old_leader_m": (w[0] - max(v[1:])) / 1e6,
        "rivals_combined_change_mw": fsum(z[1:]) - fsum(u[1:]),
        "rivals_losing_at_least_1_mw": sum(
            p - q >= 1 for p, q in zip(u[1:], z[1:], strict=True)
        ),
        "rivals_full_to_partial": sum(
            p == 1500 and q < 1500 for p, q in zip(u[1:], z[1:], strict=True)
        ),
        "rivals_full_before": sum(p == 1500 for p in u[1:]),
        "rivals_full_after": sum(q == 1500 for q in z[1:]),
    }


def summarize(rows, comparison, rank_type, group):
    return {
        "base": comparison,
        "ranks": rank_type,
        "group": group,
        "cases": len(rows),
        "full_second": sum(r["second_full"] for r in rows),
        "mean_second_mw": fmean(r["second_mw"] for r in rows),
        "second_was_us": sum(r["second"] == "Team 07" for r in rows),
        "second_already_partial": sum(
            not r["second_full"] and r["same_team_previous_mw"] < 1500 for r in rows
        ),
        "second_down_ge_1": sum(r["same_team_change_mw"] <= -1 for r in rows),
        "second_change_lt_1": sum(abs(r["same_team_change_mw"]) < 1 for r in rows),
        "second_up_ge_1": sum(r["same_team_change_mw"] >= 1 for r in rows),
        "mean_second_change_mw": fmean(r["same_team_change_mw"] for r in rows),
        "any_rival_down_ge_1": sum(r["rivals_losing_at_least_1_mw"] > 0 for r in rows),
        "all_rivals_net_down_ge_1": sum(
            r["rivals_combined_change_mw"] <= -1 for r in rows
        ),
        "mean_change_our_mw": fmean(r["our_change_mw"] for r in rows),
        "mean_rival_net_change_mw": fmean(r["rivals_combined_change_mw"] for r in rows),
        "previously_full_rivals": sum(r["rivals_full_before"] for r in rows),
        "now_full_rivals": sum(r["rivals_full_after"] for r in rows),
        "rival_full_to_partial": sum(r["rivals_full_to_partial"] for r in rows),
        "previous_first_down_ge_1": sum(
            r["previous_winner_change_mw"] <= -1 for r in rows
        ),
        "new_wins_over_old_scores": sum(
            r["new_win"] and r["our_new_score_vs_old_leader_m"] > EPS / 1e6
            for r in rows
        ),
    }


def run():
    OUT.mkdir(exist_ok=True, parents=True)
    summary = []
    class_records = []
    losses = []
    records = []
    for f in FS:
        nine = result("original", OURS, f)
        audit(nine, OURS, f)
        runs = {n: get("switch", n, f) for n in ("1500", "1504.20", "1505")}
        for n, r in runs.items():
            audit(r, layout(n), f)
        assert len({r["field_sha"] for r in [nine, *runs.values()]}) == 1
        x, y = runs["1500"], runs["1505"]
        assert x["options"] == y["options"] and x["margin_factor"] == y["margin_factor"]
        records.append((f, runs))
        for j, t in enumerate(f["teams"], 1):
            class_records.append(
                {
                    "scenario": f["id"],
                    "rival": name(j),
                    "mw_1500": x["awards"][j],
                    "mw_1505": y["awards"][j],
                    "delta_mw": y["awards"][j] - x["awards"][j],
                    "mw_1504p20_five": runs["1504.20"]["awards"][j],
                    "mw_1504p20_nine": nine["awards"][j],
                    "cumulative_rank_1500": ranks(x, True)[0][j],
                    "cumulative_rank_1505": ranks(y, True)[0][j],
                    "round_rank_1500": ranks(x, False)[0][j],
                    "round_rank_1505": ranks(y, False)[0][j],
                    "requested_mw": sum(s[1] for s in t),
                    "generation_mw": sum(s[2] for s in t),
                    "battery_mw": sum(s[3] for s in t),
                }
            )
        if nine["rank"] != 1:
            leader = ranks(nine, True)[0].index(1)
            losses.append(
                {
                    "scenario": f["id"],
                    "original_winner": name(leader),
                    "award_original_nine": nine["awards"][leader],
                    "award_1500_five": x["awards"][leader],
                    "award_1504p20_five": runs["1504.20"]["awards"][leader],
                    "award_1505_five": y["awards"][leader],
                    "extra_five_change_mw": y["awards"][leader] - x["awards"][leader],
                }
            )
    write_csv(OUT / "all_rivals.csv", class_records)
    write_csv(OUT / "four_previous_losses.csv", losses)
    for comparison in ("1500", "1504.20"):
        for view in ("cumulative", "round"):
            rows = [
                runner(f, a[comparison], a["1505"], view == "cumulative")
                for f, a in records
            ]
            tag = view if comparison == "1500" else view + "_from_1504p20"
            write_csv(OUT / (tag + ".csv"), rows)
            for group, subset in (
                ("all", rows),
                ("wins", [r for r in rows if r["our_rank"] == 1]),
                ("gained", [r for r in rows if r["new_win"]]),
            ):
                summary.append(summarize(subset, comparison, view, group))
                if group == "gained" and view == "cumulative" and comparison == "1500":
                    write_csv(OUT / "gained_wins.csv", subset)
    write_csv(OUT / "summary.csv", summary)
    print(
        "Checked",
        len(records) * 4,
        "bid-field results and",
        len(class_records),
        "rival appearances",
    )


if __name__ == "__main__":
    run()
