"""Price screen for transfers from 2113 to 1041 and 2091, then exact W3S2 replays."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from decimal import Decimal
from time import monotonic

import numpy as np
from w3s2_battery_effect_report import checked
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case, write_csv
from w3s2_service_price import (
    EIGHT,
    OUT,
    WEIGHT,
    Study,
    dispatch_day,
    layout,
    measure,
)
from w3s2_service_price_fields import SCENARIOS

DEST = OUT / "shift2113"
CASES = DEST / "cases"
HOME = {"id": "alone", "teams": []}
BIDS = ("1041", "2091", "2113")
FIELDS = [HOME, *SCENARIOS]
INDEX = {i: f for i, f in enumerate(SCENARIOS, 168)}
INDEX[0] = HOME
KEYS = {f["id"]: i for i, f in INDEX.items()}


def team(x, y, adj=False):
    t = layout("eight_move" if adj else EIGHT, 1505)
    assert 0 <= x <= 300 and 0 <= y <= 300 and x + y <= 300
    for s in t:
        delta = {"1041": x, "2091": y, "2113": -x - y}.get(s[0], 0)
        s[1] += delta
        s[3] = round(s[3] + delta, 6)
    if x + y == 300:
        last = t.pop()
        assert last[0] == "2113" and last[1] == 0
        j = 5 if x >= y else 6
        t[j][3] = round(t[j][3] + last[3], 6)
    assert (
        sum(s[1] for s in t) == 1500
        and sum(Decimal(str(s[3])) for s in t) == 1505
        and all(s[2] == 0 and s[3] > s[1] > 0 for s in t)
    )
    return t


def key(x, y, adj=False):
    return f"x{x}_y{y}" + ("_adj" if adj else "")


def details(t, price, q, awards, bill=None):
    row = measure(t, price, q, awards, bill)
    spend = WEIGHT @ (np.asarray(price) * np.asarray(q))
    for b in BIDS:
        i = next((i for i, s in enumerate(t) if s[0] == b), None)
        row["served_" + b] = awards[i] if i is not None else 0
        row["paid_" + b] = (
            spend[i] / (WEIGHT.sum() * awards[i])
            if i is not None and awards[i] > 0
            else None
        )
    return row


def screen(data):
    x, y, idx = data
    f = INDEX[idx]
    t = team(x, y)
    s = Study([t] + f["teams"], strict=True)
    a = np.ones(len(t))
    if idx:
        r = checked("eight", "1505", f)
        assert r["full"]
        a = np.concatenate([a, *r["alphas"][1:]])
    row = {"x": x, "y": y, "scenario": f["id"]}
    d = {}
    for day in (4, 3, 2, 1, 0):
        try:
            d[day] = dispatch_day(s, a, day)
        except RuntimeError as exc:
            if exc.args[0][:2] == ("status", 3):
                return {**row, "feasible": 0}
            raise
    p = np.vstack([d[i][0][:, : len(t)] for i in range(5)])
    q = s.c[: len(t)] - np.vstack([d[i][1][:, : len(t)] for i in range(5)])
    assert q.min() >= -1e-5 and max(r[3] for r in d.values()) <= 1e-5
    return {**row, "feasible": 1, **details(t, p, q, s.c[: len(t)])}


def do_screen(coords, ids, n, label):
    jobs = [(x, y, i) for i in ids for x, y in coords]
    print("Screen", len(jobs), flush=True)
    with ProcessPoolExecutor(max_workers=n) as pool:
        rows = list(pool.map(screen, jobs))
    write_csv(DEST / (label + ".csv"), rows)
    for idx in ids:
        part = [r for r in rows if r["feasible"] and r["scenario"] == INDEX[idx]["id"]]
        print(
            idx,
            len(part),
            sorted((round(r["paid"], 5), r["x"], r["y"]) for r in part)[:10],
            flush=True,
        )


def job(x, y, idx, adj=False):
    return (
        key(x, y, adj),
        team(x, y, adj),
        INDEX[idx],
        str(CASES),
        dict(OPTIONS, strict=True),
    )


def exact(coords, ids, n, adj=False):
    jobs = []
    for i in ids:
        for x, y in coords:
            a = job(x, y, i, adj)
            if read_case(CASES, *a[:3])[1] != "ok":
                jobs.append(a)
    print("New runs", len(jobs), flush=True)
    bad = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=n) as ex:
        tasks = {ex.submit(worker, a): a for a in jobs}
        for i, ft in enumerate(as_completed(tasks), 1):
            name, _, f, *_ = tasks[ft]
            v = ft.result()
            print(i, round(monotonic() - start, 1), name, f["id"], v, flush=True)
            if isinstance(v, str):
                bad.append((name, f["id"], v))
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--screen")
    p.add_argument("--step", type=int, default=25)
    p.add_argument("--coords", nargs="+")
    p.add_argument("--ids", nargs="+", type=int)
    p.add_argument("--workers", type=int, default=7)
    p.add_argument("--adj", action="store_true")
    a = p.parse_args()
    CASES.mkdir(exist_ok=True, parents=True)
    coords = (
        [tuple(int(v) for v in k.split(",")) for k in a.coords]
        if a.coords
        else [(x, y) for x in range(0, 301, a.step) for y in range(0, 301 - x, a.step)]
    )
    if a.screen:
        do_screen(coords, a.ids or [0], a.workers, a.screen)
    else:
        assert a.coords
        exact(coords, a.ids or list(range(168, 214)), a.workers, a.adj)
