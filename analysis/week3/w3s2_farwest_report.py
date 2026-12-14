"""Compare matched 1041 scenarios and isolate the effect of rival load."""

import argparse
import json
from statistics import fmean, median

import numpy as np
from w3s2_farwest import FRESH, LEVELS, OUT, WEIGHT, D, W, make_teams
from w3s2_results import write_csv


def summarize(group, reference):
    def mean(col):
        return fmean(r[col] for r in group if r[col] is not None)

    def delta(col):
        return fmean(r[col] - reference[r["field"]][col] for r in group)

    def full(r):
        return r["site"] >= 74.99999

    def ok(r):
        return full(reference[r["field"]])

    full_rows = [r for r in group if full(r)]
    matched = [r for r in full_rows if ok(r)]
    fields = [r["field"] for r in group]
    assert len(fields) == len(set(fields))
    price = [r["lmp"] for r in group]
    sites = [r["site"] for r in group]
    return {
        **{k: group[0][k] for k in ("profile", "mw", "ratio", "power")},
        "n": len(group),
        "rival_awarded": mean("rival_mw"),
        "rival_full": sum(r["rival_mw"] >= r["mw"] - 1e-5 for r in group),
        "lmp": mean("lmp"),
        "delta_lmp": delta("lmp"),
        "median_lmp": median(price),
        "min_lmp": min(price),
        "max_lmp": max(price),
        "paid": mean("paid") if any(v > 1e-5 for v in sites) else None,
        "peak": mean("peak"),
        "peak_min": min(r["peak"] for r in group),
        "peak_max": max(r["peak"] for r in group),
        "site_mw": mean("site"),
        "delta_mw": delta("site"),
        "min_site": min(sites),
        "max_site": max(sites),
        "baseline_full": sum(ok(r) for r in group),
        "full": len(full_rows),
        "new_cuts": sum(ok(r) and not full(r) for r in group),
        "worse_award": sum(
            r["site"] < reference[r["field"]]["site"] - 0.001 for r in group
        ),
        "zero": sum(v <= 1e-5 for v in sites),
        "matched_full": len(matched),
        "matched_lmp": fmean(r["lmp"] for r in matched) if matched else None,
        "matched_delta": fmean(r["lmp"] - reference[r["field"]]["lmp"] for r in matched)
        if matched
        else None,
        "full_le_13": sum(r["lmp"] <= 13 for r in full_rows),
        "full_le_15": sum(r["lmp"] <= 15 for r in full_rows),
        "full_le_19": sum(r["lmp"] <= 19 for r in full_rows),
        "export_share": mean("export_share"),
        "team_award": mean("award"),
        "team_full": sum(r["award"] > 1499.99999 for r in group),
        "wins": sum(r["win"] for r in group),
        "severe": sum(r["severe"] for r in group),
        "score_m": mean("score_m"),
        "delta_score_m": delta("score_m"),
        "total_bill_m": mean("bill_m"),
    }


def analyze(partial):
    data = {}
    refs = {}
    raw = []
    cases = []
    for path in sorted((OUT / "cases").glob("*.json")):
        r = json.loads(path.read_text())
        key = (r["profile"], r["mw"], r["ratio"], r["power"])
        data.setdefault(key, []).append(r)
        if key == ("direct", 0, 1, 55.75):
            refs[r["field"]] = r
        raw.append(r)
    assert len(refs) == 14
    stored = {
        f["id"]: json.loads(
            (D / "fresh_run" / ("north_1495__" + f["id"] + ".json")).read_text()
        )
        for f in FRESH
    }
    fields = {f["id"]: f for f in FRESH}
    for r in raw:
        b = refs[r["field"]]
        old = stored[r["field"]]
        assert abs(b["lmp"] - W @ np.array(old["price"])[:, 7]) < 1e-5
        assert abs(b["site"] - old["site_awards"][7]) < 1e-5
        assert r["donor"] == b["donor"]
        teams, j = make_teams(
            fields[r["field"]], old, r["profile"], r["mw"], r["ratio"], r["power"]
        )
        assert (
            r["rival"] == teams[j] and r["team"] == teams[0] and r["team"][7][1] == 75
        )
        assert r["rival_mw"] <= r["mw"] + 1e-5 and r["site"] <= 75.00001
        assert r["viol"] < 1.00001e-5 and r["tie_gap"] < 1e-6 and r["bill_error"] < 2
        assert abs(np.mean(r["purchase"]) - r["site"]) < 1e-5
        if r["site"] > 1e-5:
            paid = (
                WEIGHT
                @ (np.array(r["price"]) * r["purchase"])
                / (r["site"] * WEIGHT.sum())
            )
            assert abs(paid - r["paid"]) < 0.001
        cases.append(
            {
                **{k: v for k, v in r.items() if not isinstance(v, (list, dict))},
                "delta_lmp": r["lmp"] - b["lmp"],
                "delta_mw": r["site"] - b["site"],
                "delta_score_m": r["score_m"] - b["score_m"],
            }
        )
    expect = {
        (p, m, 1, 55.75): (7 if p in ("1061", "1025") else 14)
        for p, vals in LEVELS.items()
        for m in vals
    }
    expect.update(
        {
            ("direct", m, a, b): 14
            for m, a, b in (
                (75, 1, 76),
                (75, 1, 75),
                (75, 0.75, 55.75),
                (35, 1, 76),
                (0, 1, 76),
            )
        }
    )
    expect["near", 75, 1, 76] = 14
    summary = []
    print(
        "profile / rival MW / ratio / own power / n / rival served / LMP / our MW / full / new cuts / zero / full-price / full<=15 / peak / wins / loss vs base ($M)"
    )
    for key, n in expect.items():
        g = data.get(key, [])
        if not g and partial:
            continue
        if not partial:
            assert len(g) == n, (key, len(g))
        r = summarize(g, refs)
        summary.append(r)
        print(
            *key,
            *[
                round(r[col], 2) if r[col] is not None else "-"
                for col in (
                    "n",
                    "rival_awarded",
                    "lmp",
                    "site_mw",
                    "full",
                    "new_cuts",
                    "zero",
                    "matched_lmp",
                    "full_le_15",
                    "peak",
                    "wins",
                    "delta_score_m",
                )
            ],
        )
    if not partial:
        assert len(cases) == sum(expect.values()) and len(data) == len(expect)
        write_csv(OUT / "summary.csv", summary)
        write_csv(OUT / "paired.csv", cases)
        print(
            len(cases),
            "cases checked. Max bill difference in dollars",
            max(r["bill_error"] for r in raw),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--partial", action="store_true")
    analyze(cli.parse_args().partial)
