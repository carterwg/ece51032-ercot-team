"""Check and summarize W3S2 comparisons of a single 1,501 MW battery and the eight-site bids."""

from statistics import fmean, median

from w3s2_battery_effect_report import H, checked, paid
from w3s2_compare_194_report import audit, outcome
from w3s2_grid import read
from w3s2_live_report import PACK, VALUE
from w3s2_results import EPS, write_csv
from w3s2_single_1501 import BUS, DEST, FS, PAIR, case, result
from w3s2_single_1501_move import move


def load_trial(mode, f):
    t, g, j = case(BUS, mode, f)
    r = result(BUS, mode, f)
    assert r["options"]["strict"] and r["hours"] == 120
    audit(r, t, g)
    assert r["first"] == outcome(r, 0)["cumulative_win"]
    return r, j


def decide(r, j):
    return {**outcome(r, j), "effective_price": paid(r, j)}


def match(mode, f):
    r, j = load_trial(mode, f)
    assert j > 0 and r["gaps"][j - 1] == 0
    one = decide(r, j)
    multi = decide(r, 0)
    single_p = 1500 if mode == "control" else 1501
    single_batt = one["mw"] * single_p / 1500
    delta = one["score_m"] - multi["score_m"]
    db = one["bill_m"] - multi["bill_m"]
    saving = (r["battery"] - single_batt) * PACK / 1e6
    assert abs((one["mw"] - multi["mw"]) * VALUE / 1e6 + saving - db - delta) < 1e-7
    out = {
        "scenario": f["id"],
        "family": f["family"],
        "slot": j,
        "eight_power": 1504.2 if mode == "1504.20" else 1505,
        "single_power": single_p,
        "single_beats_eight": int(delta > EPS / 1e6),
        "eight_beats_single": int(delta < -EPS / 1e6),
        "single_minus_eight_m": delta,
        "both_full": one["full"] * multi["full"],
        "bill_premium_m": db,
        "battery_saving_m": saving,
        "eight_cuts": " | ".join(
            f"{b} ({c - a:.2f})"
            for (b, c, g, p), a in zip(r["team"], r["site_awards"], strict=True)
            if c - a > 1e-6
        ),
    }
    for prefix, row in [("single", one), ("eight", multi)]:
        out.update({prefix + "_" + k: v for k, v in row.items()})
    return out


def direct_summary(rows, label):
    def total(k):
        return sum(r[k] for r in rows)

    def mean(k):
        return fmean(r[k] for r in rows)

    both = [r for r in rows if r["both_full"]]
    won = [r for r in rows if r["single_beats_eight"]]
    return {
        "group": label,
        "n": len(rows),
        "single_beats_eight": total("single_beats_eight"),
        "eight_beats_single": total("eight_beats_single"),
        "single_first": total("single_cumulative_win"),
        "eight_first": total("eight_cumulative_win"),
        "single_round_first": total("single_round_win"),
        "eight_round_first": total("eight_round_win"),
        "single_full": total("single_full"),
        "eight_full": total("eight_full"),
        "both_full": len(both),
        "single_won_both_full": sum(r["single_beats_eight"] for r in both),
        "single_won_more_mw": sum(r["single_mw"] > r["eight_mw"] + 1e-5 for r in won),
        "single_mean_mw": mean("single_mw"),
        "eight_mean_mw": mean("eight_mw"),
        "single_mean_score_m": mean("single_score_m"),
        "eight_mean_score_m": mean("eight_score_m"),
        "avg_delta_m": mean("single_minus_eight_m"),
        "median_delta_m": median(r["single_minus_eight_m"] for r in rows),
        "both_full_mean_bill_premium_m": fmean(r["bill_premium_m"] for r in both)
        if both
        else None,
        "both_full_mean_score_diff_m": fmean(r["single_minus_eight_m"] for r in both)
        if both
        else None,
        "both_full_mean_single_rate": fmean(r["single_effective_price"] for r in both)
        if both
        else None,
        "both_full_mean_eight_rate": fmean(r["eight_effective_price"] for r in both)
        if both
        else None,
    }


def separately(f):
    one, _ = load_trial("switch", f)
    rows = {
        "single": one,
        "eight": checked("eight", "1505", f),
        "lean": checked("eight", "1504.20", f),
    }
    out = {"scenario": f["id"], "family": f["family"]}
    for k, r in rows.items():
        out.update({k + "_" + key: v for key, v in decide(r, 0).items()})
    out["single_minus_eight_m"] = out["single_score_m"] - out["eight_score_m"]
    return out


def fixed_summary(rows, k):
    return dict(
        bid=k,
        n=len(rows),
        **{
            key: sum(r[k + "_" + key] for r in rows)
            for key in ["cumulative_win", "round_win", "severe", "full"]
        },
        **{
            "mean_" + key: fmean(r[k + "_" + key] for r in rows)
            for key in ["score_m", "mw", "bill_m"]
        },
        worst_mw=min(r[k + "_mw"] for r in rows),
        higher_score_than_eight=sum(
            r[k + "_score_m"] > r["eight_score_m"] + EPS / 1e6 for r in rows
        ),
        gains_vs_eight=sum(
            r[k + "_cumulative_win"] > r["eight_cumulative_win"] for r in rows
        ),
        losses_vs_eight=sum(
            r[k + "_cumulative_win"] < r["eight_cumulative_win"] for r in rows
        ),
    )


def compare():
    main = [match("1505", f) for f in FS]
    control = [match("control", f) for f in FS]
    lean = [match("1504.20", f) for f in FS]
    pair = [match(m, PAIR) for m in ("1505", "control", "1504.20")]
    tests = [separately(f) for f in FS]
    for a, b, c in zip(main, control, lean, strict=True):
        assert a["scenario"] == b["scenario"] == c["scenario"]
        a.update(
            control_single_mw=b["single_mw"],
            control_eight_mw=b["eight_mw"],
            control_single_beats_eight=b["single_beats_eight"],
            control_single_minus_eight_m=b["single_minus_eight_m"],
            extra_mw_changed_win=a["single_beats_eight"] - b["single_beats_eight"],
            single_beats_lean=c["single_beats_eight"],
        )
    summaries = [
        direct_summary(main, "All 47"),
        direct_summary(main[:42], "Earlier 42"),
        direct_summary(main[42:], "Custom 5"),
        direct_summary(main[:46], "46 excluding extra-battery stress"),
        direct_summary(control, "1500 control vs 1505"),
        direct_summary(lean, "1501 vs 1504.20"),
    ]
    fixed = [fixed_summary(tests, k) for k in ("single", "eight", "lean")]
    for path, rows in [
        ("direct", main),
        ("direct_summary", summaries),
        ("control", control),
        ("lean", lean),
        ("two_bids", pair),
        ("unchanged_rivals", tests),
        ("unchanged_summary", fixed),
    ]:
        write_csv(DEST / (path + ".csv"), rows)
    return main, control, lean, pair, summaries, fixed


def validate():
    import csv
    from decimal import Decimal
    from tempfile import TemporaryDirectory

    from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS
    from ercot_game.csv_validator import validate_csv_submission
    from w3s2_grid import NATIVE, ROOT
    from w3s2_single_1501 import bid, one

    prior = {
        x["site_id"] for x in read(ROOT / "submissions/week3/team07_week3_sub1.csv")
    }
    bids = {
        "single": one(BUS),
        "original": [[BUS, 1500, 0, 1500]],
        "eight": bid("eight", "1505"),
        "lean": bid("eight", "1504.20"),
        "eight_adjusted": move(FS[0])[1],
    }
    rows = []
    with TemporaryDirectory() as d:
        from pathlib import Path

        path = Path(d) / "team07_week3_sub2.csv"
        for key, t in bids.items():
            with path.open("w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(CANONICAL_CSV_COLUMNS)
                for i, (bus, c, g, p) in enumerate(t, 1):
                    site = f"w3-s2-{i:04}"
                    assert site not in prior
                    e = 4 * Decimal(str(p))
                    w.writerow(["team07", site, bus, c, g, p, e])
                    rows.append(
                        {
                            "bid": key,
                            "bus": bus,
                            "load_mw": c,
                            "generator_mw": g,
                            "storage_mw": p,
                            "storage_mwh": e,
                        }
                    )
            check = validate_csv_submission(
                path,
                artifact_dir=NATIVE,
                horizon=120,
                max_team_connection_capacity_mw=1500,
            )
            assert check.valid and check.site_count == len(t)
    write_csv(DEST / "layouts.csv", rows)


def short(s):
    return s.removeprefix("holdout_")


def move_report(main):
    direct = read(DEST / "move_01.csv")
    fixed = read(DEST / "move_01_fixed.csv")
    for r, d, f in zip(main, direct, fixed, strict=True):
        assert r["scenario"] == d["scenario"] == f["scenario"]
        assert (
            abs(float(d["before_single_minus_eight_m"]) - r["single_minus_eight_m"])
            < 1e-5
        )
        assert abs(float(d["after_single_minus_eight_m"])) > EPS / 1e6

    def wins(group, metric):
        return {row["scenario"] for row in group if int(row[metric])}

    ids = {row["scenario"] for row in main}

    def change(group, metric, inverse=False):
        a = wins(group, "before_" + metric)
        b = wins(group, "after_" + metric)
        if inverse:
            a, b = ids - a, ids - b
        return f"{len(a)} | {len(b)} | {len(b - a)} | {len(a - b)}"

    lines = [
        "## Moving 0.10 MW within the 1,505 MW bid",
        "",
        "The two flips above both involved a 10.59 MW cut at bus 2113. We moved 0.10 MW of four-hour storage from 1047 (200.40 to 200.30 MW) to 2113 (300.1325 to 300.2325 MW). At 2113 the battery-to-load ratio went from 100.0442% to 100.0775%, crossing 6161’s 100.0667%. The other seven sites stayed above that ratio. The allocation depends on all network constraints, so a higher ratio alone cannot guarantee service.",
        "",
        "| Eight-site outcome across 47 scenarios | Original | Adjusted | Gained | Lost |",
        "|---|---:|---:|---:|---:|",
        f"| Outscored 6161 in direct competition | {change(direct, 'single_beats_eight', True)} |",
        f"| First overall in direct competition | {change(direct, 'eight_first')} |",
        f"| First overall against original rivals | {change(fixed, 'cumulative_win')} |",
        f"| Round win against original rivals | {change(fixed, 'round_win')} |",
        f"| Full 1,500 MW against original rivals | {change(fixed, 'full')} |",
        "",
        "The table below includes every direct comparison where the winner changed. Positive margins favor the eight sites.",
        "",
        "| Scenario | Eight-site lead before ($M) | Eight-site lead after ($M) | Eight MW after | 6161 MW after |",
        "|---|---:|---:|---:|---:|",
    ]
    for d in direct:
        if d["before_single_beats_eight"] != d["after_single_beats_eight"]:
            lines.append(
                f"| {short(d['scenario'])} | {-float(d['before_single_minus_eight_m']):+,.2f} | {-float(d['after_single_minus_eight_m']):+,.2f} | {float(d['after_eight_mw']):,.2f} | {float(d['after_single_mw']):,.2f} |"
            )
    delta = [float(f["after_score_m"]) - float(f["before_score_m"]) for f in fixed]
    lines += [
        "",
        f"Against the original rivals, the mean score change was ${fmean(delta):+,.3f}M, ranging from ${min(delta):+,.3f}M to ${max(delta):+,.3f}M. We chose this change after seeing the two losses, so the 47 replays are an in-sample comparison.",
        "",
        "[Adjusted direct results](move_01.csv) · [Adjusted results against original rivals](move_01_fixed.csv)",
    ]
    return lines


def report():
    validate()
    main, _control, _lean, pair, sums, fixed = compare()
    x, _, _custom, _, old, _new = sums
    a, _b, _c = fixed
    assert x["n"] == 47 and x["single_beats_eight"] + x["eight_beats_single"] == 47
    gains = [r for r in main if r["extra_mw_changed_win"] == 1]
    losses = [r for r in main if r["extra_mw_changed_win"] == -1]
    assert x["single_beats_eight"] - old["single_beats_eight"] == len(gains) - len(
        losses
    )
    slot_checks = read(DEST / "slot_checks.csv")
    others = read(DEST / "other_sites.csv")
    assert len(slot_checks) == 45 and len(others) == 10
    worst = min(
        read(DEST / "unchanged_rivals.csv"), key=lambda v: float(v["single_mw"])
    )
    named = [short(r["scenario"]) for r in main if r["single_beats_eight"]]
    slot_wins = sum(int(r["single_beats_eight"]) for r in slot_checks)
    lines = [
        "# W3S2 • One 1,501 MW battery at bus 6161 vs eight sites",
        "",
        f"**The eight-site bid won the direct comparison {x['eight_beats_single']}–{x['single_beats_eight']}.** In {x['single_won_more_mw']} of its {x['single_beats_eight']} wins, 6161 served more load. It won {x['single_won_both_full']} of the {x['both_full']} matchups where both bids got all 1,500 MW.",
        "",
        "We used [our archived Week 2 bid](../../../submission_archive/week_2_submission_2/team07_week2_sub2.csv) at 6161 with storage increased from 1,500 MW / 6,000 MWh to 1,501 MW / 6,004 MWh. Both W3S2 alternatives request 1,500 MW of new load with no generation. The 1,505 MW eight-site plan uses 76 MW at 1041. Its 1,504.20 MW variant uses 75.2 MW there. [All site settings](layouts.csv)",
        "",
        "## Direct competition",
        "",
        "The single site replaces the nearest modeled rival and starts level with our eight sites. Eight other rival bids remain in the market. The comparison shows who outscored the other in that same market. Overall first places also account for the remaining eight competitors and their modeled prior gaps.",
        "",
        "| Bids and lineups | Single beats eight | Eight beats single | Single first overall | Eight first overall | Single full | Eight full |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in sums:
        lines.append(
            f"| {r['group']} | {r['single_beats_eight']} | {r['eight_beats_single']} | {r['single_first']} | {r['eight_first']} | {r['single_full']} | {r['eight_full']} |"
        )
    lines += [
        "",
        f"With only these two new bids and the W3S1 carryover, both got full awards. The single site paid ${pair[0]['bill_premium_m']:.2f}M more for electricity and saved ${pair[0]['battery_saving_m']:.2f}M on storage. The eight-site bid led by ${-pair[0]['single_minus_eight_m']:.2f}M.",
        "",
        f"When both were fully served in the ten-team markets, the average effective price was ${x['both_full_mean_single_rate']:.3f}/MWh at 6161 and ${x['both_full_mean_eight_rate']:.3f}/MWh across the eight sites. At full service, 4 MW less storage saves ${4 * PACK / 1e6:.2f}M, offsetting a price disadvantage of only ${4 * PACK / (H * 1500):.4f}/MWh. The average single-site electricity premium was ${x['both_full_mean_bill_premium_m']:.2f}M. Prices are discounted bills per discounted MWh purchased.",
        "",
        "The single site beat the eight sites in " + ", ".join(named) + ".",
        "",
        "## What adding the extra 1 MW changed",
        "",
        f"With the eight-site plan unchanged at 1,505 MW, increasing the battery at 6161 from 1,500 to 1,501 MW moved its direct wins from {old['single_beats_eight']} to {x['single_beats_eight']}. It gained {len(gains)} and gave up {len(losses)}. The market reallocated every bid and recalculated electricity prices for each change.",
        "",
        "| Scenario that flipped | 6161 award with 1,500 | 6161 award with 1,501 | Eight-site award after change | Single-site lead after change ($M) |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in gains + losses:
        lines.append(
            f"| {short(r['scenario'])} | {r['control_single_mw']:,.2f} | {r['single_mw']:,.2f} | {r['eight_mw']:,.2f} | {r['single_minus_eight_m']:+,.2f} |"
        )
    lines += [
        "",
        "## Five custom lineups",
        "",
        f"The main test placed 6161 in the same slot, R4, in all five custom lineups. We also let it replace each of the other eight bids, one at a time, swapping starting gaps so the new rival always starts level with us. It beat us in {slot_wins} of the 45 placements, including the original five. These placements are related sensitivity checks and are excluded from the main 47 counts.",
        "",
        "| Lineup | Single MW | Eight MW | Single lead ($M) | Single wins across 9 possible placements |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in main[42:]:
        group = [v for v in slot_checks if v["scenario"] == r["scenario"]]
        assert len(group) == 9
        first = next(v for v in group if v["original_test"] == "1")
        assert (
            abs(float(first["single_minus_eight_m"]) - r["single_minus_eight_m"]) < 1e-5
        )
        lines.append(
            f"| {r['family']} | {r['single_mw']:,.2f} | {r['eight_mw']:,.2f} | {r['single_minus_eight_m']:+,.2f} | {sum(int(v['single_beats_eight']) for v in group)}/9 |"
        )
    lines += [
        "",
        "## If we switch our own bid",
        "",
        "Here we submitted each strategy to the simulation separately against the same nine rival bids. The rivals and their starting gaps are fixed. Their awards and prices can change. Week 3 charges for grid purchases, which were free in Week 2.",
        "",
        "| Strategy | Cumulative wins | Round wins | Full awards | Fourth or worse | Mean award (MW) | Lowest award (MW) | Mean score ($B) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for title, r in zip(
        ["6161 with 1,501 MW", "Eight with 1,505 MW", "Eight with 1,504.20 MW"],
        fixed,
        strict=True,
    ):
        lines.append(
            f"| {title} | {r['cumulative_win']} | {r['round_win']} | {r['full']} | {r['severe']} | {r['mean_mw']:,.2f} | {r['worst_mw']:,.2f} | {r['mean_score_m'] / 1000:,.3f} |"
        )
    lines += [
        "",
        f"Switching from eight sites at 1,505 MW to 6161 gained {a['gains_vs_eight']} first places and gave up {a['losses_vs_eight']}. Our own score increased in {a['higher_score_than_eight']} of 47 comparisons. The biggest cut at 6161 was in scenario {short(worst['scenario'])}, with {float(worst['single_mw']):,.2f} MW awarded versus {float(worst['eight_mw']):,.2f} MW for the eight sites.",
        "",
        f"A separate check on the {len(others)} original lineups with an existing 1,500 MW single-site rival at 1:1 raised that rival's battery by 1 MW at its own bus. The rival outscored our 1,505 MW plan in {sum(float(r['new_rival_minus_eight_m']) > 0 for r in others)} of these cases. The tested buses were {', '.join(sorted({v['bus'] for v in others}))}.",
        "",
        *move_report(main),
        "",
        "## Evidence",
        "",
        "All simulations retain the W3S1 assets and cover 120 representative hours. Results depend on the hypothetical bids in the [original 47 lineups](../live/all_fields.json). They give no guarantee of the actual result. All five layouts in layouts.csv passed the course input checker. The audit checks awards, hourly storage balance and the bill for the focal bid, and reconciles all team scores. No official submission was changed.",
        "",
        "[Head-to-head](direct.csv) · [Original 1:1 control](control.csv) · [1,504.20 MW comparison](lean.csv) · [Two new bids only](two_bids.csv) · [Slot changes](slot_checks.csv) · [Unchanged rivals](unchanged_rivals.csv) · [Other single sites](other_sites.csv)",
        "",
        "Run from the team repository with the existing W3S2 inputs, eight-site results and solver environment.",
        "",
        "```sh",
        "export PYTHONPATH=analysis/week3:ercot-connection-game/src",
        ".venv/bin/python analysis/week3/w3s2_single_1501.py",
        ".venv/bin/python analysis/week3/w3s2_single_1501_slots.py",
        ".venv/bin/python analysis/week3/w3s2_single_1501_others.py",
        ".venv/bin/python analysis/week3/w3s2_single_1501_move.py",
        ".venv/bin/python analysis/week3/w3s2_single_1501_report.py",
        "```",
        "",
    ]
    (DEST / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    report()
