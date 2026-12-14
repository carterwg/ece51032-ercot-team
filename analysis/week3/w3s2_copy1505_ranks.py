"""Audit W3S2 scores and ranks after matching exactly copied bids."""

import csv
import json
from collections import Counter
from math import fsum
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS
from ercot_game.csv_validator import validate_csv_submission
from w3s2_copy1505 import DEST, OURS, cases
from w3s2_copy1505_rank_tests import stresses
from w3s2_copy1505_report import get, other
from w3s2_live_report import FUEL, NATIVE, PACK, RULE, VALUE
from w3s2_results import EPS, write_csv

OUT = DEST / "ranks"
G_COST = RULE.generator_capital_cost_per_mw + FUEL


def totals(r, t, i):
    a = r["alphas"][i]
    return [fsum(site[k] * v for site, v in zip(t, a, strict=True)) for k in (1, 2, 3)]


def places(s):
    return (1 + sum(x > s[0] + EPS for x in s), sum(x >= s[0] - EPS for x in s))


def line(test, j, roster):
    name, _, f, *_ = j
    r, group = get(j, True)
    teams = [OURS] + f["teams"]
    copies = [i for i, t in enumerate(teams) if t == OURS]
    assert r["hours"] == 120 and r["options"]["strict"] and len(copies) > 1
    awarded = [totals(r, t, i) for i, t in enumerate(teams)]
    bills = r["bills"]
    score = [
        v * VALUE - g * G_COST - p * PACK - b
        for (v, g, p), b in zip(awarded, bills, strict=True)
    ]
    assert max(abs(x - y) for x, y in zip(score, r["scores"], strict=True)) < 0.01
    diff = max(score[i] for i in copies) - min(score[i] for i in copies)
    span = max(awarded[i][0] for i in copies) - min(awarded[i][0] for i in copies)
    assert span < 0.1 and diff < 2e6
    mean_score = fmean(score[i] for i in copies)
    mean_bill = fmean(bills[i] for i in copies)
    award = [fmean(awarded[i][k] for i in copies) for k in range(3)]
    raw = score.copy()
    for i in copies:
        score[i] = mean_score
    gaps = [0] + r["gaps"]
    adjusted = [a - h for a, h in zip(score, gaps, strict=True)]
    cum, last = places(adjusted)
    rank, tail = places(score)
    others = [i for i in range(1, 10) if i not in copies]
    if others:
        assert all(abs(score[i] - mean_score) > diff + 0.01 for i in others)
        assert all(abs(adjusted[i] - mean_score) > diff + 0.01 for i in others)
    who = max(range(10), key=lambda i: adjusted[i])
    rows = []
    for i, t in enumerate(teams):
        is_copy = i in copies
        mw, g, p = award if is_copy else awarded[i]
        bill = mean_bill if is_copy else bills[i]
        label = "us" if i == 0 else f"R{i}"
        other_team = {
            "test": test,
            "trial": name,
            "scenario": f["id"],
            "team": label,
            "copy": int(is_copy and i != 0),
            "sites": len(t),
            "buses": " ".join(str(b) for b, *_ in t),
            "requested_battery": sum(s[3] for s in t),
            "requested_generation": sum(s[2] for s in t),
            "awarded_mw": mw,
            "awarded_battery": p,
            "awarded_generation": g,
            "bill_m": bill / 1e6,
            "round_score_m": score[i] / 1e6,
            "previous_deficit_m": gaps[i] / 1e6,
            "round_gap_to_us_m": (score[i] - mean_score) / 1e6,
            "overall_gap_to_us_m": (adjusted[i] - mean_score) / 1e6,
            "round_rank": 1 + sum(z > score[i] + EPS for z in score),
            "overall_rank": 1 + sum(z > adjusted[i] + EPS for z in adjusted),
            "raw_score_m": raw[i] / 1e6,
            "raw_award": r["awards"][i],
            "bid": json.dumps(t),
        }
        rows.append(other_team)
    roster.extend(rows)
    return {
        "test": test,
        "trial": name,
        "scenario": f["id"],
        "family": f["family"],
        "copies": len(copies) - 1,
        "clone_slots": " ".join(f"R{i}" for i in copies[1:]),
        "us_and_each_copy_mw": award[0],
        "each_cut_mw": 1500 - award[0],
        "our_score_b": mean_score / 1e9,
        "our_bill_m": mean_bill / 1e6,
        "round_rank": rank,
        "round_last_tied": tail,
        "overall_rank": cum,
        "overall_last_tied": last,
        "outright_first": int(cum == last == 1),
        "shared_first": int(cum == 1 and last > 1),
        "ahead_overall": " ".join(
            x["team"] for x in rows if x["overall_gap_to_us_m"] > EPS / 1e6
        ),
        "leader_if_behind": rows[who]["team"] if cum > 1 else "",
        "overall_loss_m": (adjusted[who] - mean_score) / 1e6,
        "winning_mw": rows[who]["awarded_mw"],
        "winning_gen": rows[who]["requested_generation"],
        "winning_battery": rows[who]["requested_battery"],
        "winner_sites": rows[who]["sites"],
        "winner_buses": rows[who]["buses"],
        "symmetry_enforced": int(group),
        "max_mw_spread": span,
        "max_score_spread_m": diff / 1e6,
        "other_round_clearance_m": min(
            [abs(score[i] - mean_score) / 1e6 for i in others], default=None
        ),
    }


def summarize(name, ar):
    out = {
        "test": name,
        "n": len(ar),
        "sole_first": sum(r["outright_first"] for r in ar),
        "shared_first": sum(r["shared_first"] for r in ar),
        "all_cut": sum(r["each_cut_mw"] > 1e-5 for r in ar),
        "min_mw": min(r["us_and_each_copy_mw"] for r in ar),
    }
    for mode in ("round", "overall"):
        ranks = Counter(r[mode + "_rank"] for r in ar)
        out.update({mode + "_" + str(k): ranks[k] for k in range(1, 11)})
        out[mode + "_worst"] = max(ranks)
        out[mode + "_worst_slot"] = max(r[mode + "_last_tied"] for r in ar)
    return out


def validate(tests):
    seen = set()
    with TemporaryDirectory() as directory:
        p = Path(directory) / "check.csv"
        for j in tests:
            for t in [OURS] + j["field"]["teams"]:
                key = json.dumps(t)
                if key in seen:
                    continue
                with p.open("w", newline="") as fp:
                    w = csv.writer(fp)
                    w.writerow(CANONICAL_CSV_COLUMNS)
                    for i, (b, c, g, z) in enumerate(t, 1):
                        w.writerow(["team07", f"model-{i}", b, c, g, z, 4 * z])
                report = validate_csv_submission(
                    p,
                    artifact_dir=NATIVE,
                    horizon=120,
                    max_team_connection_capacity_mw=1500,
                )
                assert report.valid and report.site_count == len(t), (j["name"], report)
                seen.add(key)
    return len(seen)


def gather():
    OUT.mkdir(exist_ok=True, parents=True)
    roster = []
    sets = {}

    def group(k, js):
        sets[k] = [line(k, j, roster) for j in js]

    group("one", cases("copy1"))
    group("two", cases("copy2"))
    group("diversified", other("spread1"))
    group("rotated", cases("positions"))
    group("three_to_nine", [j for j in cases("mirror") if int(j[0][-1]) >= 3])
    group("self_powered_rest", cases("alone"))
    group("constructed", stresses())
    rows = [r for vs in sets.values() for r in vs]
    summary = [summarize(name, vs) for name, vs in sets.items()]
    write_csv(OUT / "rank_summary.csv", summary)
    write_csv(OUT / "ranks.csv", rows)
    write_csv(OUT / "teams.csv", roster)
    write_csv(
        OUT / "one_copy_losses.csv", [r for r in sets["one"] if r["overall_rank"] > 1]
    )
    tests = [{"name": j[0], "field": j[2]} for j in stresses()]
    print("Validated distinct test bids", validate(tests))
    (OUT / "constructed_bids.json").write_text(json.dumps(tests, indent=1))
    return sets, roster, summary


def report():
    sets, roster, summary = gather()
    one = sets["one"]
    losses = [x for x in one if x["overall_rank"] > 1]
    assert all(
        x["symmetry_enforced"]
        and x["each_cut_mw"] > 0
        and x["overall_last_tied"] == x["overall_rank"] + 1
        for x in one
    )
    assert all(x["winning_mw"] > x["us_and_each_copy_mw"] for x in losses)
    assert all(
        x["previous_deficit_m"] == 0 for x in roster if x["copy"] and x["test"] == "one"
    )
    full = sum(x["winning_mw"] > 1499.99999 for x in losses)
    pack = sum(x["winning_battery"] == 1500 for x in losses)
    doc = [
        """# W3S2 results when a rival copies our eight sites

We kept the [1,500 MW load and 1,505 MW battery bid](../fixed_layout.csv) fixed. In each of the 46 original lineups the closest rival copied the bid exactly and began level with us. Both teams were cut in all 46 cases. We shared first overall in 28, with no outright wins.

The W3S2 column counts only this round's score. Overall ranks include assumed prior deficits for the other rivals. Those standings are hypothetical. Each rank counts the teams strictly ahead plus one. The bundled leaderboard sorts exact ties by team ID and assigns sequential positions. A smaller numerical difference in the solver can also split an economic tie. Any real starting advantage over a copier carries through if both earn precisely the same score.

| Rivals | Trials | W3S2 ranks 1 / 2 / 3 | Overall ranks 1 / 2 / 3 | Worst overall position if ties split | Lowest MW each |
|---|---:|---:|---:|---:|---:|"""
    ]
    for s, label in zip(
        summary[:3],
        [
            "One exact copy",
            "Two exact copies",
            "One exact copy with eight diversified rivals, level starts",
        ],
    ):

        def ranks(mode, s=s):
            return " / ".join(str(s[mode + "_" + str(i)]) for i in (1, 2, 3))

        doc.append(
            f"| {label} | {s['n']} | {ranks('round')} | {ranks('overall')} | {s['overall_worst_slot']} | {s['min_mw']:,.2f} |"
        )
    doc.append(f"""
## What let other teams win

All {len(losses)} overall winners who beat our pair received more MW. Of these, {full} received all 1,500 MW and {pack} requested 1,500 MW of batteries. In the low-price rush, even 1,245.43 MW each was enough for shared first. Scenarios 187, 194 and 203 were our three shared thirds overall.

In scenario 194 the winner requested 300 MW and 225 MW of batteries at each of 8126, 8060, 8112, 8127 and 2113. Both leading teams received their entire request.

| Scenario 194 | Award in MW | W3S2 score in billions | Previous deficit in billions | Overall lead over us in billions |
|---|---:|---:|---:|---:|""")
    example = [
        r
        for r in roster
        if r["test"] == "one"
        and r["scenario"] == "holdout_194"
        and r["overall_rank"] <= 3
    ]
    for r in sorted(example, key=lambda x: x["overall_rank"]):
        label = r["team"] + (" (copy)" if r["copy"] else "")
        doc.append(
            f"| {label} | {r['awarded_mw']:,.2f} | {r['round_score_m'] / 1e3:.3f} | {r['previous_deficit_m'] / 1e3:.3f} | {r['overall_gap_to_us_m'] / 1e3:.3f} |"
        )
    doc.append("""
## Can fifth or worse happen?

These are deliberately constructed examples based on the most constrained diversified lineup, spread_08. Everyone starts level in the table. They are separate from the main 46 and give no estimate of probability.

| Change to spread_08 | MW per copy | Teams ahead | Shared rank | Possible positions |
|---|---:|---|---:|---:|""")
    entries = {x["trial"]: x for x in sets["constructed"]}
    for label, x in [
        (
            "Original diversified lineup",
            next(r for r in sets["diversified"] if r["scenario"] == "spread_08"),
        ),
        ("Exchange sites among four rivals", entries["rank_both"]),
        ("Exchanges and R4 fully self-powered", entries["rank_both_power"]),
        ("Exchanges and R4 and R7 fully self-powered", entries["rank_both_power47"]),
    ]:
        doc.append(
            f"| {label} | {x['us_and_each_copy_mw']:,.2f} | {x['ahead_overall']} | {x['overall_rank']} | {x['overall_rank']}–{x['overall_last_tied']} |"
        )
    doc.append("""
R2 traded 187.5 MW each at 3135 and 1063 for 375 MW of R8's request at 7150. R9 traded 150 MW each at 8075 and 8078 for R5's 300 MW at 3056. Battery MW followed load MW. These trades preserved demand, storage and generation at every bus and each team's total request. Four rivals then beat us with 1,000, 1,050, 1,146.70 and 1,214.83 MW. Self-powered variants replace the specified rivals' batteries with private generation.

Two additional variants deliberately reassigned an existing lineup's starting deficits to put stronger teams closer. The exchanges yielded fifth in rank_tight5. With R4 fully self-powered and R9 backing 150 MW at 5359 with generation, we placed sixth in rank_tight6. The copy began level with us in both tests.

## Verification and data

All results use 120 hours and retain prior assets. For the 46 main tests we solved identical requests with equal allocation fractions and checked dispatch and scoring for the individual teams. In the 45 cases with a second, ungrouped solution, the copies differed by at most 0.022 MW before enforcing equality. The rank relative to all other teams was unchanged in every comparison. For supplemental results with small solver differences the tables use the mean across identical bids. The game CSV validator accepted all distinct bids in the constructed tests.

- [All 18 one-copy losses](one_copy_losses.csv) include the winning buses, battery, awarded MW and score gap in millions.
- [Every team](teams.csv) includes bids, bills, prior deficits and ranks. Each site entry lists bus, load MW, generator MW and battery MW. Rival IDs apply within a lineup.
- [All trials](ranks.csv), [summary](rank_summary.csv) and [constructed bids and prior deficits](constructed_bids.json) include the other sensitivity tests. Lineups overlap across test families and should be read separately.
""")
    (OUT / "README.md").write_text("\n".join(doc))


if __name__ == "__main__":
    report()
