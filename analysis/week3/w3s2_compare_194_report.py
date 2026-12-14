"""Matched 120-hour W3S2 outcomes, with both entries or with a fixed set of nine rivals."""

import json
from collections import Counter
from math import fsum
from statistics import fmean, median

from w3s2_compare_194 import (
    BUSES,
    DEST,
    FIVE,
    FS,
    OURS,
    SOURCE,
    panels,
    result,
    together,
)
from w3s2_compare_194_checks import tests
from w3s2_live_report import FUEL, PACK, RULE, VALUE
from w3s2_results import EPS, write_csv
from w3s2_review import verify


def audit(r, t, f):
    assert r["team"] == t and r["gaps"] == f["gaps"]
    error, _ = verify(r)
    for team, alphas, c, bill, score in zip(
        [t] + f["teams"], r["alphas"], r["awards"], r["bills"], r["scores"], strict=True
    ):
        assert all(0 <= a <= 1 for a in alphas) and sum(s[1] for s in team) == 1500
        awarded, gen, p = [
            fsum(s[k] * a for s, a in zip(team, alphas, strict=True)) for k in (1, 2, 3)
        ]
        assert abs(awarded - c) < 1e-5
        assert (
            abs(
                c * VALUE
                - gen * (FUEL + RULE.generator_capital_cost_per_mw)
                - p * PACK
                - bill
                - score
            )
            < 0.01
        )
    return error


def outcome(r, j, flat=None):
    x = r["scores"]
    gaps = [0] + r["gaps"]
    if flat is not None:
        # Evaluate both focal plans as level in cumulative standings.
        gaps[flat] = 0
    y = [a - g for a, g in zip(x, gaps, strict=True)]

    def rank(v):
        return 1 + sum(vv > v[j] + EPS for vv in v)

    def win(v):
        return int(all(v[j] > vv + EPS for i, vv in enumerate(v) if i != j))

    return {
        "mw": r["awards"][j],
        "full": int(all(a == 1 for a in r["alphas"][j])),
        "score_m": x[j] / 1e6,
        "bill_m": r["bills"][j] / 1e6,
        "round_rank": rank(x),
        "round_win": win(x),
        "cumulative_rank": rank(y),
        "cumulative_win": win(y),
        "severe": int(rank(y) > 3),
    }


def exposure(f, slot):
    # Other bidders' requested new grid demand, before battery redispatch.
    ts = [t for i, t in enumerate(f["teams"], 1) if i != slot]
    loads = [sum(c - g for b, c, g, p in t if b in BUSES) for t in ts]
    return {
        "others_on_five_mw": sum(loads),
        "other_teams_on_five": sum(v > 0 for v in loads),
        "other_grid_mw": sum(c - g for t in ts for b, c, g, p in t),
        "other_storage_mw": sum(p for t in ts for b, c, g, p in t),
    }


def match(f, j, r5, r9):
    a = outcome(r9, 0, j)
    b = outcome(r5, j, j)
    d = a["score_m"] - b["score_m"]
    row = dict(
        scenario=f["id"],
        family=f["family"],
        five_slot=f"R{j}" if j else "Team 07",
        winner="nine" if d > EPS / 1e6 else "five" if d < -EPS / 1e6 else "tie",
        nine_minus_five_m=d,
        **exposure(f, j),
    )
    for k in a:
        row["nine_" + k] = a[k]
        row["five_" + k] = b[k]
    for s, u in zip(FIVE, r5["alphas"][j], strict=True):
        row["five_mw_at_" + s[0]] = s[1] * u
    return row


def stats(mode, subset, rows):
    if not rows:
        return []

    def one(name):
        def values(k):
            return [x[name + "_" + k] for x in rows]

        return {
            "mode": mode,
            "subset": subset,
            "n": len(rows),
            "plan": name,
            "beat_other": sum(x["winner"] == name for x in rows),
            "round_wins": sum(values("round_win")),
            "cumulative_wins": sum(values("cumulative_win")),
            "fourth_or_worse": sum(values("severe")),
            "full": sum(values("full")),
            "zero": sum(x == 0 for x in values("mw")),
            "mean_mw": fmean(values("mw")),
            "median_mw": median(values("mw")),
            "min_mw": min(values("mw")),
            "mean_score_m": fmean(values("score_m")),
            "median_score_m": median(values("score_m")),
            "cumulative_wins_less_two_severe": sum(values("cumulative_win"))
            - 2 * sum(values("severe")),
        }

    return [one("nine"), one("five")]


def report():
    assert json.loads((DEST / "panels.json").read_text()) == [list(x) for x in panels()]
    assert json.loads((DEST / "tests.json").read_text()) == [list(x) for x in tests()]
    live = []
    switch = []
    checks = []
    errors = []
    for f in FS:
        g, j = together(f)
        r = result("both", OURS, g)
        errors.append(audit(r, OURS, g))
        live.append(match(g, j, r, r))
        nine = result("original", OURS, f)
        five = result("switch", FIVE, f)
        errors.extend((audit(nine, OURS, f), audit(five, FIVE, f)))
        switch.append(match(f, 0, five, nine))
    for key, t, f, j in tests():
        r = result(key, t, f)
        errors.append(audit(r, t, f))
        checks.append(match(f, j, r, r))
    checks.insert(0, next(x for x in live if x["scenario"] == SOURCE["id"]))
    summary = []
    for mode, rows in (("together", live), ("switch", switch)):
        write_csv(DEST / (mode + ".csv"), rows)
        for group, subset in (
            ("all", rows),
            ("no_direct_overlap", [x for x in rows if x["others_on_five_mw"] == 0]),
            ("direct_overlap", [x for x in rows if x["others_on_five_mw"] > 0]),
            ("except_194", [x for x in rows if x["scenario"] != SOURCE["id"]]),
            ("capped", rows[:46]),
            ("live", rows[42:]),
        ):
            summary.extend(stats(mode, group, subset))
        print(
            mode,
            "wins by five",
            [
                (v["scenario"], round(-v["nine_minus_five_m"], 3))
                for v in rows
                if v["winner"] == "five"
            ],
        )
        print("source case", rows[26])
        for plan in ("nine", "five"):
            print(plan, Counter(v[plan + "_cumulative_rank"] for v in rows))
    write_csv(DEST / "summary.csv", summary)
    write_csv(DEST / "checks.csv", checks)
    print(
        len(errors),
        "verifications, including original 194 twice, maximum bill error in dollars",
        max(errors),
    )
    for x in summary:
        if x["subset"] == "all":
            print(x)


if __name__ == "__main__":
    report()
