"""Summarize the W3S2 West rival demand experiments and check the matched cases."""

import argparse
import json

import numpy as np
from w3s2_results import write_csv
from w3s2_west import BUSES, FRESH, LOC, SIZES, WATCH, W


def stats(label, mw, rows):
    price = np.array([r["price"] for r in rows])
    weighted = np.einsum("thb,h->tb", price, W)
    whole = weighted[:, :7]
    mean = whole.mean(axis=1)
    peak = price[:, 109, :7]
    a = np.array([r["award"] for r in rows])
    dual = np.array([r["dual"] for r in rows])
    flow = np.array([r["flow"] for r in rows])
    assert abs(flow[:, :, 0]).max() <= 73.80002
    assert abs(flow[:, :, 1]).max() <= 88.20002
    assert (flow[:, :, 0][dual[:, :, 0] < -1e-6] > 73.7999).all()
    assert (flow[:, :, 0][dual[:, :, 0] > 1e-6] < -73.7999).all()
    assert (flow[:, :, 1][dual[:, :, 1] < -1e-6] > 88.1999).all()
    persistent = (dual[:, :, 1] < -1e-6).all(axis=1)
    data = {
        "profile": label,
        "mw": mw,
        "n": len(rows),
        "awarded_min": a.min(),
        "awarded_mean": a.mean(),
        "awarded_max": a.max(),
        "full": int(np.sum(a > mw - 1e-5)) if mw else "",
        "team_full": sum(r["ours"] >= 1499.99999 for r in rows),
        "mean_lmp": mean.mean(),
        "field_min": mean.min(),
        "field_max": mean.max(),
        "min_lmp": whole.min(),
        "p05_lmp": np.percentile(whole, 5),
        "p95_lmp": np.percentile(whole, 95),
        "max_lmp": whole.max(),
        "at_most_13": int(sum(mean <= 13)),
        "at_most_15": int(sum(mean <= 15)),
        "at_most_19": int(sum(mean <= 19)),
        "at_most_20": int(sum(mean <= 20)),
        "min_peak": peak.min(),
        "mean_peak": peak.mean(),
        "max_peak": peak.max(),
        "mean_1041": weighted[:, WATCH.index("1041")].mean(),
        "mean_2091": weighted[:, WATCH.index("2091")].mean(),
        "min_hour": price[:, :, :7].min(),
        "max_hour": price[:, :, :7].max(),
        "export_share": ((dual[:, :, 0] < -1e-6) @ W).mean(),
        "import_share": ((dual[:, :, 0] > 1e-6) @ W).mean(),
        "line_3015_3128_share": ((abs(dual[:, :, 1]) > 1e-6) @ W).mean(),
        "peak_line_3015_3128": int((abs(dual[:, 109, 1]) > 1e-6).sum()),
        "persistent_import_cases": int(persistent.sum()),
        "persistent_min": whole[persistent].min() if persistent.any() else "",
        "persistent_max": whole[persistent].max() if persistent.any() else "",
        "paid": sum(W @ np.array(r["cost"]) for r in rows)
        / sum(W @ np.array(r["draw"]) for r in rows)
        if a.sum() > 0
        else "",
        **{f"lmp_{b}": whole[:, i].mean() for i, b in enumerate(BUSES)},
    }
    print(
        label,
        mw,
        len(rows),
        *(
            round(float(data[k]), 2) if data[k] != "" else "-"
            for k in (
                "awarded_min",
                "awarded_mean",
                "awarded_max",
                "full",
                "mean_lmp",
                "min_lmp",
                "max_lmp",
                "min_peak",
                "mean_peak",
                "max_peak",
                "export_share",
                "line_3015_3128_share",
                "paid",
            )
        ),
        flush=True,
    )
    return data


def analyze(partial):
    grouped = []
    detail = []
    missing = []
    print(
        "Request N awarded (low/mean/high) full LMP(mean/min/max) peak(low/mean/high) export share 3015 share paid"
    )
    for label, sizes in SIZES.items():
        n = 14 if label == "spread" else 7
        for mw in sorted(set(sizes) | {0}):
            rows = []
            for i, f in enumerate(FRESH[:n]):
                p = LOC / "cases" / f"{label if mw else 'spread'}_{mw}_{f['id']}.json"
                if not p.exists():
                    missing.append((label, mw, i))
                    continue
                r = json.loads(p.read_text())
                assert r["request"] == mw and r["field"] == f["id"]
                assert r["max_viol"] < 1.00001e-5 and r["tie_gap"] < 1e-6
                assert abs(r["award"] - np.mean(r["draw"])) < 1e-5
                assert abs(sum(c for b, c, g, p in r["team"] if b in BUSES) - mw) < 1e-5
                assert all(p <= c - g for b, c, g, p in r["team"])
                rows.append(r)
                lmp = W @ np.array(r["price"])
                detail.append(
                    {
                        "profile": label,
                        "request": mw,
                        **{
                            k: r[k]
                            for k in ("field", "family", "donor", "award", "ours")
                        },
                        "mean_lmp": lmp[:7].mean(),
                        "peak_mean": np.mean(r["price"][109][:7]),
                        "cost_per_mwh": (W @ np.array(r["cost"]))
                        / (W @ np.array(r["draw"]))
                        if r["award"] > 1e-6
                        else "",
                        **{f"mw_{b}": r["awards"][b] for b in BUSES},
                        **{f"lmp_{b}": v for b, v in zip(WATCH, lmp, strict=True)},
                    }
                )
            if rows:
                grouped.append(stats(label, mw, rows))
    if missing:
        print("Missing", len(missing), missing[:8])
        assert partial
    else:
        write_csv(LOC / "summary.csv", grouped)
        write_csv(LOC / "comparison_cases.csv", detail)
        print("All checks passed", len(detail) - 7, "unique cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partial", action="store_true")
    analyze(parser.parse_args().partial)
