"""Compare prices before new load and after service. Check 1,500 MW feasibility bounds."""

import numpy as np
from w3s2_grid import NATIVE, Day, grid, model, optimize
from w3s2_service_price import (
    DEST,
    EIGHT,
    WEIGHT,
    Study,
    dispatch_day,
    layout,
    read,
    write_csv,
)


def original_prices():
    s = Study([[["6161", 1500, 0, 1505]]], strict=True)
    z = s.z
    result = []
    for i in range(5):
        with model("dispatch") as m:
            d = Day(s, m, i, np.zeros(1), alloc=False)
            optimize(m, [d])
            p = np.broadcast_to(d.bal.Pi[:, None], (24, len(z.ix))).copy()
            for row, h, line in d.rows:
                np.add.at(p, h, row.Pi[:, None] * z.h[line, :])
            result.append(p.clip(0, 5000))
    return WEIGHT @ np.vstack(result) / WEIGHT.sum()


def upper_bound():
    z = grid()
    cap = np.bincount(z.gb, weights=z.gm, minlength=len(z.ix))
    for row in read(NATIVE / "branch_limits.csv"):
        if int(row["status"]):
            for key in ["from_bus_id", "to_bus_id"]:
                cap[z.ix[row[key]]] += float(row["thermal_limit_mva"])
    return cap - z.d.reshape(5, 24, -1).mean(axis=1).max(axis=0)


def explain():
    z = grid()
    before = original_prices()
    bounds = upper_bound()
    rows = [r for r in read(DEST / "no_rivals.csv") if r["battery"] == "1505"]
    data = {r["bus"]: r for r in rows if r["bus"].isdigit()}
    assert len(data) == 2000 and set(data) == set(z.ix)
    for b, r in data.items():
        r["initial_lmp"] = before[z.ix[b]]
        r["upper_bound_mw"] = bounds[z.ix[b]]
        if r["status"] == "full":
            assert r["upper_bound_mw"] >= 1500 - 1e-4
            r["lmp_change"] = float(r["load_weighted_lmp"]) - r["initial_lmp"]
    ordered = sorted(
        data.values(), key=lambda x: (float(x["paid"] or np.inf), x["bus"])
    )
    write_csv(DEST / "buses.csv", ordered)
    top = ordered[0]["bus"]
    summary = []
    details = []
    for bus in [EIGHT, top, "6161"]:
        t = layout(bus, 1505)
        s = Study([t], strict=True)
        v = [dispatch_day(s, np.ones(len(t)), i) for i in range(5)]
        p = np.vstack([x[0] for x in v])
        q = s.c - np.vstack([x[1] for x in v])
        initial = before[s.bus]
        flat = WEIGHT @ p / WEIGHT.sum()
        paid = (WEIGHT @ (q * p)) / (WEIGHT @ q)
        share = s.c / 1500
        source = next(r for r in rows if r["bus"] == bus)
        assert (
            abs(share @ paid - float(source["paid"])) < 1e-6
            and abs(share @ flat - float(source["load_weighted_lmp"])) < 1e-6
        )
        for i, (b, c, _, power) in enumerate(t):
            details.append(
                {
                    "case": bus,
                    "bus": b,
                    "area": data[b]["area"],
                    "load": c,
                    "battery": power,
                    "initial_lmp": initial[i],
                    "after_lmp": flat[i],
                    "paid": paid[i],
                    "could_serve_1500_alone": int(data[b]["status"] == "full"),
                    "solo_1500_price": data[b]["paid"],
                }
            )
        summary.append(
            {
                "case": bus,
                "initial_lmp": share @ initial,
                "after_lmp": share @ flat,
                "price_change": share @ (flat - initial),
                "paid": share @ paid,
                "dispatch_savings": share @ (flat - paid),
            }
        )
    write_csv(DEST / "contributions.csv", details)
    write_csv(DEST / "price_breakdown.csv", summary)
    print("necessary condition", sum(bounds >= 1500 - 1e-4))


if __name__ == "__main__":
    explain()
