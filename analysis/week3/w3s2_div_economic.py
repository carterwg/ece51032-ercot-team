"""W3S2 matched-size economic siting test with a same-bus crowding shock."""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ercot-connection-game"))
from w3s1_bus_screen import RULES, PeriodScreen
from w3s2_layouts import OUT as SITING
from w3s2_layouts import loads, read, rivals, write

OUT = ROOT / "runs/w3s2/diversity/economic"
HOURS = [d + h for d in range(0, 120, 24) for h in (1, 6, 13, 20)]
WEIGHTS = np.array(json.loads(RULES.read_text())["period_weight_hours"])[HOURS]


def probe():
    OUT.mkdir(parents=True, exist_ok=True)
    buses = sorted(
        r["bus"]
        for r in read(SITING / "price.csv")
        if r["load"] == "150" and r["feasible"] == "20"
    )
    rows = []
    for t in HOURS:
        sc = PeriodScreen(t, loads() + rivals(3500 if t < 96 else 0))
        for b in buses:
            vals = {str(mw): (sc.price({b: mw}, [b]) or [None])[0] for mw in (150, 250)}
            rows.append(dict(bus=b, t=t, **vals))
        sc.model.dispose()
        print("hour", t, flush=True)
    write(OUT / "price_path.csv", rows)


def rank(shock=0.25, risk=0.2, threshold=0.1, save=True):
    """Greedily add the cheapest marginal profile, with a coincident spike penalty.

    A stress observation is the same location under 100 MW more demand. The
    upper tenth is measured over the weighted distribution of portfolio LMP
    minus the eligible-bus median for the same hour and stress setting.
    """
    rows = read(OUT / "price_path.csv")
    buses = sorted({r["bus"] for r in rows})
    paths = np.array(
        [[float(r[mw] or "nan") for mw in ["150", "250"]] for r in rows]
    ).reshape(len(HOURS), len(buses), 2)
    assert [(r["bus"], int(r["t"])) for r in rows] == [
        (b, t) for t in HOURS for b in buses
    ]
    valid = np.isfinite(paths).all(axis=(0, 2))
    buses = np.array(buses)[valid]
    paths = paths[:, valid, :].transpose(1, 2, 0)
    prices = paths.reshape(len(buses), -1)
    weights = np.hstack(((1 - shock) * WEIGHTS, shock * WEIGHTS)) / WEIGHTS.sum()
    benchmark = np.median(prices, axis=0)

    def score(x):
        excess = x - benchmark
        ix = np.argsort(-excess, axis=1)
        w = weights[ix]
        tail = np.clip(0.10 - (w.cumsum(axis=1) - w), 0, w)
        penalty = (np.maximum(0, np.take_along_axis(excess, ix, axis=1)) * tail).sum(
            axis=1
        ) / 0.10
        return x @ weights + risk * penalty

    h = {r["bus"]: float(r["headroom_mw"]) for r in read(SITING / "peak.csv")}
    eligible = set(range(len(buses)))
    results = []
    total = np.zeros(len(weights))
    for k in range(1, 21):
        losses = score((total + prices) / k)
        i = min(eligible, key=lambda j: (round(losses[j], 6), -h[buses[j]], buses[j]))
        dist = abs(prices - prices[i]) @ weights
        duplicates = sorted(
            buses[j] for j in eligible if dist[j] < threshold and j != i
        )
        eligible.difference_update(np.flatnonzero(dist < threshold))
        total += prices[i]
        p, q = paths[i] @ WEIGHTS / WEIGHTS.sum()
        results.append(
            {
                "rank": k,
                "bus": buses[i],
                "headroom_mw": h[buses[i]],
                "base_lmp": round(p, 4),
                "stress_lmp": round(q, 4),
                "standalone_risk_score": round(score(prices[[i]])[0], 4),
                "portfolio_risk_score": round(losses[i], 4),
                "similar_profiles": " ".join(duplicates),
            }
        )
    if save:
        write(OUT / "shortlist.csv", results)
    return [str(r["bus"]) for r in results]


def joint(buses):
    weights = np.array(json.loads(RULES.read_text())["period_weight_hours"])
    rows = []
    for t, wt in enumerate(weights):
        sc = PeriodScreen(t, loads() + rivals(3500 if t < 96 else 0))
        p = sc.price({b: 150 for b in buses}, buses)
        sc.model.dispose()
        if not p:
            print("Joint infeasible in period", t, flush=True)
        rows.append(dict(t=t, weight=wt, **dict(zip(buses, p or [""] * len(buses)))))
    write(OUT / "joint.csv", rows)
    print(
        "All 120 periods at 150 MW per site, other new demand fixed at 3,500 MW only on ordinary days"
    )
    paths = np.array([[float(r[b] or "nan") for b in buses] for r in rows])
    print(dict(zip(buses, paths.T @ weights / weights.sum())))


def swap(pool):
    weights = np.array(json.loads(RULES.read_text())["period_weight_hours"])
    control = pool[:10]
    assert control[2:4] == ["2091", "2048"]
    tests = [("", "", control)]
    for i in (2, 3):
        for add in pool[10:] + ["7390", "8159", "1041", "7080", "7126", "8057"]:
            tests.append((control[i], add, control[:i] + [add] + control[i + 1 :]))
    paths = np.full((len(weights), len(tests), 10), np.nan)
    for t, wt in enumerate(weights):
        sc = PeriodScreen(t, loads() + rivals(3500 if t < 96 else 0))
        for k, (_, _, buses) in enumerate(tests):
            p = sc.price({b: 150 for b in buses}, buses)
            if p:
                paths[t, k, :] = p
        sc.model.dispose()
    rows = []
    for j, (remove, add, buses) in enumerate(tests):
        p = paths[:, j, :].T @ weights / weights.sum()
        rows.append(
            {
                "remove": remove,
                "add": add,
                "feasible": int(np.isfinite(paths[:, j, 0]).sum()),
                "portfolio_lmp": round(np.mean(p), 6) if np.isfinite(p).all() else "",
                "remaining_north_lmp": round(p[3 if remove == control[2] else 2], 6)
                if np.isfinite(p).all() and remove
                else "",
                "added_bus_lmp": round(p[2 if remove == control[2] else 3], 6)
                if np.isfinite(p).all() and add
                else "",
            }
        )
    write(OUT / "swaps.csv", rows)


def summary():
    """Test the screening constants without changing the main shortlist."""
    metrics = []
    for s, r, d in [
        (0, 0.2, 0.1),
        (0.1, 0.2, 0.1),
        (0.25, 0.2, 0.1),
        (0.5, 0.2, 0.1),
        (0.25, 0, 0.1),
        (0.25, 0.5, 0.1),
        (0.25, 0.2, 0.05),
        (0.25, 0.2, 0.2),
    ]:
        metrics.append(
            {
                "shock": s,
                "risk": r,
                "duplicate_tolerance": d,
                "buses": " ".join(rank(s, r, d, False)[:10]),
            }
        )
    write(OUT / "sensitivity.csv", metrics)
    raw = read(OUT / "price_path.csv")
    path_prices = []
    for b in sorted({r["bus"] for r in raw}):
        rows = [r for r in raw if r["bus"] == b]
        assert [int(r["t"]) for r in rows] == HOURS
        d = {"bus": b}
        for key in ["150", "250"]:
            p = np.array([float(r[key] or "nan") for r in rows])
            d["feasible_" + key] = int(np.isfinite(p).sum())
            d["lmp_" + key] = (
                round(p @ WEIGHTS / WEIGHTS.sum(), 4) if np.isfinite(p).all() else ""
            )
        path_prices.append(d)
    write(OUT / "pricing.csv", path_prices)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reprobe",
        action="store_true",
        help="Re-solve the individual and joint network screens.",
    )
    args = parser.parse_args()
    if args.reprobe or not (OUT / "price_path.csv").exists():
        probe()
    pool = rank()
    summary()
    if args.reprobe or not (OUT / "joint.csv").exists():
        joint(pool[:10])
    if args.reprobe or not (OUT / "swaps.csv").exists():
        swap(pool)
    print("150 MW per site", pool[:10])
