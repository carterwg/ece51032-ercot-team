"""Summarize existing campaign files, without dispatching. Usage: w3s2_results.py r1 r2"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import fmean

OUT = Path(__file__).resolve().parents[2] / "runs/w3s2"
EPS = 0.01  # campaign numerical convention, not an instructor tie rule
POINTS = (8, 7, 5, 4, 3, 3, 2, 2, 1, 1)


def variants(f):
    """Reprice prior standings only. Keep every physical and financial result fixed."""
    g = list(f["gaps"])
    nearest = f["nearest"]
    assert len(g) == 9 and g[nearest] == min(g) == 0
    yield "baseline", g
    yield "w3s2_only", [0] * 9
    for j in range(9):
        d = g.copy()
        d[j], d[nearest] = d[nearest], d[j]
        yield f"nearest_{j + 1}", d
    for lead in (100_000, 500_000, 1_000_000):
        yield f"lead_{lead}", [max(x, lead) for x in g]
    order = sorted(range(9), key=lambda j: (g[j], j != nearest))
    for k in (2, 3, 4):
        d = g.copy()
        for j, gap in zip(
            order[:4], [0, min(g[order[1]], 100e6), *{2: [2e9, 5e9], 3: [250e6, 5e9], 4: [250e6, 750e6]}[k]]
        ):
            d[j] = gap
        yield f"close_{k}", d


def ranking(scores, gaps):
    m = [scores[0] - s + d for s, d in zip(scores[1:], gaps, strict=True)]
    lo = 1 + sum(x < -EPS for x in m)
    hi = lo + sum(abs(x) <= EPS for x in m)
    return dict(
        margin=min(m),
        leader_rival=m.index(min(m)) + 1,
        rank_best=lo,
        rank_worst=hi,
        win=int(hi == 1),
        tied_first=int(lo == 1 < hi),
        severe=int(lo > 3),
        boundary=int(lo <= 3 < hi),
        points_lost=8 - POINTS[hi - 1],
        **{f"margin_{j + 1}": v for j, v in enumerate(m)},
    )


def read_case(folder, name, team, f):
    path = folder / f"{name}__{f['id']}.json"
    if not path.exists():
        return None, "missing"
    row = json.loads(path.read_text())
    digest = hashlib.sha256(json.dumps(f, sort_keys=True).encode()).hexdigest()
    if (row["field_sha"], row["team"], row["name"]) != (digest, team, name):
        return None, "input mismatch"
    if "error" in row:
        return None, row["error"].strip().splitlines()[-1]
    return row, "ok"


def stats(rows, n):
    k = len(rows)
    missing = n - k
    a = {key: sum(r[key] for r in rows) for key in ("win", "tied_first", "severe", "boundary", "full")}
    q = a["win"] - 2 * a["severe"]
    a.update(
        n=n,
        solved=k,
        unresolved=missing,
        J=q / k if k else None,
        J_lo=(q - 2 * (missing + a["boundary"])) / n,
        J_hi=(q + missing) / n,
        win_lo=a["win"] / n,
        win_hi=(a["win"] + missing) / n,
        full_lo=a["full"] / n,
        full_hi=(a["full"] + missing) / n,
    )
    if k:
        tail = math.ceil(k / 10)
        a.update(
            worst_margin=min(r["margin"] for r in rows),
            tail_margin=fmean(sorted(r["margin"] for r in rows)[:tail]),
            tail_rank_loss=fmean(sorted(r["points_lost"] for r in rows)[-tail:]),
            max_cut=max(r["cut"] for r in rows),
            mean_full_cost=fmean(r["cost"] + r["bill"] for r in rows if r["full"]) if a["full"] else None,
        )
        for key in ("award", "battery", "gen", "cost", "bill", "score", "margin"):
            a["mean_" + key] = fmean(r[key] for r in rows)
    return a


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def summarize(folder):
    bids = json.loads((folder / "bids.json").read_text())
    fields = json.loads((folder / "fields.json").read_text())
    sections = defaultdict(list)
    for f in fields:
        label = (
            "stress"
            if "stress" in f["family"] or "stress" in f["id"]
            else "holdout"
            if "holdout" in f["id"]
            else "development"
        )
        sections[label].append(f)
    cases, summary, sensitivity = [], [], []
    lines = [
        f"# W3S2 results for {folder.name}",
        "",
        "Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. "
        "An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. "
        "The interval covers missing cases and possible third-place tie outcomes. "
        "Score differences within $0.01 count as numerical ties. A tie for first earns zero.",
        "",
    ]
    for panel, fs in sections.items():
        n = len(fs)
        common = {f["id"] for f in fs}
        hours = set()
        data = {}
        for name, team in bids.items():
            for f in fs:
                result, status = read_case(folder, name, team, f)
                data[name, f["id"]] = result, status
                if result:
                    hours.add(result["hours"])
                else:
                    common.discard(f["id"])
        if len(hours) > 1:
            raise ValueError(f"Cannot combine screen and full results in {panel}")
        h = next(iter(hours), 0)
        table = []
        for name in bids:
            label = dict(panel=panel, bid=name, hours=h)
            groups = defaultdict(list)
            for f in fs:
                r, status = data[name, f["id"]]
                head = dict(
                    **label,
                    field=f["id"],
                    family=f["family"],
                    status=status,
                    paired=int(f["id"] in common),
                    closest=f["nearest"] + 1,
                )
                for key, gaps in variants(f):
                    rows = groups[key]
                    if not r:
                        continue
                    row = {k: r[k] for k in ("award", "full", "battery", "gen", "score", "bill", "cost")}
                    row.update(field=f["id"], cut=max(0, 1500 - r["award"]), **ranking(r["scores"], gaps))
                    rows.append(row)
                    if key == "baseline":
                        cases.append(
                            {
                                **head,
                                **row,
                                "site_capital": r["award"] * 25e6,
                                "battery_capital": r["battery"] * 1.4e6,
                                "generator_capital": r["gen"] * 2e6,
                                "fuel": r["cost"] - r["battery"] * 1.4e6 - r["gen"] * 2e6,
                                "class_award": r["class_award"],
                                "class_grid": r["class_grid"],
                                "max_viol": r["max_viol"],
                                "seconds": r["seconds"],
                            }
                        )
                if not r:
                    cases.append(head)
            for key, rows in groups.items():
                matched = [r for r in rows if r["field"] in common]
                pair = stats(matched, len(common)) if common else {}
                item = dict(
                    **label,
                    **stats(rows, n),
                    paired_n=len(common),
                    paired_J=pair.get("J"),
                    paired_wins=pair.get("win"),
                    paired_severe=pair.get("severe"),
                    paired_full=pair.get("full"),
                )
                sensitivity.append(dict(assumption=key, **item))
                if key == "baseline":
                    table.append(item)
        table.sort(
            key=lambda r: (
                r["paired_J"] if common else r["J_lo"],
                r["paired_wins"] or 0,
                -r.get("tail_rank_loss", 8),
                -(r.get("mean_full_cost") or math.inf),
            ),
            reverse=True,
        )
        summary.extend(table)
        tag = "120 hours" if h == 120 else f"{h} hours, screening only"
        lines += [
            f"## {panel.capitalize()} · {tag}",
            "",
            f"{n} scenarios planned. {len(common)} resolved for every bid. "
            "Order uses J on that common subset when available. Counts below cover all solved cases per bid. "
            "Stress tests are diagnostic.",
            "",
            "| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for a in table:

            def fmt(k, scale=1):
                return "—" if a.get(k) is None else f"{a[k] / scale:.3f}"

            lines.append(
                f"| {a['bid']} | {a['solved']}/{n} | {a['win']} | {a['tied_first']} | "
                f"{a['severe']} | {a['full']} | {fmt('max_cut')} | {fmt('paired_J')} | "
                f"{fmt('J_lo')} to {fmt('J_hi')} | {fmt('mean_bill', 1e6)} | "
                f"{fmt('mean_cost', 1e6)} | {fmt('tail_margin', 1e6)} |"
            )
        if panel != "stress" and h == 120:
            hits = [a["bid"] for a in table if a["win_lo"] >= 0.95 and a["full_lo"] == 1]
            lines += [
                "",
                "Confirmed 95% outright wins and 100% full awards in this set: "
                + (", ".join(hits) or "none")
                + ".",
            ]
        lines += [""]
    lines += [
        "[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)",
        "",
        "Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. "
        "Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. "
        "Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. "
        "These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. "
        "Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.",
    ]
    for stem, rows in [("cases", cases), ("summary", summary), ("sensitivity", sensitivity)]:
        write_csv(folder / (stem + ".csv"), rows)
    (folder / "summary.md").write_text("\n".join(lines) + "\n")
    print(folder / "summary.md")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("groups", nargs="+")
    args = cli.parse_args()
    for group in args.groups:
        summarize(OUT / group)
