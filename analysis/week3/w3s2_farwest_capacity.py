"""Fixed W3S1 + nine-site W3S2 study. All quantities are incremental rival MW.

Run from the team root with PYTHONPATH=analysis/week3:ercot-connection-game.
No other new rivals are included. The static case idles all batteries.
The storage case includes joint dispatch and a common award across sites.
"""

from collections import Counter

import gurobipy as gp
import numpy as np
from w3s1_bus_screen import PeriodScreen
from w3s2_grid import OUT, WEIGHT, Day, Study, model, optimize
from w3s2_layouts import loads
from w3s2_price_swap import BASE
from w3s2_results import write_csv

FOLDER = OUT / "farwest"
OTHER = [
    "1005",
    "1006",
    "1025",
    "1026",
    "1034",
    "1035",
    "1042",
    "1043",
    "1061",
    "1062",
    "1063",
    "1065",
    "1066",
    "1067",
]
PROFILES = {"1041": ["1041"], "1061": ["1061"], "1025": ["1025"], "spread": OTHER}
FIXED = loads() + Counter({b: c - g for b, c, g, p in BASE})
SIZES = (0, 2, 5, 10, 15, 20, 25, 30, 35, 40, 50, 75, 100, 125, 150, 160, 200)


def load_at(sites, q):
    return {b: q / len(sites) for b in sites}


def crossing(sc, sites, name, start, stop):
    """Bisection on a single line's price-setting status between verified states."""
    con = sc.model.getConstrByName(name)

    def state(q):
        p = sc.price(load_at(sites, q), ["1041"])
        assert p is not None
        return abs(con.Pi) > 1e-6, p[0]

    active, _ = state(start)
    assert state(stop)[0] != active
    for _ in range(25):
        mid = (start + stop) / 2
        if state(mid)[0] == active:
            start = mid
        else:
            stop = mid
    return {
        "branch": name,
        "extra_mw": stop,
        "before": state(start - 0.01)[1],
        "after": state(stop + 0.01)[1],
    }


def static():
    sc = PeriodScreen(109, FIXED)
    with sc.model:
        events = [
            {"profile": key, **crossing(sc, sites, "line-upper:b00043", 0, 50)}
            for key, sites in PROFILES.items()
        ]
        events.append(
            {"profile": "1041", **crossing(sc, ["1041"], "line-lower:b00014", 150, 160)}
        )
    write_csv(FOLDER / "physical_peak_events.csv", events)
    print(events, flush=True)
    limits = {key: [] for key in PROFILES}
    prices = {(key, q): [] for key in PROFILES for q in SIZES}
    for period in range(120):
        sc = PeriodScreen(period, FIXED)
        with sc.model as m:
            line = m.getConstrByName("line-upper:b00043")
            for key, sites in PROFILES.items():
                for q in SIZES:
                    p = sc.price(load_at(sites, q), ["1041"])
                    assert p is not None
                    prices[key, q].append([p[0], float(abs(line.Pi) > 1e-6)])
            assert sc.price({}, ["1041"]) is not None
            for key, sites in PROFILES.items():
                col = gp.Column(
                    [-1 / len(sites)] * len(sites), [sc.rows[b] for b in sites]
                )
                x = m.addVar(lb=0, ub=1500, column=col)
                m.setObjective(x, gp.GRB.MAXIMIZE)
                m.optimize()
                assert m.Status == gp.GRB.OPTIMAL
                limits[key].append(m.ObjVal)
                x.UB = 0
    rows = []
    for (key, q), v in prices.items():
        p, share = (WEIGHT / WEIGHT.sum()) @ np.array(v)
        rows.append(
            {
                "profile": key,
                "extra_mw": q,
                "lmp_1041": p,
                "peak_1041": v[109][0],
                "export_binding_weight": share,
            }
        )
    write_csv(FOLDER / "physical_idle_lmp.csv", rows)
    return limits


def active(sites, ratio):
    """Maximize a common fraction with our load fixed. Check remaining days."""
    share = 1500 / len(sites)
    s = Study([BASE, [[b, share, 0, ratio * share] for b in sites]], strict=True)
    active_days = [4]
    while True:
        with model("allocation") as m:
            a = m.addMVar(len(s.bus), lb=(s.owner == 0).astype(float), ub=1)
            if len(sites) > 1:
                m.addConstr(a[len(BASE) + 1 :] == a[len(BASE)])
            m.setObjective(1500 * a[len(BASE)], gp.GRB.MAXIMIZE)
            optimize(m, [Day(s, m, k, a, alloc=True) for k in active_days])
            award = a.X.copy()
            assert np.allclose(award[: len(BASE)], 1)
            capacity = m.ObjVal
        for k in range(5):
            if k in active_days:
                continue
            with model("dispatch") as m:
                d = Day(s, m, k, award, alloc=False)
                try:
                    optimize(m, [d])
                except RuntimeError as exc:
                    if exc.args[0][0:2] not in (("status", 3), ("status", 4)):
                        raise
                    active_days.append(k)
                    break
        else:
            return capacity


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    assert BASE[7] == ["1041", 75, 0, 55.75]
    cap = static()
    totals = []
    for key, buses in PROFILES.items():
        r = {
            "profile": key,
            "peak_idle": cap[key][109],
            "idle_all": min(cap[key]),
            "limiting_period": int(np.argmin(cap[key])),
        }
        for ratio in (0, 0.75, 1):
            r[f"active_{ratio}"] = active(buses, ratio)
        totals.append(r)
        print(r, flush=True)
    write_csv(FOLDER / "physical_capacity.csv", totals)
