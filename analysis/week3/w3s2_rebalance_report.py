"""Recheck matched 120-hour cases, summarize complete panels, and export a trial bid."""

import argparse
import json
from decimal import Decimal
from statistics import fmean

from w3s2_design import export
from w3s2_rebalance import BASE, DEST, FAR, REF, D, candidates, reference, scenarios
from w3s2_results import read_case, write_csv
from w3s2_review import verify

GROUPS = ["mixed", "development", "light", "direct", "near", "donor"]


def get_data(group, f, name, pool):
    if (
        name in ("protected", "original")
        and group not in ("development", "donor")
        and not (name == "original" and group == "mixed")
    ):
        if name == "protected":
            r = reference(group, f)
        else:
            prefix = {"light": "direct_35", "direct": "direct_75", "near": "near_75"}[
                group
            ]
            r = json.loads(
                (FAR / "cases" / f"{prefix}_1_55.75_{f['id']}.json").read_text()
            )
        assert r["team"] == pool[name] and f["teams"][r["donor"] - 1] == r["rival"]
        assert (
            r["field"] == f["id"]
            and r["bill_error"] < 2
            and r["viol"] <= 1e-5
            and r["tie_gap"] < 1e-6
        )
        assert len(r["price"]) == 120
        return {
            "award": r["award"],
            "sites": r["team_awards"],
            "win": r["win"],
            "severe": r["severe"],
            "score_m": r["score_m"],
            "bill_m": r["bill_m"],
        }
    if name == "original":
        folder = D / ("fresh_run" if group == "mixed" else "repair")
        row, status = read_case(folder, "north_1495", BASE, f)
    else:
        row, status = read_case(DEST / group, name, pool[name], f)
    assert status == "ok", (group, name, f["id"], status)
    verify(row)
    return {
        "award": row["award"],
        "sites": row["site_awards"],
        "win": row["first"],
        "severe": row["severe"],
        "score_m": row["score"] / 1e6,
        "bill_m": row["bill"] / 1e6,
    }


def compute(group, pool, final):
    rows = []
    fs = scenarios(group)
    assert fs == json.loads((DEST / group / "fields.json").read_text())
    names = ["protected", final, "cut1047"]
    if group != "donor":
        names.append("original")
    for f in fs:
        base = get_data(group, f, "protected", pool)
        for name in pool:
            if (
                name not in names
                and not (DEST / group / f"{name}__{f['id']}.json").exists()
            ):
                continue
            r = base.copy() if name == "protected" else get_data(group, f, name, pool)
            sites = r.pop("sites")
            assert abs(sum(sites) - r["award"]) < 1e-6
            rows.append(
                dict(
                    panel=group,
                    field=f["id"],
                    family=f["family"],
                    name=name,
                    battery_mw=sum(s[3] for s in pool[name]),
                    full=int(all(x == s[1] for x, s in zip(sites, REF, strict=True))),
                    **r,
                    base_mw=base["award"],
                    delta_mw=r["award"] - base["award"],
                    delta_win=r["win"] - base["win"],
                    delta_score_m=r["score_m"] - base["score_m"],
                    delta_bill_m=r["bill_m"] - base["bill_m"],
                    **{f"mw_{s[0]}": x for x, s in zip(sites, REF, strict=True)},
                )
            )
    return rows


def summarize(panel, name, rows):
    full = [x for x in rows if x["full"] and x["base_mw"] == 1500]
    return {
        "panel": panel,
        "name": name,
        "battery_mw": rows[0]["battery_mw"],
        "n": len(rows),
        "wins": sum(x["win"] for x in rows),
        "severe": sum(x["severe"] for x in rows),
        "full": sum(x["full"] for x in rows),
        "within_1mw": sum(x["award"] >= 1499 for x in rows),
        "full_1041": sum(x["mw_1041"] == 75 for x in rows),
        "mean_mw": fmean(x["award"] for x in rows),
        "minimum_mw": min(x["award"] for x in rows),
        "avg_score_delta_m": fmean(x["delta_score_m"] for x in rows),
        "matched_full": len(full),
        "full_bill_delta_m": fmean(x["delta_bill_m"] for x in full) if full else None,
        "full_score_delta_m": fmean(x["delta_score_m"] for x in full) if full else None,
    }


def run(final):
    pool = {"original": BASE, **candidates()}
    rows = [r for group in GROUPS for r in compute(group, pool, final)]
    write_csv(DEST / "cases.csv", rows)
    summary = []
    for panel in ["all_mixed", *GROUPS]:
        groups = ("development", "mixed") if panel == "all_mixed" else (panel,)
        n = sum(len(scenarios(g)) for g in groups)
        for name in pool:
            rr = [x for x in rows if x["panel"] in groups and x["name"] == name]
            if len(rr) == n:
                summary.append(summarize(panel, name, rr))
    write_csv(DEST / "summary.csv", summary)
    write_csv(
        DEST / "batteries.csv",
        [
            dict(name=name, **{b: p for b, l, g, p in t})
            for name, t in pool.items()
            if any(x["name"] == name for x in rows)
        ],
    )
    assert sum(Decimal(str(s[3])) for s in pool[final]) == 1495
    assert pool[final][7] == ["1041", 75, 0, 76]
    export({"rebalance_1495": pool[final]})
    print(len(rows), "checks passed", final)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("final")
    run(parser.parse_args().final)
