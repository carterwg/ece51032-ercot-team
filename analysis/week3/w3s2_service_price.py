"""Compare the settled price of 1,500 MW at every bus vs the eight-site bid."""

import json
from concurrent.futures import ProcessPoolExecutor
from time import monotonic

import numpy as np
from w3s2_battery_effect import bid
from w3s2_grid import OUT, WEIGHT, Study, dispatch_day, grid, read
from w3s2_results import write_csv
from w3s2_single_1501 import FS
from w3s2_single_1501_move import move

DEST = OUT / "service_price"
POWER = (1505, 1501, 1500)
EIGHT = "eight"
ADJ = "eight_move"
VOLUME = 1500 * WEIGHT.sum()


def layout(bus, mw):
    if bus == ADJ:
        assert mw == 1505
        return move(FS[0])[1]
    if bus == EIGHT:
        if mw == 1501:
            return [[b, c, g, c * 1501 / 1500] for b, c, g, p in bid("eight", "1500")]
        return bid("eight", str(mw))
    return [[bus, 1500, 0, mw]]


def measure(t, price, q, awards, bill=None):
    price = np.asarray(price)
    q = np.asarray(q)
    awards = np.asarray(awards)
    assert price.shape == q.shape == (120, len(t))
    assert q.min() >= -1e-5
    assert np.allclose(
        q.reshape(5, 24, -1).mean(axis=1), awards[None, :], atol=2e-6, rtol=0
    )
    purchase = WEIGHT @ q
    cost = WEIGHT @ (q * price)
    assert np.allclose(purchase, WEIGHT.sum() * awards, atol=0.02, rtol=0)
    if bill is not None:
        assert abs(cost.sum() - bill) < 3
    rate = cost.sum() / purchase.sum()
    flat = (WEIGHT @ price) @ awards / (WEIGHT.sum() * sum(awards))
    return {
        "paid": float(rate),
        "load_weighted_lmp": float(flat),
        "bill_m": float(cost.sum() / 1e6),
        "mw": float(sum(awards)),
    }


def full(bus, mw):
    t = layout(bus, mw)
    s = Study([t], strict=True)
    assert s.c.sum() == 1500 and abs(s.p.sum() - mw) < 1e-7 and not s.g.any()
    a = np.ones(len(t))
    parts = {}
    for day in (4, 0, 1, 2, 3):
        try:
            parts[day] = dispatch_day(s, a, day)
        except RuntimeError as exc:
            if exc.args[0][:2] == ("status", 3):
                return {"status": "infeasible", "day": day + 1}
            raise
    price = np.vstack([parts[i][0] for i in range(5)])
    power = np.vstack([parts[i][1] for i in range(5)])
    q = s.c - power
    assert np.max(abs(power) - s.p) < 1e-5
    assert np.all(
        abs(np.cumsum(power.reshape(5, 24, -1), axis=1)).max(axis=(0, 1))
        <= 2 * s.p + 1e-5
    )
    viol = max(v[3] for v in parts.values())
    assert viol <= 1e-5
    cost = measure(t, price, q, s.c)
    return {"status": "full", **cost, "max_viol": viol, "day": None}


def run_bus(bus):
    file = DEST / "cache" / (bus + ".json")
    if file.exists():
        return json.loads(file.read_text())
    out = []
    feasible = True
    for mw in (1505,) if bus == ADJ else POWER:
        v = (
            full(bus, mw)
            if feasible
            else {"status": "infeasible with larger storage", "day": None}
        )
        feasible = v["status"] == "full"
        out.append({"bus": bus, "battery": mw, **v})
    file.write_text(json.dumps(out))
    return out


def run():
    (DEST / "cache").mkdir(exist_ok=True, parents=True)
    geo = {r["bus"]: r["area"] for r in read(OUT / "diversity/geography.csv")}
    assert len(geo) == 2000 and set(geo) == set(grid().ix)
    ids = [EIGHT, ADJ, "6161"] + [b for b in geo if b != "6161"]
    start = monotonic()
    rows = []
    with ProcessPoolExecutor(max_workers=7) as pool:
        for i, results in enumerate(pool.map(run_bus, ids), 1):
            for r in results:
                rows.append({**r, "area": geo.get(r["bus"], "Distributed")})
            if i <= 5 or i % 100 == 0:
                print(
                    i,
                    round(monotonic() - start, 1),
                    results[0]["bus"],
                    results[0].get("paid"),
                    sum(r["status"] == "full" and r["battery"] == 1505 for r in rows),
                    flush=True,
                )
    write_csv(DEST / "no_rivals.csv", rows)
    for mw in POWER:
        lines = [
            r
            for r in rows
            if r["status"] == "full" and r["battery"] == mw and r["bus"] in geo
        ]
        print(
            mw, len(lines), sorted((round(r["paid"], 6), r["bus"]) for r in lines)[:10]
        )


if __name__ == "__main__":
    run()
