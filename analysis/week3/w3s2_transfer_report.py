"""Audit complete transfer tests and isolate any change in the 43 original first places."""

import json
from collections import defaultdict
from statistics import fmean

from ercot_game.csv_validator import validate_csv_submission
from w3s2_compare_194 import result
from w3s2_compare_194_report import audit, outcome
from w3s2_design import export
from w3s2_grid import NATIVE, OUT
from w3s2_results import ranking, read_case, write_csv
from w3s2_transfers import DEST, FS, OURS, TARGETS, plan, transfers

ORIG = "original"
MAIN = [str(mw) + "_7079_all" for mw in (100, 200, 300)]
MIXED = [
    "100_8159_2113",
    "200_7150x100-7390x50-6076x50_2113",
    "300_7150x100-7390x75-7079x125_2113",
]


def short(field):
    return field.removeprefix("holdout_")


def take(r, t, f):
    audit(r, t, f)
    a = outcome(r, 0)
    q = ranking(r["scores"], f["gaps"])
    assert r["first"] == a["cumulative_win"] == q["win"]
    assert r["rank"] == a["cumulative_rank"] == q["rank_best"]
    assert abs(q["margin"] - r["margin"]) < 0.01
    j = q["leader_rival"]
    return dict(
        **a,
        margin_m=r["margin"] / 1e6,
        closest="R" + str(j),
        closest_mw=r["awards"][j],
        cuts_mw=" | ".join(
            f"{b} ({c - x:.3f})"
            for (b, c, g, p), x in zip(t, r["site_awards"], strict=True)
            if x < c - 1e-6
        ),
        **{f"R{i}_award_mw": x for i, x in enumerate(r["awards"][1:], 1)},
    )


def readall():
    panels = defaultdict(dict)
    for f in FS:
        k = f["id"]
        panels[ORIG][k] = take(result(ORIG, OURS, f), OURS, f)
        for path in DEST.glob("*__" + k + ".json"):
            name = path.name.split("__")[0]
            t = plan(name)
            r, status = read_case(DEST, name, t, f)
            assert status == "ok", (name, k, status)
            assert r["options"]["strict"]
            panels[name][k] = take(r, t, f)
    return panels


def describe(d):
    return " + ".join(f"{x} from {b}" for b, x in d.items())


def measures(panels):
    base = panels[ORIG]

    def wins(d):
        return {short(k) for k, r in d.items() if r["cumulative_win"]}

    before = wins(base)
    assert len(before) == 43 and {short(k) for k in base} - before == set(
        map(str, TARGETS)
    )
    names = [ORIG, *MAIN, *MIXED]
    names += sorted(n for n in panels if n not in names and len(panels[n]) == 47)
    summaries = []
    cases = []
    pilots = []
    layouts = []
    for n in [*names, *sorted(set(panels) - set(names))]:
        rows = panels[n]

        def total(k, panel=rows):
            return sum(x[k] for x in panel.values())

        for k, r in rows.items():
            orig = base[k]
            delta = r["cumulative_win"] - orig["cumulative_win"]
            line = dict(
                plan=n,
                scenario=k,
                old_win=orig["cumulative_win"],
                old_rank=orig["cumulative_rank"],
                old_margin_m=orig["margin_m"],
                old_mw=orig["mw"],
                old_round_win=orig["round_win"],
                old_round_rank=orig["round_rank"],
                old_top_rival=orig["closest"],
                old_top_rival_mw=orig["closest_mw"],
                same_rival_new_mw=r[orig["closest"] + "_award_mw"],
                change={
                    1: "gained",
                    0: "held" if r["cumulative_win"] else "still lost",
                    -1: "lost",
                }[delta],
                score_change_m=r["score_m"] - orig["score_m"],
                bill_change_m=r["bill_m"] - orig["bill_m"],
                **r,
            )
            (cases if n in names else pilots).append(line)
        if n not in names:
            continue
        assert rows.keys() == base.keys()
        taken, added = ({}, {}) if n == ORIG else transfers(n)
        t = OURS if n == ORIG else plan(n)
        for b, c, g, p in t:
            layouts.append(
                {
                    "plan": n,
                    "bus": b,
                    "load_mw": c,
                    "storage_mw": p,
                    "energy_mwh": round(4 * p, 7),
                }
            )
        after = wins(rows)
        both = [k for k, r in rows.items() if r["full"] and base[k]["full"]]
        summaries.append(
            dict(
                plan=n,
                moved_mw=sum(taken.values()),
                sources=describe(taken),
                destinations=describe(added).replace("from", "to"),
                sites=len(t),
                retained=len(after & before),
                gained=", ".join(sorted(after - before)),
                lost=", ".join(sorted(before - after)),
                cumulative_wins=len(after),
                round_wins=total("round_win"),
                old_round_wins_lost=", ".join(
                    short(k)
                    for k, r in rows.items()
                    if base[k]["round_win"] and not r["round_win"]
                ),
                new_round_wins=", ".join(
                    short(k)
                    for k, r in rows.items()
                    if not base[k]["round_win"] and r["round_win"]
                ),
                fourth_or_worse=total("severe"),
                full=total("full"),
                min_mw=min(r["mw"] for r in rows.values()),
                mean_mw=fmean(r["mw"] for r in rows.values()),
                mean_score_change_m=fmean(
                    r["score_m"] - base[k]["score_m"] for k, r in rows.items()
                ),
                both_full=len(both),
                mean_bill_change_both_full_m=fmean(
                    rows[k]["bill_m"] - base[k]["bill_m"] for k in both
                ),
                smallest_win_m=min(
                    r["margin_m"] for r in rows.values() if r["cumulative_win"]
                ),
                **{
                    f"margin_{i}_m": rows["holdout_" + str(i)]["margin_m"]
                    for i in TARGETS
                },
            )
        )
    for fn, data in [
        ("summary", summaries),
        ("cases", cases),
        ("layouts", layouts),
        ("partial", pilots),
    ]:
        if data:
            write_csv(DEST / (fn + ".csv"), data)
    return summaries


def candidate(n):
    ident = "transfer_" + n
    t = plan(n)
    export({ident: t})
    path = OUT / "choices" / ident / "team07_week3_sub2.csv"
    check = validate_csv_submission(
        path, artifact_dir=NATIVE, horizon=120, max_team_connection_capacity_mw=1500
    )
    assert check.valid and check.site_count == len(t)
    path.with_suffix(".csv.check.json").write_text(
        json.dumps(check.as_json(), indent=2)
    )
    return path.relative_to(OUT)


def report(panels, stats):
    header = """# Week 3 submission 2 • Moving load to the five buses from scenario 194

All bids request 1,500 MW with 1,504.20 MW / 6,016.80 MWh of storage and no new generation. Each bid faces [the same 47 simulated lineups](../live/all_fields.json) with the same nine rivals and Week 3 submission 1 carryover in each comparison. Scenario 194 keeps its original R6 entry. The final live case deliberately tests rivals with extra storage.

A win means sole first place on cumulative score, starting level with our nearest rival and keeping the previously modeled gaps to the others. Round wins compare submission 2 scores alone. Each scenario counts once. The original four losses were 168, 194, 196 and 201. A retained win is one of the other 43 specific scenarios.

| Test | Moved MW | Kept of 43 | Gained | Gave up | Wins of 47 | Round wins | Full awards | Minimum MW | Mean score change ($M) |
|---|---:|---:|---|---|---:|---:|---:|---:|---:|"""
    lines = [header]
    names = [s["plan"] for s in stats]
    eligible = [i for i, x in enumerate(stats) if x["retained"] == 43]
    best = max(
        eligible,
        key=lambda i: (
            stats[i]["cumulative_wins"],
            -stats[i]["fourth_or_worse"],
            stats[i]["mean_score_change_m"],
        ),
    )
    pick = stats[best]
    name = names[best]
    base = panels[ORIG]
    final = panels[name]
    smallest = min(
        (r["margin_m"], short(k)) for k, r in final.items() if r["cumulative_win"]
    )
    low = min((r["mw"], short(k)) for k, r in final.items())
    lines[0] = lines[0].replace(
        "All bids request",
        f"**Test {best} keeps all 43 prior first places and wins {pick['cumulative_wins']} of 47.** Among layouts that kept every win, the comparison prioritizes cumulative first places, then fewer finishes below third and higher mean score. The smallest positive margin in this layout is ${smallest[0]:,.2f}M in {smallest[1]}.\n\nAll bids request",
    )
    for i, x in enumerate(stats):
        lines.append(
            f"| {i} | {x['moved_mw']} | {x['retained']} | {x['gained'] or '—'} | {x['lost'] or '—'} | {x['cumulative_wins']} | {x['round_wins']} | {x['full']} | {x['min_mw']:,.2f} | {x['mean_score_change_m']:+,.2f} |"
        )
    lines += [
        "",
        f"## Test {best} and the original four losses",
        "",
        "The rival columns track the team that originally beat us in each lineup. The last column compares our new score with the highest rival score after the transfer and starting gaps. A different team can become our closest competitor.",
        "",
        "| Scenario | Prior winner | Their MW before | Their MW after | Our MW after | Our new rank | Margin ($M) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for i in TARGETS:
        key = f"holdout_{i}"
        b, r = base[key], final[key]
        j = b["closest"]
        lines.append(
            f"| {i} | {j} | {b['closest_mw']:,.2f} | {r[j + '_award_mw']:,.2f} | {r['mw']:,.2f} | {r['cumulative_rank']} | {r['margin_m']:+,.2f} |"
        )
    lines += [
        "",
        f"In 194 both R6 and R2 originally scored above us. R2's new award was {final['holdout_194']['R2_award_mw']:,.2f} MW. Our bill changed by ${final['holdout_168']['bill_m'] - base['holdout_168']['bill_m']:+,.2f}M in 168 and ${final['holdout_194']['bill_m'] - base['holdout_194']['bill_m']:+,.2f}M in 194.",
        "",
        f"Across the {pick['both_full']} scenarios where both layouts got full awards, the mean change in our bill was {pick['mean_bill_change_both_full_m']:+,.2f} million dollars. Positive means more expensive. Our mean award across all 47 changed from {stats[0]['mean_mw']:,.2f} to {pick['mean_mw']:,.2f} MW. The smallest award was {low[0]:,.2f} MW in {low[1]}.",
        "",
        f"Counting only W3S2 scores, this layout added first places in {pick['new_round_wins'] or 'no scenarios'} and gave up first places in {pick['old_round_wins_lost'] or 'no scenarios'}. The 43-win requirement refers to cumulative standings.",
        "",
        f"### Where test {best} received less than 1,500 MW",
        "",
        "| Scenario | Award (MW) | Bus and cut (MW) | Cumulative rank | Round rank |",
        "|---|---:|---|---:|---:|",
        *[
            f"| {short(k)} | {r['mw']:,.2f} | {r['cuts_mw'].replace(' | ', ', ')} | {r['cumulative_rank']} | {r['round_rank']} |"
            for k, r in final.items()
            if not r["full"]
        ],
    ]
    control = name.split("+")[0]
    if control != name and "holdout_209" in panels.get(control, {}):
        a = panels[control]["holdout_209"]
        b = final["holdout_209"]
        lines += [
            "",
            "### Why storage placement matters",
            "",
            f"In scenario 209 we repeated the same load move with storage following load proportionally. We received {a['mw']:,.2f} MW and ranked {a['cumulative_rank']}. Redistributing storage within the same budget gave us {b['mw']:,.2f} MW and rank {b['cumulative_rank']}. The proportional control is a targeted check. Only full 47-scenario runs appear in the main comparison.",
            "",
            f"### Exact settings for test {best}",
            "",
            "| Bus | Load (MW) | Storage power (MW) | Storage energy (MWh) |",
            "|---|---:|---:|---:|",
            *[
                f"| {bus} | {mw} | {p:.4f} | {4 * p:.4f} |"
                for bus, mw, g, p in plan(name)
            ],
            "| **Total** | **1,500** | **1,504.20** | **6,016.80** |",
        ]
    lines += [
        "",
        "## What moved",
        "",
        "Test 0 is the [original nine-site bid](../choices/trim_1504p2/team07_week3_sub2.csv). Tests 1–3 reduce the largest site, bus 7079, by 100, 200 and 300 MW respectively. Each divides that load equally among 8126, 8060, 8112, 8127 and 2113. The storage moves in proportion to each donor's original storage-to-load ratio. Tests with extra battery changes keep the same overall storage budget.",
        "",
    ]
    for i, x in enumerate(stats[4:], 4):
        n = x["plan"]
        taken, added = transfers(n)
        sources = ", ".join(f"{b} ({v} MW)" for b, v in taken.items())
        destinations = " and ".join(f"{b} ({v} MW)" for b, v in added.items())
        msg = f"* Test {i} moves load from {sources} to {destinations}."
        if "+" in n:
            before = {b: p for b, c, g, p in plan(n.split("+")[0])}
            shifts = [
                f"{p - before[b]:+.4f} MW at {b}"
                for b, c, g, p in plan(n)
                if abs(p - before[b]) > 1e-7
            ]
            msg += " The additional storage changes are " + ", ".join(shifts) + "."
        if x["retained"] == 43 and x["gained"]:
            msg += f" [Validated candidate CSV](../{candidate(n)})"
        lines.append(msg)
    lines += [
        "",
        "## Cumulative margin against the best rival in each original loss ($M)",
        "",
        "| Test | 168 | 194 | 196 | 201 |",
        "|---|---:|---:|---:|---:|",
    ]
    for i, x in enumerate(stats):
        lines.append(
            f"| {i} | "
            + " | ".join(f"{x[f'margin_{k}_m']:+,.2f}" for k in TARGETS)
            + " |"
        )
    lines += [
        "",
        "Positive margins win. The leading rival can change with the bid. See [all 47 matched scenarios for each completed bid](cases.csv), [summary](summary.csv) and [exact bus and battery settings](layouts.csv). The summary also compares electricity bills on cases where both bids won the full 1,500 MW. This avoids treating reduced consumption from a cut as a discount.",
        "",
        "## Checks and scope",
        "",
        "Each completed result was checked against the saved rival bids, the test bid and the prior score gaps. The audit covers all 120 hours, storage balance, our purchases and bill, site awards, all ten scores and the cumulative rank. The search used the same scenarios for selecting and evaluating alternatives. These counts are conditional simulations and cannot guarantee a future ranking.",
        "",
        "The [partial dispatch tests](partial.csv) are separate from the 47-case comparison. The peak-day allocation screens in the screen folder only helped choose additional layouts. They exclude full dispatch and do not count as wins.",
        "",
        "## Reproduction",
        "",
        "Run from the team repository with the solver environment and saved baseline in place. The first number of a test name is total MW transferred. Source and destination splits use equal shares unless an x gives explicit MW. The optional plus suffix gives extra storage adjustments in hundredths of a MW. An m marks a reduction and 2113 receives the balance. The official submission is unchanged.",
        "",
        "```sh",
        "export PYTHONPATH=analysis/week3:ercot-connection-game",
        "bids=(",
        *[f"  {n}" for n in names[1:]],
        ")",
        '.venv/bin/python analysis/week3/w3s2_transfers.py "${bids[@]}" --workers 5',
        ".venv/bin/python analysis/week3/w3s2_transfer_report.py",
        "```",
    ]
    (DEST / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    data = readall()
    summary = measures(data)
    report(data, summary)
    for s in summary:
        print(
            s["plan"],
            s["retained"],
            s["gained"],
            s["lost"],
            s["cumulative_wins"],
            s["full"],
            round(s["min_mw"], 2),
        )
