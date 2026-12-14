"""Reconcile individual allocations and summarize the copy and corridor comparisons."""

import json
from collections import defaultdict
from statistics import fmean, median

import numpy as np
from w3s2_battery_effect_report import checked
from w3s2_compare_194_report import audit
from w3s2_copy1505 import (
    BY_ID,
    CAPPED,
    DATA,
    DEST,
    OURS,
    cases,
    field,
    read_case,
)
from w3s2_copy1505_group import CHECK
from w3s2_copy1505_spread import cases as other
from w3s2_results import write_csv


def get(j, prefer=False):
    name, t, f, *_ = j
    standard, status = read_case(DATA, name, t, f)
    grouped, state = read_case(CHECK, name, t, f)
    if status != "ok" and state != "ok":
        raise ValueError((name, f["id"], status, state))
    g = bool(state == "ok" and (prefer or status != "ok"))
    r = grouped if g else standard
    assert r["options"]["strict"] == j[-1]["strict"]
    audit(r, OURS, f)
    return r, g


def one(r, f, label, grouped=False):
    assert r["hours"] == 120 and r["options"]["verify_raw"]
    teams = [OURS] + f["teams"]
    exact = [i for i, t in enumerate(teams) if t == OURS]
    n = len(exact) - 1
    symmetric = bool(n > 0 and r["options"]["strict"])
    shares = np.array([r["alphas"][j] for j in (exact if symmetric else [0])])
    awards = shares * np.array([s[1] for s in OURS])
    sites = awards.mean(axis=0)
    mw = sites.sum()
    assert abs(mw - fmean(r["awards"][j] for j in (exact if symmetric else [0]))) < 1e-5
    copies = np.ptp(awards.sum(axis=1))
    if symmetric:
        assert copies < 0.2, (r["field"], copies)
    out = {
        "group": label,
        "scenario": f["id"],
        "family": f["family"],
        "copies": n,
        "method": "equal fractions" if grouped and n else "separate fractions",
        "mw": float(mw),
        "shortfall": float(1500 - mw),
        "pct": float(mw / 15),
        "full": int(mw >= 1500 - 1e-6),
        "individual_raw_mw": r["award"],
        "copy_spread_mw": float(copies),
        "score_b": r["score"] / 1e9,
        "class_mw": sum(r["awards"]),
        "bill_m": r["bill"] / 1e6,
        "rivals_on_our_buses": sum(
            c - g for t in f["teams"] for b, c, g, p in t if b in {s[0] for s in OURS}
        ),
    }
    for (b, c, _, _), v in zip(OURS, sites, strict=True):
        out["mw_" + b] = float(v)
        out["cut_" + b] = float(c - v)
    return out


def base(i, cap=False):
    f = BY_ID[i]
    r = checked("eight", "direct" if cap else "1505", f)
    if cap:
        f = field(i, 1, "cap")
        assert f["teams"][f["nearest"]] == CAPPED
    audit(r, OURS, f)
    return one(r, f, "cap1" if cap else "base")


def row(j, label=None, prefer=False):
    r, g = get(j, prefer)
    return one(r, j[2], label or j[0], g)


def stats(label, rows):
    lo = min(rows, key=lambda v: v["mw"])
    hi = max(rows, key=lambda v: v["mw"])
    values = [r["mw"] for r in rows]
    return {
        "group": label,
        "n": len(values),
        "min": min(values),
        "p10": float(np.quantile(values, 0.10)),
        "median": median(values),
        "mean": fmean(values),
        "max": max(values),
        "full": sum(r["full"] for r in rows),
        "under_1200": sum(v < 1200 - 1e-5 for v in values),
        "worst": lo["scenario"],
        "largest_cut_bus": max(OURS, key=lambda s: lo["cut_" + s[0]])[0],
        "best": hi["scenario"],
        "min_score_b": min(r["score_b"] for r in rows),
        "spread": max(r["copy_spread_mw"] for r in rows),
    }


def collect():
    groups = defaultdict(list)

    def add(label, rows):
        groups[label] = list(rows)

    add("base", [base(i) for i in BY_ID])
    add("cap1", [base(i, True) for i in BY_ID])
    for n in [1, 2]:
        label = "copy" + str(n)
        add(label, [row(j) for j in cases(label)])
    for label in ["near", "nearcap", "equal", "partial", "spread", "spread1"]:
        add(label, [row(j) for j in other(label)])
    ladder = []
    for j in cases("mirror"):
        r = row(j, prefer=True)
        ladder.append(r)
        if r["copies"] >= 3:
            groups[r["group"]].append(r)
    alone = [row(j, prefer=True) for j in cases("alone")]
    write_csv(DEST / "copies_only.csv", alone)
    write_csv(DEST / "copy_ladder.csv", ladder)
    write_csv(DEST / "allocations.csv", [r for rs in groups.values() for r in rs])
    sums = {g: stats(g, v) for g, v in groups.items()}
    write_csv(DEST / "summary.csv", list(sums.values()))
    return groups, sums, ladder, alone


def verify_grouped():
    checks = []
    for category in ["mirror", "alone"]:
        for j in cases(category):
            r, used = get(j, True)
            if not used:
                continue
            prev, status = read_case(DATA, *j[:3])
            gap = None
            if status == "ok":
                alt = one(prev, j[2], j[0])
                gap = r["award"] - alt["mw"]
                assert abs(gap) < 0.2, (j[0], j[2]["id"], gap)
            checks.append(
                {
                    "case": j[0],
                    "scenario": j[2]["id"],
                    "original": status,
                    "grouped_mw": r["award"],
                    "change_mw": gap,
                }
            )
    write_csv(DEST / "symmetry_check.csv", checks)
    return checks


def configs():
    emitted = []
    for name in ("copy1", "copy2", "mirror", "alone"):
        for j in cases(name):
            emitted.append({"test": j[0], "inputs": j[2]})
    for name in ("near", "nearcap", "equal", "partial", "spread", "spread1"):
        for j in other(name):
            emitted.append({"test": j[0], "inputs": j[2]})
    (DEST / "cases.json").write_text(json.dumps(emitted))
    write_csv(
        DEST / "fixed_layout.csv",
        [
            {"bus": b, "load_mw": c, "battery_mw": p, "storage_mwh": 4 * p}
            for b, c, g, p in OURS
        ],
    )


def extras(groups):
    rotating = []
    for j in [*cases("positions"), *list(cases("copy1"))[:4]]:
        v = row(j, prefer=True)
        v["slot"] = j[2]["teams"].index(OURS) + 1
        rotating.append(v)
    assert len({(v["slot"], v["scenario"]) for v in rotating}) == 36
    write_csv(DEST / "positions.csv", rotating)
    pooled = []
    for j in other("pooled"):
        r, _ = get(j, True)
        n = int(j[0][-1])
        ref = next(v for v in groups[f"copy{n}"] if v["scenario"] == j[2]["id"])
        pooled.append(
            {
                "group": "pool" + str(n),
                "scenario": r["field"],
                "copies": n,
                "site_limits": ref["mw"],
                "team_bus_limits": r["award"],
                "change_mw": r["award"] - ref["mw"],
            }
        )
    write_csv(DEST / "carryover_check.csv", pooled)
    return rotating, pooled


def report():
    groups, sums, ladder, alone = collect()
    checked_both = verify_grouped()
    configs()
    rotated, pooled = extras(groups)
    names = {
        "base": "Original rival bids",
        "cap1": "Same eight loads, 1,500 MW storage",
        "copy1": "One exact copy",
        "copy2": "Two exact copies",
        "near": "One rival at eight substitute buses",
        "nearcap": "Substitute buses, 1,500 MW storage",
        "partial": "Four original and four substitute buses",
        "equal": "Same eight buses, equal split",
        "spread": "Nine diversified rivals",
        "spread1": "One exact copy and eight diversified rivals",
    }

    def table(k):
        v = sums[k]
        return f"| {names[k]} | {v['n']} | {v['min']:,.1f} | {v['median']:,.1f} | {v['max']:,.1f} | {v['full']} |"

    def low(k):
        return min(groups[k], key=lambda r: r["mw"])

    def cuts(v):
        return ", ".join(
            f"{b} (−{v['cut_' + b]:.2f})" for b, *_ in OURS if v["cut_" + b] > 0.005
        )

    cl = sums["copy1"]
    same = low("copy1")
    separate = low("spread1")
    paired = next(v for v in groups["spread"] if v["scenario"] == separate["scenario"])
    small = min(rotated, key=lambda v: v["mw"])
    overall = min(
        [*rotated, *alone, *[v for series in groups.values() for v in series]],
        key=lambda r: r["mw"],
    )
    single = [r for r in pooled if r["copies"] == 1]
    changes = [r for r in checked_both if r["change_mw"] is not None]
    header = [
        "| Rival pattern | Cases | Min MW | Median MW | Max MW | Full awards |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    lines = [
        "# W3S2 • Original eight sites with 1,505 MW of storage",
        "",
        f"With one exact copy in the original 46 lineups, the lowest allocation was **{cl['min']:,.1f} MW**. The median was {cl['median']:,.1f} MW. With one exact copy and eight other teams spreading their load across different parts of the grid, the lowest was **{separate['mw']:,.1f} MW** in a separate set of 12 tests.",
        "",
        f"The lowest award in the site-limited tests was {overall['mw']:,.1f} MW when all nine rivals copied the bid. These are observed lows in hypothetical lineups. We have no guaranteed floor over arbitrary rival bids. We kept the [original request](fixed_layout.csv) fixed, including 500 MW at 7079 and 300 MW at 2113. Every test retains the W3S1 assets and covers 120 hours. No submission changed.",
        "",
        "## Original 46 lineups",
        "",
        "Each case has nine other teams. The first copy replaces the modeled closest rival. The second replaces the next closest by starting score. Other teams keep their original bids, and allocation and battery dispatch are solved again. The extra-battery stress lineup is excluded as in the previous analysis.",
        "",
        *header,
        *[table(k) for k in ["base", "cap1", "copy1", "copy2", "near"]],
        "",
        f"The largest one-copy shortfall was in {same['scenario']}. We lost {1500 - same['mw']:,.1f} MW. Site cuts were {cuts(same)}. The two-copy low occurred in {low('copy2')['scenario']} with cuts at {cuts(low('copy2'))}.",
        "",
        f"Rotating which of nine original teams was replaced in the four custom lineups gave a one-copy minimum of {small['mw']:,.1f} MW in {small['scenario']} when replacing R{small['slot']}. This check contains 36 placements including the four original placements. See [rotation details](positions.csv).",
        "",
        "## Similar bids and different corridors",
        "",
        *header,
        *[table(k) for k in ["nearcap", "partial", "equal", "spread", "spread1"]],
        "",
        "The first three rows use the returning, low-price, high-capacity and diversified lineups. Equal split requests 187.5 MW at each original bus with 188.125 MW of storage. The alternate sites use the original MW shares. The partial copy keeps 6076, 7390, 1041 and 2113. [Alternate buses](alternative_buses.csv) have the closest available responses on 19 monitored line directions within each area, after screening for sufficient individual peak headroom. A similar response on those lines can still produce different allocations elsewhere in the network.",
        "",
        "The last two rows use 12 additional lineups generated with seed 51032 and successive offsets. Rivals each split 1,500 MW across 3–10 buses. They favor different combinations of price and hosting capacity. Their storage ratios are 75–100%, apart from the exact copy when present. Each lineup initially uses distinct rival buses, none of ours. Within each bid and against our sites, signatures must differ by at least 3 MW on at least one of the 19 line directions for a 150 MW withdrawal. This screen does not guarantee independent paths. In the second version, R1 is replaced with our bid. [Diversified bids](spread_bids.json)",
        "",
        f"The lowest diversified result with a copy was {separate['scenario']}. Our site cuts were {cuts(separate)}. The same lineup before the replacement awarded us {paired['mw']:,.1f} MW, a difference of {paired['mw'] - separate['mw']:,.1f} MW. With no copy the minimum was {low('spread')['mw']:,.1f} MW in {low('spread')['scenario']}. Its cuts were {cuts(low('spread'))}.",
        "",
        "## How many teams copy us?",
        "",
        "We successively replaced rivals in the four custom lineups, starting with the closest by prior score. The last column isolates the effect of copies by making all other new bidders self-powered. The most constrained lineup can change as we replace an existing competitor.",
        "",
        "| Rival copies | Minimum across custom lineups (MW) | Maximum (MW) | Only copies add grid load (MW) |",
        "|---:|---:|---:|---:|",
    ]
    for n in range(1, 10):
        mws = [r["mw"] for r in ladder if r["copies"] == n]
        lines.append(
            f"| {n} | {min(mws):,.1f} | {max(mws):,.1f} | {alone[n - 1]['mw']:,.1f} |"
        )
    lines += [
        "",
        "## Verification",
        "",
        f"Identical site requests face the same limits under separate site discharge caps. The allocation tie-break penalizes unequal cuts, so identical sites have equal optimal fractions. We report the mean across identical bids to suppress small numerical differences. We also solved identical bids with shared fractions and replayed dispatch separately for every team. For {len(changes)} overlapping checks the maximum difference was {max(abs(r['change_mw']) for r in changes):.4f} MW. This also resolves numerical issues in the independent runs. [Symmetry checks](symmetry_check.csv)",
        "",
        f"The project guidance uses discharge limits by site. A separate implementation pools load by team and bus across submissions. We rechecked the {len(single)} one-copy cases with potential overlap. The largest change in our award was {max(abs(r['change_mw']) for r in single):.3f} MW. The pooled implementation can treat identical rivals differently if their earlier assets differ. [Carryover checks](carryover_check.csv)",
        "",
        "[Summary](summary.csv) · [Site awards](allocations.csv) · [Number of copies](copy_ladder.csv) · [Isolated effects](copies_only.csv) · [Modeled bids](cases.json)",
        "",
        "### Reproduce from the team repository",
        "",
        "Use the previous W3S2 inputs, archived baseline results and solver environment. The grouped pass fills any incomplete identical-bid cases.",
        "",
        "```sh",
        "export PYTHONPATH=analysis/week3:ercot-connection-game/src",
        ".venv/bin/python analysis/week3/w3s2_copy1505.py mirror alone copy1 copy2 --workers 5",
        ".venv/bin/python analysis/week3/w3s2_copy1505_group.py missing mirror alone positions pool",
        ".venv/bin/python analysis/week3/w3s2_copy1505_spread.py spread spread1 nearcap partial equal near --workers 4",
        "W3S2_RETRY=2 .venv/bin/python analysis/week3/w3s2_copy1505_group.py near_retry --workers 2",
        ".venv/bin/python analysis/week3/w3s2_copy1505_report.py",
        "```",
    ]
    (DEST / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
