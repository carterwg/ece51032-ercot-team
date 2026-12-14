"""Check the 1,504.20 MW field and W2 replays, then export ranked results."""

import json
from collections import Counter, defaultdict
from math import fsum
from statistics import median

from w3s2_live_report import FUEL, PACK, RULE, VALUE
from w3s2_results import EPS, write_csv
from w3s2_review import verify
from w3s2_rival_replay import DEST, FS, OURS, ROOT, W2, W2BID, cases, lookup, read


def validate_archive():
    agg = defaultdict(lambda: [0.0, 0.0, 0.0])
    for row in read(W2 / "possible_bus_splits.csv"):
        for i, k in enumerate(("load_mw", "generator_mw", "storage_power_mw")):
            agg[row["bus_id"]][i] += float(row[k])
    published = read(
        ROOT
        / "submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv"
    )
    assert set(agg) == {row["bus_id"] for row in published}
    for row in published:
        for i, k in enumerate(("load_mw", "generator_mw", "storage_power_mw")):
            assert abs(agg[row["bus_id"]][i] - float(row[k])) < 0.00051
    assert round((1500 * VALUE - 1125 * PACK) / 1e9, 3) == 53.215
    return len(published)


def standings(f, r):
    err, verified = verify(r)
    assert r["gaps"] == f["gaps"] and r["team"] == OURS
    teams = [OURS] + f["teams"]
    gaps = [0] + r["gaps"]
    scores = r["scores"]
    adjusted = [s - g for s, g in zip(scores, gaps, strict=True)]
    out = []
    for j, (t, alphas, score, bill) in enumerate(
        zip(teams, r["alphas"], scores, r["bills"], strict=True)
    ):
        assert all(0 <= a <= 1 for a in alphas) and sum(s[1] for s in t) <= 1500.00001
        c, g, p = [
            fsum(s[k] * a for s, a in zip(t, alphas, strict=True)) for k in (1, 2, 3)
        ]
        assert abs(c - r["awards"][j]) < 1e-5
        assert (
            abs(
                c * VALUE
                - g * (RULE.generator_capital_cost_per_mw + FUEL)
                - p * PACK
                - bill
                - score
            )
            < 0.01
        )
        key = f"R{j}" if j else "Team 07"
        label = f["labels"][j - 1] if j and "labels" in f else key
        if j and sorted(t) == sorted(W2BID):
            label = "Inferred W2S2 winner"
        out.append(
            {
                "scenario": f["id"],
                "slot": key,
                "label": label,
                "sites": len(t),
                "request_mw": sum(s[1] for s in t),
                "award_mw": c,
                "storage_mw": p,
                "generator_mw": g,
                "starting_deficit_m": gaps[j] / 1e6,
                "bill_m": bill / 1e6,
                "battery_cost_m": p * PACK / 1e6,
                "score_m": score / 1e6,
                "round_rank": 1 + sum(y > score + EPS for y in scores),
                "round_tied": sum(abs(y - score) <= EPS for y in scores) > 1,
                "cumulative_rank": 1 + sum(y > adjusted[j] + EPS for y in adjusted),
                "cumulative_tied": sum(abs(y - adjusted[j]) <= EPS for y in adjusted)
                > 1,
                "round_lead_over_us_m": (score - scores[0]) / 1e6,
                "cumulative_lead_over_us_m": (adjusted[j] - adjusted[0]) / 1e6,
            }
        )
    assert out[0]["cumulative_rank"] == verified["rank_best"]
    return out, err


def losses():
    members = []
    sites = []
    losses = []
    appearance = Counter()
    full = Counter()
    wins = Counter()
    for f in FS:
        r = lookup(f)
        rows, _err = standings(f, r)
        members.extend(rows)
        me = rows[0]
        for j, (t, x) in enumerate(zip(f["teams"], rows[1:], strict=True), 1):
            for ratio in (0.75, 0.85, 1.0):
                if all(g == 0 and abs(c * ratio - p) < 1e-6 for b, c, g, p in t):
                    appearance[ratio] += 1
                    full[ratio] += int(abs(x["award_mw"] - 1500) < 1e-5)
                    wins[ratio] += int(x["round_lead_over_us_m"] > 0.00000001)
            if x["round_rank"] >= me["round_rank"]:
                continue
            assert (
                x["generator_mw"] == me["generator_mw"] == 0
                and x["award_mw"] == me["award_mw"] == 1500
            )
            saved = me["battery_cost_m"] - x["battery_cost_m"]
            premium = x["bill_m"] - me["bill_m"]
            assert abs(saved - premium - x["round_lead_over_us_m"]) < 1e-7
            losses.append(
                {
                    "scenario": f["id"],
                    "rival": x["slot"],
                    "our_cumulative_rank": me["cumulative_rank"],
                    "our_round_rank": me["round_rank"],
                    "rival_cumulative_rank": x["cumulative_rank"],
                    "rival_round_rank": x["round_rank"],
                    "sites": len(t),
                    "storage_mw": x["storage_mw"],
                    "battery_percent": x["storage_mw"] / 15,
                    "our_bill_m": me["bill_m"],
                    "rival_bill_m": x["bill_m"],
                    "battery_saving_m": saved,
                    "extra_bill_m": premium,
                    "round_lead_m": x["round_lead_over_us_m"],
                    "starting_deficit_m": x["starting_deficit_m"],
                    "cumulative_lead_m": x["cumulative_lead_over_us_m"],
                    "buses": " ".join(s[0] for s in t),
                }
            )
            for (b, c, g, p), a in zip(t, r["alphas"][j], strict=True):
                sites.append(
                    {
                        "scenario": f["id"],
                        "rival": x["slot"],
                        "bus": b,
                        "request_mw": c,
                        "award_mw": c * a,
                        "generator_mw": g,
                        "storage_mw": p,
                        "energy_mwh": 4 * p,
                        "battery_percent": p * 100 / c,
                    }
                )
    write_csv(DEST / "baseline_rankings.csv", members)
    write_csv(
        DEST / "rivals_ahead.csv",
        sorted(losses, key=lambda x: (x["scenario"], x["rival_round_rank"])),
    )
    write_csv(DEST / "rival_sites.csv", sites)
    write_csv(
        DEST / "uniform_rivals.csv",
        [
            {
                "storage_percent": v * 100,
                "appearances": appearance[v],
                "full_awards": full[v],
                "beat_us_on_round_score": wins[v],
            }
            for v in sorted(appearance)
        ],
    )
    print(
        "Original fields, 75%, 85%, 100% appearances / full / beat us",
        [(v, appearance[v], full[v], wins[v]) for v in sorted(appearance)],
    )
    return [x["scenario"] for x in losses if x["rival_cumulative_rank"] == 1]


def report():
    print("W2 bus rows matched", validate_archive())
    originals = losses()
    assert len(originals) == 4
    data = list(cases())
    assert json.loads((DEST / "fields.json").read_text()) == data
    records = {}
    members = []
    w2_sites = []
    errors = []
    for f in data:
        r = lookup(f)
        rows, err = standings(f, r)
        members.extend(rows)
        errors.append(err)
        us = rows[0]
        them = rows[f["nearest"] + 1]
        j = f["nearest"] + 1
        for (b, c, _, p), a in zip(f["teams"][j - 1], r["alphas"][j], strict=True):
            w2_sites.append(
                {
                    "scenario": f["id"],
                    "slot": them["slot"],
                    "bus": b,
                    "request_mw": c,
                    "award_mw": c * a,
                    "cut_mw": c * (1 - a),
                    "requested_storage_mw": p,
                    "awarded_storage_mw": p * a,
                }
            )
        assert (
            them["label"] == "Inferred W2S2 winner" and them["starting_deficit_m"] == 0
        )
        records[f["id"]] = {
            "scenario": f["id"],
            "w2_slot": them["slot"],
            "our_round_rank": us["round_rank"],
            "w2_round_rank": them["round_rank"],
            "w2_round_tied": them["round_tied"],
            "our_cumulative_rank": us["cumulative_rank"],
            "w2_cumulative_rank": them["cumulative_rank"],
            "our_mw": us["award_mw"],
            "w2_mw": them["award_mw"],
            "our_score_m": us["score_m"],
            "w2_score_m": them["score_m"],
            "our_lead_over_w2_m": -them["round_lead_over_us_m"],
            "our_bill_m": us["bill_m"],
            "w2_bill_m": them["bill_m"],
            "round_winner": next(x["label"] for x in rows if x["round_rank"] == 1),
            "cumulative_winner": next(
                x["label"] for x in rows if x["cumulative_rank"] == 1
            ),
        }
    panel = [records[f["id"]] for f in FS]
    swaps = [dict(records.get("swap_" + n, records[n]), scenario=n) for n in originals]
    assert len(panel) == 47
    write_csv(DEST / "all_replay_rankings.csv", members)
    write_csv(DEST / "w2_replay_sites.csv", w2_sites)
    write_csv(DEST / "closest_rival_47.csv", panel)
    write_csv(DEST / "replace_four_winners.csv", swaps)
    write_csv(
        DEST / "direct_and_class.csv",
        [x for x in members if x["scenario"] in ("pair", "awards")],
    )
    print(
        len(records),
        "verified replays. Maximum bill reconstruction error in dollars",
        max(errors),
    )
    for k in (
        "our_cumulative_rank",
        "w2_cumulative_rank",
        "our_round_rank",
        "w2_round_rank",
    ):
        print(k, Counter(x[k] for x in panel))
    for k in ("our_mw", "w2_mw"):
        print(
            k,
            "full, zero, median",
            sum(x[k] == 1500 for x in panel),
            sum(x[k] == 0 for x in panel),
            median(x[k] for x in panel),
        )
    print(
        "W2 beats us",
        [
            (x["scenario"], x["our_lead_over_w2_m"])
            for x in panel
            if x["our_lead_over_w2_m"] < 0
        ],
    )


if __name__ == "__main__":
    report()
