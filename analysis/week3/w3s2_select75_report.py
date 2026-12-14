"""Reconcile the 75% site trials and compare bids against identical rival portfolios."""

import csv
from decimal import Decimal
from pathlib import Path
from statistics import fmean, median
from tempfile import TemporaryDirectory

from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS
from ercot_game.csv_validator import validate_csv_submission
from w3s2_battery_effect_report import checked
from w3s2_compare_194_report import audit
from w3s2_grid import NATIVE
from w3s2_grid import ROOT as REPO
from w3s2_grid import read as csv_read
from w3s2_live_report import HOURS, PACK, VALUE
from w3s2_results import EPS, ranking, write_csv
from w3s2_select75 import (
    BUSES,
    BY_ID,
    COMBINATIONS,
    OURS,
    PROTECTED,
    ROOT,
    SINGLES,
    label,
    plan,
    read,
)

STUDY = (0, *SINGLES, *COMBINATIONS)


def validate():
    used = {
        r["site_id"] for r in csv_read(REPO / "submissions/week3/team07_week3_sub1.csv")
    }
    items = []
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "team07_week3_sub2.csv"
        for mask in STUDY:
            team = plan(mask)
            with path.open("w", newline="") as fp:
                w = csv.writer(fp)
                w.writerow(CANONICAL_CSV_COLUMNS)
                for k, ((b, c, g, p), ref) in enumerate(
                    zip(team, OURS, strict=True), 1
                ):
                    assert [b, c, g] == ref[:3] and p == (
                        0.75 * c if b in label(mask).split("_") else ref[3]
                    )
                    sid = f"w3-s2-{k:04}"
                    assert sid not in used
                    energy = 4 * Decimal(str(p))
                    w.writerow(["team07", sid, b, c, g, p, energy])
                    items.append(
                        {
                            "reduced_sites": label(mask),
                            "mask": mask,
                            "bus": b,
                            "load_mw": c,
                            "storage_mw": p,
                            "storage_mwh": energy,
                            "storage_pct": round(100 * p / c, 7),
                        }
                    )
            report = validate_csv_submission(
                path,
                artifact_dir=NATIVE,
                horizon=120,
                max_team_connection_capacity_mw=1500,
            )
            assert (
                report.valid
                and report.site_count == 8
                and sum(c for _, c, *_ in team) == 1500
            )
            if mask == 0:
                candidate = ROOT / "original_1505" / path.name
                candidate.parent.mkdir(exist_ok=True)
                candidate.write_bytes(path.read_bytes())
                assert [
                    [
                        x["bus_id"],
                        float(x["connection_capacity_mw"]),
                        float(x["generator_capacity_mw"]),
                        float(x["storage_power_mw"]),
                    ]
                    for x in csv_read(candidate)
                ] == OURS
    write_csv(ROOT / "layouts.csv", items)


def row(mask, i, r, b):
    f = BY_ID[i]
    t = plan(mask)
    assert all(p <= c - g + 1e-7 for team in f["teams"] for _, c, g, p in team)
    assert (
        r["team"] == t
        and r["field"] == b["field"] == f["id"]
        and r["options"] == b["options"]
    )
    assert r["hours"] == 120 and r["options"]["strict"] and not r["options"]["screen"]
    audit(r, t, f)
    rank = ranking(r["scores"], f["gaps"])
    roundonly = ranking(r["scores"], [0] * 9)
    base_round = ranking(b["scores"], [0] * 9)
    assert rank["win"] == r["first"] and rank["rank_best"] == r["rank"]
    assert abs(rank["margin"] - r["margin"]) < 0.01
    assert (
        abs(r["score"] - r["scores"][0]) < 0.01
        and abs(r["bill"] - r["bills"][0]) < 0.01
    )
    assert abs(r["award"] - r["awards"][0]) < 1e-6

    def cut(bus):
        return t[bus][1] - r["site_awards"][bus]

    cuts = {bus: cut(j) for j, bus in enumerate(BUSES)}
    lost_mw = b["award"] - r["award"]
    load_change = -lost_mw * VALUE
    battery_save = (b["battery"] - r["battery"]) * PACK
    power_save = b["bill"] - r["bill"]
    score_gain = r["score"] - b["score"]
    assert abs(score_gain - (load_change + battery_save + power_save)) < 0.01
    return dict(
        mask=mask,
        reduced_sites=label(mask),
        scenario=f["id"],
        family=f["family"],
        requested_battery_mw=sum(x[3] for x in t),
        served_mw=r["award"],
        base_mw=b["award"],
        delta_mw=-lost_mw,
        full=int(r["full"]),
        base_full=int(b["full"]),
        battery_awarded_mw=r["battery"],
        overall_rank=r["rank"],
        base_overall_rank=b["rank"],
        overall_win=r["first"],
        base_win=b["first"],
        round_rank=roundonly["rank_best"],
        round_win=roundonly["win"],
        base_round_win=base_round["win"],
        severe=rank["severe"],
        overall_margin_m=r["margin"] / 1e6,
        base_margin_m=b["margin"] / 1e6,
        closest_rival="R" + str(rank["leader_rival"]),
        score_m=r["score"] / 1e6,
        base_score_m=b["score"] / 1e6,
        higher_score=int(score_gain > EPS),
        lower_score=int(score_gain < -EPS),
        delta_score_m=score_gain / 1e6,
        load_contribution_m=load_change / 1e6,
        battery_saving_m=battery_save / 1e6,
        power_saving_m=power_save / 1e6,
        power_bill_m=r["bill"] / 1e6,
        paid_per_mwh=r["bill"] / r["award"] / sum(HOURS),
        base_paid_per_mwh=b["bill"] / b["award"] / sum(HOURS),
        cuts_mw=" ".join(f"{k}={v:.4f}" for k, v in cuts.items() if v > 1e-6),
        **{"cut_mw_" + k: v for k, v in cuts.items()},
    )


def brief(mask, rows):
    def count(key):
        return sum(r[key] for r in rows)

    def avg(key, group=rows):
        return fmean(r[key] for r in group) if group else None

    def ids(pred):
        return " ".join(r["scenario"].removeprefix("holdout_") for r in rows if pred(r))

    common = [r for r in rows if r["full"] and r["base_full"]]
    safe = all(b not in PROTECTED for b in label(mask).split("_"))
    mw = rows[0]["requested_battery_mw"]
    return {
        "mask": mask,
        "reduced_sites": label(mask),
        "kept_all_protected": int(safe),
        "n": len(rows),
        "battery_mw": round(mw, 6),
        "full_storage_saving_m": (1505 - mw) * PACK / 1e6,
        "overall_wins": count("overall_win"),
        "round_wins": count("round_win"),
        "severe": count("severe"),
        "wins_less_twice_severe": count("overall_win") - 2 * count("severe"),
        "full": count("full"),
        "avg_mw": avg("served_mw"),
        "min_mw": min(r["served_mw"] for r in rows),
        "higher_score": count("higher_score"),
        "lower_score": count("lower_score"),
        "mean_score_b": avg("score_m") / 1000,
        "mean_delta_m": avg("delta_score_m"),
        "median_delta_m": median(r["delta_score_m"] for r in rows),
        "min_delta_m": min(r["delta_score_m"] for r in rows),
        "max_delta_m": max(r["delta_score_m"] for r in rows),
        "mean_load_contribution_m": avg("load_contribution_m"),
        "mean_battery_saving_m": avg("battery_saving_m"),
        "mean_power_saving_m": avg("power_saving_m"),
        "same_full_n": len(common),
        "same_full_delta_m": avg("delta_score_m", common),
        "same_full_bill_saving_m": avg("power_saving_m", common),
        "same_full_paid": avg("paid_per_mwh", common),
        "wins_added": ids(lambda r: r["overall_win"] and not r["base_win"]),
        "wins_lost": ids(lambda r: r["base_win"] and not r["overall_win"]),
        "full_lost": ids(lambda r: r["base_full"] and not r["full"]),
        "full_gained": ids(lambda r: r["full"] and not r["base_full"]),
        "worst_rank": max(r["overall_rank"] for r in rows),
        "worst_score_change_case": min(rows, key=lambda r: r["delta_score_m"])[
            "scenario"
        ],
    }


def collect(complete=True):
    base = {i: checked("eight", "1505", f) for i, f in BY_ID.items()}
    assert PROTECTED == {
        b
        for r in base.values()
        for b, a in zip(BUSES, r["alphas"][0], strict=True)
        if a < 1
    }
    data = {}
    totals = []
    for mask in STUDY:
        rows = []
        for i, b in base.items():
            r, status = read(mask, i) if mask else (b, "ok")
            if status != "ok":
                if not complete:
                    continue
                raise ValueError((mask, i, status))
            rows.append(row(mask, i, r, b))
        if not rows:
            continue
        data[mask] = rows
        totals.append(brief(mask, rows))
    if complete:
        assert len(totals) == 20 and all(t["n"] == 46 for t in totals)
        write_csv(ROOT / "summary.csv", totals)
        write_csv(ROOT / "by_scenario.csv", [r for rows in data.values() for r in rows])
    return data, totals


def table(entries):
    lines = [
        "| Buses at 75% | Battery MW | Overall wins | W3S2 wins | 4th or worse | Full awards | Mean MW | Higher score | Mean score change ($M) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for t in entries:
        what = t["reduced_sites"].replace("_", ", ") if t["mask"] else "**Original**"
        bat = f"{t['battery_mw']:,.4f}".rstrip("0").rstrip(".")
        lines.append(
            f"| {what} | {bat} | {t['overall_wins']} | {t['round_wins']} | {t['severe']} | {t['full']} | {t['avg_mw']:,.2f} | {t['higher_score'] if t['mask'] else '—'} | {t['mean_delta_m']:+,.2f} |"
        )
    return "\n".join(lines)


def focus(rows):
    body = [
        "| Scenario | MW before | MW after | Overall rank before → after | Score change ($M) |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in sorted(rows, key=lambda r: r["delta_score_m"]):
        if (
            r["lower_score"]
            or r["base_win"] != r["overall_win"]
            or r["base_full"] != r["full"]
        ):
            body.append(
                f"| {r['scenario']} | {r['base_mw']:,.2f} | {r['served_mw']:,.2f} | {r['base_overall_rank']} → {r['overall_rank']} | {r['delta_score_m']:+,.2f} |"
            )
    return "\n".join(body)


def sensitivity(tested, observations):
    """Change only prior deficits and the weight on the two largest downside cases."""
    from collections import defaultdict

    from w3s2_results import variants

    cases = defaultdict(list)
    for i, f in BY_ID.items():
        b = checked("eight", "1505", f)
        r, status = read(tested, i)
        assert status == "ok"
        for name, gaps in variants(f):
            old = ranking(b["scores"], gaps)
            new = ranking(r["scores"], gaps)
            cases[name].append((old, new))
    outputs = []
    for name, pairs in cases.items():
        assert len(pairs) == 46
        outputs.append(
            {
                "previous_standings": name,
                "original_first": sum(a["win"] for a, b in pairs),
                "smaller_first": sum(b["win"] for a, b in pairs),
                "new_wins": sum(b["win"] > a["win"] for a, b in pairs),
                "lost_wins": sum(b["win"] < a["win"] for a, b in pairs),
                "changed_rank": sum(a["rank_best"] != b["rank_best"] for a, b in pairs),
            }
        )
    write_csv(ROOT / "standings_1041.csv", outputs)
    assert len(outputs) == 17
    hit = [r for r in observations if r["cut_mw_1041"] >= 74.999999]
    assert {r["scenario"] for r in hit} == {"live_02_price", "live_04_diversified"}
    miss = [r for r in observations if r not in hit]
    residual = fmean(r["delta_score_m"] for r in miss)
    severe = fmean(r["delta_score_m"] for r in hit)
    p = residual / (residual - severe)
    assert (
        abs(
            (residual * 44 + severe * 2) / 46
            - fmean(r["delta_score_m"] for r in observations)
        )
        < 1e-5
    )
    return f"""## How much does the answer depend on rival behavior?

In the low-price rush and diversified lineups, the smaller bid lost all 75 MW at bus 1041. Our overall rank stayed first both times. In the other 44 lineups the smaller bid gained an average of ${residual:,.2f}M. The two complete cuts cost an average of ${abs(severe):,.2f}M. If those two cases together received {p:.2%} of the weight, the two bids would have equal mean scores. Equal weights across all 46 assign them {2 / 46:.2%}. This calculation keeps the mix within each group fixed. It is a sensitivity check based on observed damage, and gives no estimate of how likely those cuts are.

The two bids had the same number of first places under {sum(r["original_first"] == r["smaller_first"] for r in outputs)} of {len(outputs)} [starting-score assumptions](standings_1041.csv). These include scoring W3S2 alone, changing which rival starts level with us, varying small leads and bringing more rivals close to us. These comparisons reuse the dispatch outcomes."""


def report():
    from w3s2_select75_duel import collect as duel

    validate()
    data, totals = collect()
    original = totals[0]
    single = sorted(totals[1:9], key=merit, reverse=True)
    several = sorted(totals[9:], key=merit, reverse=True)
    trial = next(t for t in totals if t["reduced_sites"] == "1041")
    observations = data[trial["mask"]]
    direct = duel(trial["mask"])
    assert len(direct) == len(observations) == 46
    d1 = sum(r["reduced_beats_original"] for r in direct)
    d2 = sum(r["original_beats_reduced"] for r in direct)
    first1 = sum(r["reduced_first"] for r in direct)
    first2 = sum(r["original_first"] for r in direct)
    assert all(
        (r["advantage_mw_1041"] < -0.001) == bool(r["original_beats_reduced"])
        for r in direct
    )
    assert all(
        abs(r["advantage_mw_1041"]) < 0.001
        for r in direct
        if r["reduced_beats_original"]
    )
    assert (
        max(abs(r[f"advantage_mw_{b}"]) for b in BUSES if b != "1041" for r in direct)
        < 0.03
    )
    duel_mw = -fmean(r["advantage_mw_1041"] for r in direct)
    direct_delta = fmean(r["delta_m"] for r in direct)
    s1 = [r for r in observations if r["scenario"].startswith("live_")]
    s2 = [r for r in observations if r not in s1]
    assert len(s1) == 4 and len(s2) == 42
    better = [r for r in observations if r["higher_score"]]
    worse = [r for r in observations if r["lower_score"]]
    gain = fmean(r["delta_score_m"] for r in better)
    loss = -fmean(r["delta_score_m"] for r in worse)
    changes = [r for r in observations if r["base_win"] != r["overall_win"]]
    short_cols = [
        "scenario",
        "base_mw",
        "served_mw",
        "cut_mw_1041",
        "base_overall_rank",
        "overall_rank",
        "round_rank",
        "overall_margin_m",
        "delta_score_m",
        "load_contribution_m",
        "battery_saving_m",
        "power_saving_m",
        "cuts_mw",
    ]
    write_csv(
        ROOT / "focus_1041.csv",
        [
            {k: r[k] for k in short_cols}
            for r in sorted(observations, key=lambda r: r["delta_score_m"])
        ],
    )
    out = f"""# W3S2 · Testing 75% battery coverage on selected sites

{conclusion(original, single, several, trial)}

[Validated 1,505 MW bid used as the baseline](original_1505/team07_week3_sub2.csv). This is a separate analysis copy. The existing file in the submission folder used the older 1,520 MW layout at the time of the comparison. No submission file was changed or uploaded.

## Compare one change at a time

{table([original] + single)}

Each row uses the same 46 rival lineups. Higher score counts how often our W3S2 score increased compared with the original bid facing the same nine rivals. An overall win means sole first place after including assumed earlier score gaps. The closest rival starts level with us. A W3S2 win uses only this round. The last column gives the mean score change under equal scenario weights. Totals are from the model and do not estimate actual winning probabilities.

## What happens at 1041

Reducing the 75 MW site's battery from 76 to 56.25 MW (225 MWh) brings the portfolio to 1,485.25 MW. The other seven sites keep their original batteries. With full service on both bids, the smaller battery saves $27.65M, before changes in the power bill. Across the {trial["same_full_n"]} common full awards, the mean score change including electricity is ${trial["same_full_delta_m"]:+,.2f}M.

The score improved in {len(better)} cases by an average of ${gain:,.2f}M. The {len(worse)} decreases averaged ${loss:,.2f}M. The overall winner status changed in {len(changes)} cases. The table includes every lower score or change in full service or overall win status.

{focus(observations)}

For the 42 holdout lineups, the average score change was ${fmean(r["delta_score_m"] for r in s2):+,.2f}M. For the four custom lineups it was ${fmean(r["delta_score_m"] for r in s1):+,.2f}M. Both groups count toward the primary result. The [1041 breakdown](focus_1041.csv) separates lost load value net of site costs, battery savings and changes in electricity expense, all in millions of game dollars.

{sensitivity(trial["mask"], observations)}

## Protect the four sites that had cuts

In the original 46 cases, 6076, 7079, 7390 and 2113 were the only sites that experienced cuts. We kept all four original batteries and tested every pair, triple and the full group of the four remaining sites. This selection rule leaves 1047, 8159, 1041 and 2091 eligible for reductions. Results exclude combinations that reduce a protected site along with another site.

{table([original] + several)}

## Direct contest with the original bid

In a separate experiment the closest rival submitted the original 1,505 MW bid. We submitted the version with 56.25 MW at 1041. Eight other rivals retained their original bids. Both competing bids started level. The direct comparison tests a specific copying risk and is separate from the 46 original lineups.

| Same market | Original bid | Smaller battery at 1041 |
|---|---:|---:|
| Higher score than the other bid | {d2} | {d1} |
| Sole first overall out of ten teams | {first2} | {first1} |
| Average award in MW | {fmean(r["original_mw"] for r in direct):,.2f} | {fmean(r["reduced_mw"] for r in direct):,.2f} |

The original earned a higher score every time it received more MW at 1041. The smaller bid won each time the 1041 awards were equal. Across all 46 contests the smaller bid received {duel_mw:.2f} MW less on average at 1041, with a mean score change of ${direct_delta:,.2f}M. The two bids matched to within 0.03 MW at each of the other seven sites. [Direct contest results](duel_1041.csv)

## Model and checks

- All 20 layouts request 1,500 MW at the same eight sites with no local generation and four-hour storage. At selected sites power equals 75% of that site's requested load. Each layout passed the course CSV validator and the check for unused site IDs.
- Rival batteries are capped at their grid request in the 46 original fields. This excludes the extra-storage stress case. The direct contest is the only set with a rival using our 1,505 MW bid.
- Each solve keeps the W3S1 assets connected. Only new requests are cut. The model reoptimizes allocation and checks 120 hours of dispatch with battery discharge limited to site load. The score reconciliation uses awarded batteries, the discounted electricity bill and the value of served load net of site cost. The original 46 results were reused and audited.
- Severe means fourth overall or worse. The risk comparison subtracts two wins for each such finish. The tables sort by that metric, then outright wins and mean score. We kept the selected bid unchanged.

[Summary and changes in wins](summary.csv) · [All 920 matched rows](by_scenario.csv) · [Tested site layouts](layouts.csv)
"""
    (ROOT / "README.md").write_text(out.replace("$-", "−$").replace("$+", "+$"))


def merit(t):
    return t["wins_less_twice_severe"], t["overall_wins"], t["mean_score_b"]


def conclusion(original, single, several, trial):
    other = max(single + several, key=merit)
    top = max(t["overall_wins"] for t in single + several)
    score = max(t["mean_delta_m"] for t in single + several)
    direction = "increased" if trial["mean_delta_m"] > 0 else "decreased"
    first = f"The original 1,505 MW bid won {original['overall_wins']} of 46 scenarios overall. The best win count among 19 smaller bids was {top}."
    if score < 0:
        first += " All 19 smaller bids reduced the mean score."
    second = f"The 1041 reduction won {trial['overall_wins']} overall and secured the full 1,500 MW in {trial['full']} cases, compared with {original['full']} for the original. Its mean score {direction} by ${abs(trial['mean_delta_m']):,.2f}M."
    pick = (
        "the full 1,505 MW bid"
        if merit(original) >= merit(other)
        else "75% coverage at " + other["reduced_sites"].replace("_", ", ")
    )
    return f"**The preferred choice is {pick}.** {first}\n\n{second}"


if __name__ == "__main__":
    report()
