"""Replay W3S2 dispatch at the saved awards, recover all-bus prices and check settlement."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from w3s2_campaign import OUT, WEIGHT, Study
from w3s2_grid import Day, model, optimize, read
from w3s2_results import read_case, write_csv

D = OUT / "diversity"
DEST = D / "lmp"
BID = "north_1495"


def inputs():
    b = json.loads((D / "checks.json").read_text())[BID]
    cases = []
    for group in ("repair", "fresh_run"):
        folder = D / group
        for f in json.loads((folder / "fields.json").read_text()):
            r, stat = read_case(folder, BID, b, f)
            assert stat == "ok" and r["hours"] == 120 and not r["options"]["strict"]
            cases.append((f, r))
    assert len(cases) == 42
    return cases


def prices(case):
    f, r = case
    s = Study([r["team"]] + f["teams"])
    alpha = np.concatenate(r["alphas"])
    z = s.z
    by_hour = []
    purchases = []
    for day in range(5):
        with model("dispatch") as m:
            d = Day(s, m, day, alpha, alloc=False)
            optimize(m, [d])
            p = np.broadcast_to(d.bal.Pi[:, None], (24, len(z.ix))).copy()
            for con, h, line in d.rows:
                np.add.at(p, h, con.Pi[:, None] * z.h[line, :])
            assert np.max(abs(np.clip(p[:, s.bus], 0, 5000) - d.prices())) < 1e-8
            by_hour.append(p)
            q = np.tile(alpha * s.net, (24, 1))
            q[:, s.new] -= d.power.X[:, : s.ns]
            purchases.append(np.maximum(q, 0))
    p = np.vstack(by_hour)
    q = np.vstack(purchases)
    clipped = p.clip(0, 5000)
    ours = s.owner == 0
    err = abs(clipped[:, s.bus[ours]] - np.array(r["price"])).max()
    qe = abs(q[:, ours] - np.array(r["purchases"])).max()
    rivals = s.owner != 0

    def paid(mask):
        u = q[:, mask]
        return (WEIGHT @ (u * clipped[:, s.bus[mask]]).sum(1)) / (WEIGHT @ u.sum(1))

    return {
        "field": f["id"],
        "full": r["full"],
        "error": err,
        "purchase_error": qe,
        "rival_paid": paid(rivals),
        "our_paid": paid(ours),
        "prices": p,
    }


def replay():
    DEST.mkdir(exist_ok=True, parents=True)
    cases = inputs()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i, res in enumerate(pool.map(prices, cases)):
            print(i, res["field"], res["error"], res["purchase_error"], flush=True)
            np.savez(DEST / (res["field"] + ".npz"), **res)


def stats():
    from w3s2_grid import grid

    z = grid()
    bus = list(z.ix)
    j = z.ix["7079"]
    cs = inputs()
    rep = []
    for f, r in cs:
        with np.load(DEST / (f["id"] + ".npz")) as res:
            assert res["field"] == f["id"] and bool(res["full"]) == r["full"]
            rep.append({k: res[k] for k in res.files})
    w = WEIGHT / WEIGHT.sum()
    h = {r["bus"]: float(r["headroom_mw"]) for r in read(D / "geography.csv")}
    raw = np.stack([r["prices"] for r in rep])
    clipped = np.clip(raw, 0, 5000)
    sel = np.array([r["full"] for r in rep], dtype=bool)
    full = [r for f, r in cs if r["full"]]
    weighted = np.einsum("thb,h->tb", clipped, w)
    actual = np.einsum("thb,h->tb", raw, w)
    mean = weighted[sel].mean(0)
    unclip = actual[sel].mean(0)
    eligible = np.array([h[b] >= 500 for b in bus])
    assert len(mean) == 2000 and len(full) == 39
    print(
        "reconciliation",
        max(r["error"] for r in rep),
        max(r["purchase_error"] for r in rep),
    )
    print(
        "range raw",
        raw[sel].min(),
        raw[sel].max(),
        "7079",
        raw[sel, :, j].min(),
        raw[sel, :, j].max(),
    )
    paid = np.array([r["our_paid"] for r in rep])
    rivals = np.array([r["rival_paid"] for r in rep])
    print(
        "team vs opponents",
        paid[sel].mean(),
        rivals[sel].mean(),
        rivals[sel].min(),
        rivals[sel].max(),
        (paid[sel] < rivals[sel]).sum(),
    )
    print(
        "plain mean clipped grid",
        clipped[sel].mean(),
        "unclipped",
        raw[sel].mean(),
        "7079",
        clipped[sel, :, j].mean(),
    )
    print("pools", sum(eligible))
    sets = []
    for label, v, loc in [
        ("all, full, settlement", mean, mean[j]),
        ("all, full, unclipped", unclip, unclip[j]),
        ("all, full and partial, settlement", weighted.mean(0), weighted[:, j].mean()),
        ("500 MW candidates, full", mean[eligible], mean[j]),
        (
            "all, fresh, full",
            weighted[sel & (np.arange(42) >= 28)].mean(0),
            weighted[sel & (np.arange(42) >= 28), j].mean(),
        ),
    ]:
        q = np.quantile(v, [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1])
        sets.append(
            dict(
                comparison=label,
                n=len(v),
                mean=v.mean(),
                bus_7079=loc,
                percent_cheaper=100 * np.mean(v < loc),
                **dict(zip(["min", "p10", "p25", "median", "p75", "p90", "max"], q)),
            )
        )
        print(label, len(v), v.mean(), q, loc, np.mean(v < loc))
    write_csv(DEST / "benchmarks.csv", sets)
    write_csv(
        DEST / "buses.csv",
        [
            {
                "bus": bus[i],
                "peak_screen_mw": h[bus[i]],
                "mean_raw_lmp": unclip[i],
                "mean_settlement_lmp": mean[i],
                "rank": int(k + 1),
                "all_42_settlement_lmp": weighted[:, i].mean(),
            }
            for k, i in enumerate(np.argsort(mean))
        ],
    )
    ids = [z.ix[b] for b, c, g, p in full[0]["team"]]
    q = np.stack([r["purchases"] for r in full])
    prices = clipped[sel][:, :, ids]
    site_bills = np.einsum("ijk,j->ik", prices * q, WEIGHT)
    print("max bill diff", np.max(abs(site_bills.sum(1) - [r["bill"] for r in full])))
    site_paid = site_bills / np.einsum("ijk,j->ik", q, WEIGHT)
    sites = []
    for ix, (b, load, g, power) in enumerate(full[0]["team"]):
        rates = site_paid[:, ix]
        s = {
            "bus": b,
            "load": load,
            "storage": power,
            "mean_raw_lmp": unclip[ids[ix]],
            "mean_settlement_lmp": mean[ids[ix]],
            "effective_price": rates.mean(),
            "low": rates.min(),
            "high": rates.max(),
            "ten_year_bill_m": site_bills[:, ix].mean() / 1e6,
        }
        sites.append(s)
        print(b, *[round(x, 4) for x in list(s.values())[3:]])
    write_csv(DEST / "sites.csv", sites)
    print(
        "grid demand weighted w/ prior fixed",
        np.sum(w[:, None] * z.d * clipped[sel].mean(0)) / np.sum(w[:, None] * z.d),
    )
    print(
        "avg LMP planned load weighted",
        np.average(mean[ids], weights=[t[1] for t in full[0]["team"]]),
    )
    print(
        "hour 109 grid vs 7079", clipped[sel, 109].mean(), clipped[sel, 109, j].mean()
    )
    print(
        "day grid vs 7079",
        clipped[sel].mean((0, 2)).reshape(5, 24).mean(1),
        clipped[sel, :, j].mean(0).reshape(5, 24).mean(1),
    )
    print(
        "7079 savings",
        (mean[j] - site_paid[:, ids.index(j)].mean()) * 500 * WEIGHT.sum() / 1e6,
    )
    assert (
        max(r["error"] for r in rep) < 1e-5
        and max(r["purchase_error"] for r in rep) < 1e-5
    )
    assert np.max(abs(site_bills.sum(1) - [r["bill"] for r in full])) < 1


if __name__ == "__main__":
    import sys

    if "--rerun" in sys.argv:
        replay()
    stats()
    table = [
        [r["bus"], float(r["peak_screen_mw"]), float(r["mean_settlement_lmp"])]
        for r in read(DEST / "buses.csv")
    ]
    view = Path(__file__).with_suffix(".html").read_text()
    (DEST / "compare.html").write_text(
        view.replace("__DATA__", json.dumps(table)).replace(
            "__SITES__", json.dumps(read(DEST / "sites.csv"))
        )
    )
