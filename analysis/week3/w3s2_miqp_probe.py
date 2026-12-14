"""Balanced W3S2 perturbations with joint reallocation, full dispatch and bus prices."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic
from unittest.mock import patch

import numpy as np
from w3s2_compare_194_report import audit
from w3s2_copy1505 import BY_ID, OPTIONS, OURS, OUT, worker
from w3s2_grid import WEIGHT, Day
from w3s2_results import read_case

ROOT = OUT / "miqp"
DIR = ROOT / "probes"
EXTRA = [
    "7077",
    "7150",
    "8155",
    "6036",
    "7422",
    "7341",
    "7208",
    "2048",
    "8031",
    "1053",
    "6062",
    "6102",
    "7190",
    "7429",
    "7259",
    "8126",
    "8060",
    "8112",
    "8127",
    "3056",
    "3038",
    "3085",
    "1061",
    "3041",
    "1081",
    "1071",
    "6067",
    "1048",
    "7080",
    "6333",
    "5131",
    "6188",
]
BUSES = tuple([r[0] for r in OURS] + EXTRA)
TRAIN = [196, 201, 173, 180, 182, 211, 194, 200, 213, 190, 172, 181]
PANEL = [*TRAIN, 198, 185]
STEPS = {
    b: (
        25
        if b in ("1041", "3056", "3038", "3085", "1061")
        else (50 if b in ("2091", "7077", "7150", "7422", "7341") else 100)
    )
    for b in BUSES
    if b != "2113"
}
STEPS["7079"] = -125
STEPS["6076"] = -100
STEPS["7390"] = -75
STEPS["8159"] = -75
PROBES = ["ref", *STEPS]


def bid(key):
    if key == "ref":
        return OURS
    c = {b: mw for b, mw, *_ in OURS}
    c[key] = c.get(key, 0) + STEPS[key]
    c["2113"] -= STEPS[key]
    return design(c)


def design(load, policy="keep", budget=5):
    """Retain extras when possible. New buses receive a proportional share of the remainder."""
    old = {b: round(p - c, 5) for b, c, g, p in OURS}
    active = [b for b in BUSES if load.get(b, 0) > 0]
    if policy == "keep":
        w = [old.get(b, min(1.0, max(0.25, load[b] * 0.005))) for b in active]
    elif policy == "ratio":
        w = [load[b] for b in active]
    elif policy == "equal":
        w = [1 for b in active]
    elif policy == "shield":
        w = [
            load[b]
            * (
                {
                    "1041": 0.012,
                    "7390": 0.012,
                    "7150": 0.015,
                    "8159": 0.008,
                    "7077": 0.010,
                    "7341": 0.014,
                    "6076": 0.006,
                    "7079": 0.002,
                }.get(b, 0.0035)
            )
            for b in active
        ]
    else:
        raise ValueError(policy)
    extras = np.round(np.array(w) / sum(w) * budget, 5)
    extras[np.argmax(w)] += budget - sum(extras)
    t = [
        [b, int(load[b]), 0, round(load[b] + e, 5)]
        for b, e in zip(active, extras, strict=True)
    ]
    assert (
        sum(x[1] for x in t) == 1500
        and abs(sum(x[3] for x in t) - (1500 + budget)) < 1e-7
    )
    return t


def args(k, i):
    return ("probe" + k, bid(k), BY_ID[i], str(DIR), dict(OPTIONS, strict=True))


def path(k, i):
    return DIR / (str(i) + "_" + k + ".npz")


def one(task):
    k, i = task
    dest = path(k, i)
    j = args(k, i)
    t, f = j[1:3]
    if dest.exists() and read_case(DIR, *j[:3])[1] == "ok":
        return "cached"
    original = Day.prices
    captured = {}

    def save(day):
        value = original(day)
        z = day.s.z
        ids = [z.ix[b] for b in BUSES]
        p = np.broadcast_to(day.bal.Pi[:, None], (24, len(ids))).copy()
        for row, h, lines in day.rows:
            np.add.at(p, h, row.Pi[:, None] * z.h[lines[:, None], ids])
        p = np.clip(p, 0, 5000)
        assert (
            np.max(abs(p[:, [BUSES.index(b) for b, *_ in t]] - value[:, : len(t)]))
            < 1e-7
        )
        captured[day.day] = p
        return value

    with patch.object(Day, "prices", save):
        answer = worker(j)
    r, status = read_case(DIR, *j[:3])
    if status != "ok":
        return ("FAIL", status)
    audit(r, t, f)
    if len(captured) != 5:
        from w3s2_grid import Study, dispatch_day

        s = Study([t] + f["teams"], strict=True)
        with patch.object(Day, "prices", save):
            for d in range(5):
                dispatch_day(s, np.concatenate(r["alphas"]), d)
    raw = np.vstack([captured[d] for d in range(5)])
    assert np.max(abs(raw[:, [BUSES.index(b) for b, *_ in t]] - r["price"])) < 1e-6
    # Exact price-taking cost of a unit site with a 1:1 four-hour battery.
    # Daily state starts and ends half-full. Integer states are exact for the LP.
    state = np.full((5, len(BUSES), 5), np.inf)
    state[:, :, 2] = 0
    lam = (raw * WEIGHT[:, None]).reshape(5, 24, -1) / 1e6
    for h in range(24):
        new = state + lam[:, h, :, None]
        new[:, :, :-1] = np.minimum(new[:, :, :-1], state[:, :, 1:])
        new[:, :, 1:] = np.minimum(
            new[:, :, 1:], state[:, :, :-1] + 2 * lam[:, h, :, None]
        )
        state = new
    rate = state[:, :, 2].sum(0)
    actual = rate.copy()
    for (b, *_), x, v in zip(t, r["site_awards"], r["site_bills"], strict=True):
        if x > 1e-5:
            actual[BUSES.index(b)] = v / x / 1e6
    np.savez(
        dest,
        buses=BUSES,
        prices=raw,
        unit=rate,
        actual=actual,
        step=STEPS.get(k, 0),
        score=r["score"] / 1e6,
        mw=r["award"],
        margin=r["margin"] / 1e6,
    )
    return answer


def run(ids, workers):
    DIR.mkdir(parents=True, exist_ok=True)
    tasks = [(k, i) for k in PROBES for i in ids if not path(k, i).exists()]
    print("new", len(tasks), flush=True)
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        requests = {pool.submit(one, t): t for t in tasks}
        for n, f in enumerate(as_completed(requests), 1):
            k, i = requests[f]
            ans = f.result() if f.exception() is None else ("FAIL", repr(f.exception()))
            print(n, round(monotonic() - start, 2), k, i, ans, flush=True)
    if any(not path(k, i).exists() for k, i in tasks):
        raise RuntimeError(
            "Some probes failed. Inspect the log and resume this command."
        )


if __name__ == "__main__":
    c = argparse.ArgumentParser()
    c.add_argument("--ids", nargs="+", type=int, default=TRAIN)
    c.add_argument("--workers", type=int, default=7)
    options = c.parse_args()
    run(options.ids, options.workers)
