"""W3S2 paired test of low-price sites at 75 MW. Run from the team root."""

import json
from copy import deepcopy
from statistics import fmean

import numpy as np
from w3s2_campaign import OUT, run
from w3s2_grid import WEIGHT
from w3s2_results import read_case, write_csv
from w3s2_review import verify

D = OUT / "diversity"
S = OUT / "low_price_swap"
BASE = json.loads((D / "lead.json").read_text())["north_1495"]
FRESH = json.loads((D / "fresh.json").read_text())
assert BASE[-1] == ["2091", 75, 0, 75.75] and BASE[-2] == ["1041", 75, 0, 55.75]


def bid(bus, p=76, protect=False):
    t = deepcopy(BASE)
    t[-1] = [str(bus), 75, 0, p]
    if protect:
        t[-2][3] = 76
    assert len({r[0] for r in t}) == 9 and sum(r[1] for r in t) == 1500
    return t


def execute(label, bids, fs, workers):
    for f in fs:
        assert min(f["gaps"]) == 0 and len(f["teams"]) == 9
        assert all(0 <= p <= c - g for t in f["teams"] for b, c, g, p in t)
    run(
        "low_price_swap/" + label,
        bids,
        fs,
        workers=workers,
        screen=False,
        strict=False,
        extra_days=[],
        force=False,
        verify_raw=True,
    )


def first():
    execute("first", {f"B{b}": bid(b) for b in [1061, 3022, 3128, 1065]}, FRESH, 5)


def control():
    execute(
        "control",
        {
            "old76": bid(2091),
            "siteonly": bid(1061, 75.75),
            "match": bid(1061, 75),
            "both": bid(1061, 76, True),
        },
        FRESH,
        2,
    )


def crowded():
    fs = []
    for index in (1, 2):
        for block in (75, 300, 500):
            f = deepcopy(FRESH[index])
            f["id"] = f"same_{196 + index}_{block}"
            rival = f["teams"][f["nearest"]]
            b, c, g, p = rival.pop(0)
            assert c == p and g == 0 and c >= block
            if c > block:
                rival.insert(0, [b, c - block, 0, c - block])
            rival.append(["1061", block, 0, block])
            assert sum(t[1] for t in rival) == 1500 == sum(t[3] for t in rival)
            fs.append(f)
    execute(
        "crowd",
        {
            "base": BASE,
            "match": bid(1061, 75),
            "B1061": bid(1061),
            "both": bid(1061, 76, True),
        },
        fs,
        3,
    )


def piece(bus, load, extra=1):
    plan = bid(2091)
    plan[-1][1] = 75 - load
    plan[-1][3] = 75.75 - load
    plan.append([str(bus), load, 0, load + extra])
    assert (
        sum(x[1] for x in plan) == 1500
        and abs(sum(x[3] for x in plan) - 1495 - extra) < 1e-6
    )
    return plan


def split():
    execute(
        "partial",
        {
            "portion": piece(1065, 12),
            "portion_even": piece(1065, 12, 0),
            "small": piece(1061, 10),
        },
        FRESH,
        3,
    )


def records(group):
    root = S / group
    fs = json.loads((root / "fields.json").read_text())
    if group.startswith("crowd"):
        assert fs == json.loads((S / "crowd/fields.json").read_text())
    else:
        assert fs == FRESH
    bids = json.loads((root / "bids.json").read_text())
    out = {name: {} for name in bids}
    if group == "first":
        out["base"] = {}
    for f in fs:
        for name, cases in out.items():
            if name == "base" and group == "first":
                row, status = read_case(D / "fresh_run", "north_1495", BASE, f)
            else:
                row, status = read_case(root, name, bids[name], f)
            if not row:
                raise ValueError((group, name, f["id"], status))
            e, rank = verify(row)
            assert not row["options"]["screen"] and not rank["boundary"]
            assert row["hours"] == 120 and row["options"]["verify_raw"]
            price = np.array(row["price"])
            load = np.array(row["site_awards"])
            costs = np.array(row["site_bills"])
            served = load * WEIGHT.sum()
            newbus = row["team"][-1]
            ix = 7
            assert row["team"][ix][0] == "1041"
            rival_ix = f["nearest"]
            opponent = f["teams"][rival_ix][-1] if group.startswith("crowd") else None
            other = opponent[1] * row["alphas"][1 + rival_ix][-1] if opponent else ""
            nominal = sum(t[3] for t in row["team"])
            cases[f["id"]] = {
                "bid": name,
                "case": f["id"],
                "family": f["family"],
                "battery_mw": nominal,
                "site": newbus[0],
                "site_load": newbus[1],
                "site_power": newbus[3],
                "site_lmp": float(WEIGHT @ price[:, -1] / WEIGHT.sum()),
                "site_paid": costs[-1] / served[-1] if served[-1] > 1.0e-6 else None,
                "site_mw": load[-1],
                "site_bill_m": costs[-1] / 1e6,
                "old1041_lmp": float(WEIGHT @ price[:, ix] / WEIGHT.sum()),
                "old1041_paid": costs[ix] / served[ix] if served[ix] > 1.0e-6 else None,
                "old1041_mw": load[ix],
                "old1041_bill_m": costs[ix] / 1e6,
                "rival1061_mw": other,
                "rival1061_request": opponent[1] if opponent else "",
                "full": int(row["full"]),
                "award": row["award"],
                "bill_m": row["bill"] / 1e6,
                "capex_m": row["cost"] / 1e6,
                "score_m": row["score"] / 1e6,
                "rank": row["rank"],
                "win": row["first"],
                "severe": row["severe"],
                "error_usd": e,
                "losses": " ".join(
                    f"{t[0]} ({t[1] - v:.4f})"
                    for t, v in zip(row["team"], load)
                    if v < t[1] - 0.00001
                ),
            }
    return out


def mean(rows, key):
    v = [r[key] for r in rows if r[key] is not None]
    return fmean(v) if v else None


def report(all_cases, kind):
    base = all_cases["base"]
    output = []
    summary = []
    pairs = []
    for name, rows in all_cases.items():
        assert rows.keys() == base.keys()
        for i, r in rows.items():
            r["bill_saving_m"] = base[i]["bill_m"] - r["bill_m"]
            r["storage_cost_increase_m"] = r["capex_m"] - base[i]["capex_m"]
            r["score_delta_m"] = r["score_m"] - base[i]["score_m"]
            r["award_delta_mw"] = r["award"] - base[i]["award"]
            assert (
                abs(
                    r["score_delta_m"]
                    - (
                        r["award_delta_mw"] * (WEIGHT.sum() * 0.001 - 25)
                        + r["bill_saving_m"]
                        - r["storage_cost_increase_m"]
                    )
                )
                < 1e-6
            )
            output.append(r)
        rr = list(rows.values())
        common = [r for r in rr if r["full"] and base[r["case"]]["full"]]
        summary.append(
            {
                "bid": name,
                "site": rr[0]["site"],
                "site_mw": rr[0]["site_load"],
                "target_battery": rr[0]["site_power"],
                "total_battery": rr[0]["battery_mw"],
                "n": len(rr),
                "wins": sum(r["win"] for r in rr),
                "severe": sum(r["severe"] for r in rr),
                "full": sum(r["full"] for r in rr),
                "mean_award": mean(rr, "award"),
                "worst_award": min(r["award"] for r in rr),
                "mean_score_m": mean(rr, "score_m"),
                "mean_delta_m": mean(rr, "score_delta_m"),
                "better_scores": sum(r["score_delta_m"] > 0.00000001 for r in rr),
                "matched_full": len(common),
                "full_bill_saving_m": mean(common, "bill_saving_m"),
                "full_score_delta_m": mean(common, "score_delta_m"),
                "full_site_paid": mean(common, "site_paid"),
                "full_1041_paid": mean(common, "old1041_paid"),
                "mean_paid_site": mean(rr, "site_paid"),
                "mean_paid_1041": mean(rr, "old1041_paid"),
                "mean_target_mw": mean(rr, "site_mw"),
                "mean_1041_mw": mean(rr, "old1041_mw"),
            }
        )
    for k, a in all_cases.items():
        for l, b in all_cases.items():
            if k == l:
                continue
            full = [i for i in a if a[i]["full"] and b[i]["full"]]

            def change(key, ids, a=a, b=b):
                return fmean(b[i][key] - a[i][key] for i in ids) if ids else None

            pairs.append(
                {
                    "reference": k,
                    "alternative": l,
                    "shared_full": len(full),
                    "full_bill_change_m": change("bill_m", full),
                    "full_score_change_m": change("score_m", full),
                    "mean_award_change": change("award", a),
                    "mean_score_change_m": change("score_m", a),
                    "mean_target_change": change("site_mw", a),
                    "mean_old_change": change("old1041_mw", a),
                    "extra_wins": sum(b[i]["win"] - a[i]["win"] for i in a),
                    "full_1041_price_change": change("old1041_paid", full),
                    "full_site_price_change": change("site_paid", full),
                }
            )
    for nm, arr in [("cases", output), ("summary", summary), ("pairs", pairs)]:
        write_csv(S / f"{kind}_{nm}.csv", arr)
    print(
        kind,
        len(output),
        "verified, max discrepancy",
        max(r["error_usd"] for r in output),
    )
    print(
        "layout, wins, full, mean MW, delta $M, # higher scores, common full count, common full delta $M, paid target, paid 1041"
    )
    for r in summary:
        print(
            *[
                round(r[k], 3) if isinstance(r[k], float) else r[k]
                for k in [
                    "bid",
                    "wins",
                    "full",
                    "mean_award",
                    "mean_delta_m",
                    "better_scores",
                    "matched_full",
                    "full_score_delta_m",
                    "mean_paid_site",
                    "mean_paid_1041",
                ]
            ]
        )


def summaries():
    report(
        {
            **records("first"),
            **records("control"),
            **records("partial"),
            **records("reference"),
        },
        "mixed",
    )
    report({**records("crowd"), **records("crowd_ref")}, "meeting")


def protect_only():
    ref = {"protected_original": bid(2091, 76, True)}
    execute("crowd_ref", ref, json.loads((S / "crowd/fields.json").read_text()), 2)
    execute("reference", ref, FRESH, 2)


if __name__ == "__main__":
    import sys

    if "--run" in sys.argv:
        first()
        control()
        crowded()
        split()
        protect_only()
    summaries()
    from pathlib import Path

    from w3s2_grid import read

    data = {
        kind: {f: read(S / f"{kind}_{f}.csv") for f in ["cases", "summary"]}
        for kind in ("mixed", "meeting")
    }
    html = Path(__file__).with_suffix(".html").read_text()
    (S / "compare.html").write_text(
        html.replace("__DATA__", json.dumps(data, separators=(",", ":")))
    )
