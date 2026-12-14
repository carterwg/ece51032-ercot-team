"""Physical limits and static peak-hour price breakpoints, seven West buses.

Run from the team root with PYTHONPATH=analysis/week3:ercot-connection-game.
"""

from collections import Counter

import gurobipy as gp
import numpy as np
from w3s1_bus_screen import PeriodScreen
from w3s2_grid import Day, Study, model, optimize
from w3s2_layouts import loads
from w3s2_results import write_csv
from w3s2_west import BASE, BUSES, LOC

PLAN = Counter({b: c - g for b, c, g, p in BASE})
BACKGROUND = loads() + PLAN


def locations():
    return {
        "equal": BUSES,
        "free": BUSES,
        "core": ("3038", "3085", "3022", "3128"),
        **{b: (b,) for b in BUSES},
    }


def peak_load(bkg, profile, sites):
    sc = PeriodScreen(109, bkg)
    with sc.model as m:
        x = m.addVars(sites, lb=0, ub=1500)
        for b in sites:
            m.chgCoeff(sc.rows[b], x[b], -1)
        if profile != "free":
            for b in sites[1:]:
                m.addConstr(x[b] == x[sites[0]])
        m.setObjective(x.sum(), gp.GRB.MAXIMIZE)
        m.optimize()
        assert m.Status == gp.GRB.OPTIMAL
        return {b: x[b].X for b in sites}


def fixed_sweep():
    rows = []
    configs = {}
    for with_ours in (False, True):
        bg = BACKGROUND if with_ours else loads()
        for profile, sites in locations().items():
            x = peak_load(bg, profile, sites)
            configs[with_ours, profile] = x
            rows.append(
                {
                    "fixed_team": 1500 if with_ours else 0,
                    "profile": profile,
                    "peak_limit": sum(x.values()),
                    **{b: x.get(b, 0) for b in BUSES},
                }
            )
    for with_ours in (True, False):
        for h in range(120):
            sc = PeriodScreen(h, BACKGROUND if with_ours else loads())
            try:
                for profile in locations():
                    x = configs[with_ours, profile]
                    assert (
                        sc.price({b: v * (1 - 1e-7) for b, v in x.items()}, BUSES)
                        is not None
                    ), (profile, h)
            finally:
                sc.model.dispose()
    write_csv(LOC / "static_capacity.csv", rows)
    sc = PeriodScreen(109, BACKGROUND)
    prices = []
    crossings = []
    try:
        for profile, line, side in [
            ("equal", "b00323", "upper"),
            ("3038", "b00323", "upper"),
            ("3080", "b00368", "upper"),
            ("equal", "b00364", "lower"),
        ]:
            sites = locations()[profile]
            max_mw = sum(configs[True, profile].values())
            row = sc.model.getConstrByName("line-" + side + ":" + line)

            def probe(x, sites=sites):
                return sc.price({b: x / len(sites) for b in sites}, BUSES)

            left, right = 0.0, max_mw - 0.01
            assert probe(left) and abs(row.Pi) < 1e-6
            if not probe(right) or abs(row.Pi) < 1e-6:
                print("no crossing", profile, line)
                continue
            for _ in range(28):
                m = (left + right) / 2
                assert probe(m)
                if abs(row.Pi) > 1e-6:
                    right = m
                else:
                    left = m
            before, after = probe(left - 0.01), probe(right + 0.01)
            crossings.append(
                {
                    "profile": profile,
                    "branch": line,
                    "end": side,
                    "mw": right,
                    "before_min": min(before),
                    "before_max": max(before),
                    "after_min": min(after),
                    "after_max": max(after),
                }
            )
            print(crossings[-1], flush=True)
        for level in [
            0,
            5,
            10,
            15,
            25,
            40,
            50,
            75,
            100,
            150,
            160,
            166,
            166.13,
            175,
            200,
            250,
            300,
            350,
            400,
            401,
            405,
            410,
            413,
        ]:
            p = sc.price({b: level / 7 for b in BUSES}, BUSES)
            prices.append(
                {
                    "mw": level,
                    "min": min(p),
                    "max": max(p),
                    **dict(zip(BUSES, p, strict=True)),
                }
            )
        write_csv(LOC / "peak_lmps.csv", prices)
        write_csv(LOC / "peak_crossings.csv", crossings)
    finally:
        sc.model.dispose()


def storage_bound(profile, sites, ratio):
    # Independent site variables, identical ratio. The team split is purely
    # for 1500 MW individual caps. All new West sites together are also capped.
    study = Study([BASE] + [[[b, 650, 0, 650 * ratio]] for b in sites], strict=True)
    ours = len(BASE)
    with model("allocation") as m:
        a = m.addMVar(len(study.bus), lb=(study.owner == 0).astype(float), ub=1.0)
        m.addConstr(a[ours:].sum() * 650 <= 1500)
        if profile != "free" and len(sites) > 1:
            m.addConstr(a[ours + 1 :] == a[ours])
        d = Day(study, m, 4, a, alloc=True)
        m.setObjective(a[ours:].sum() * 650, gp.GRB.MAXIMIZE)
        optimize(m, [d])
        award = a.X.copy()
        assert max(award[ours:]) < 1 and np.allclose(award[:ours], 1)
        assert d.maxviol < 1e-5
    for k in range(4):
        with model("dispatch") as m:
            day = Day(study, m, k, award, alloc=False)
            optimize(m, [day])
            assert day.maxviol < 1e-5
    x = dict(zip(sites, 650 * award[ours:], strict=True))
    return {
        "profile": profile,
        "power_per_load": ratio,
        "limit": sum(x.values()),
        **{b: x.get(b, 0) for b in BUSES},
    }


def storage_sweep():
    results = []
    for profile, sites in locations().items():
        for ratio in (0, 0.75, 1):
            r = storage_bound(profile, sites, ratio)
            print(profile, ratio, round(r["limit"], 3), flush=True)
            results.append(r)
        write_csv(LOC / "storage_capacity.csv", results)


if __name__ == "__main__":
    LOC.mkdir(parents=True, exist_ok=True)
    fixed_sweep()
    storage_sweep()
