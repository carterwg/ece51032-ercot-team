"""Peak-day screening only. Reuse an allocation LP as battery ratings change.
The floor is the class optimum within the campaign tie-break tolerance.
Maximizing our allocation subject to this floor gives an optimistic screen.
A full class check and 120-hour dispatch are still required for finalists.
"""

from concurrent.futures import ProcessPoolExecutor

import gurobipy as gp
import numpy as np
from w3s2_grid import Day, Study, model, optimize
from w3s2_rebalance import DEST, REF, candidates, scenarios
from w3s2_results import write_csv


def test(f):
    # The two-bus splits were added after screening and tested by full dispatch.
    pool = {k: v for k, v in candidates().items() if k not in ("pair", "pair2")}
    s = Study([REF] + f["teams"])
    n = len(REF)
    assert list(s.new[:n]) == list(range(n)) and not np.any(s.cap_prior[:n])
    assert (s.p[:n] > s.net[:n]).all()
    with model("allocation") as m:
        a = m.addMVar(len(s.bus), lb=(s.net == 0).astype(float), ub=1)
        day = Day(s, m, 4, a, alloc=True)
        y = m.addMVar(n, lb=0)
        # The reference already enforces discharge <= served load. Every
        # study battery is <= reference, and the extra inequalities below
        # enforce its individual power and energy at its awarded fraction.
        m.addConstr(day.power[:, :n] <= y)
        m.addConstr(day.power[:, :n] >= -y)
        m.addConstr(day.soc[:, :n] <= 2 * y)
        m.addConstr(day.soc[:, :n] >= -2 * y)
        bound = m.addConstr(y <= s.p[:n] * a[:n])
        floor = m.addConstr(s.w @ a >= 0)
        report = []
        for name, bid in pool.items():
            p = np.array([site[3] for site in bid])
            assert (p <= s.p[:n] + 1e-6).all()
            for k in range(n):
                m.chgCoeff(bound[k].item(), a[k].item(), -p[k])
            floor.RHS = 0
            m.setObjective(s.w @ a, gp.GRB.MAXIMIZE)
            optimize(m, [day])
            best = m.ObjVal
            raw = s.w[:n] @ a.X[:n]
            upper = 1500
            if raw < 1499.99999:
                floor.RHS = best * (1 - 1e-7)
                m.setObjective(s.w[:n] @ a[:n], gp.GRB.MAXIMIZE)
                optimize(m, [day])
                upper = m.ObjVal
            report.append(
                {
                    "field": f["id"],
                    "name": name,
                    "class": best,
                    "initial": raw,
                    "max_own": upper,
                }
            )
        print(
            f["id"],
            sorted([(round(r["max_own"], 2), r["name"]) for r in report], reverse=True)[
                :7
            ],
            flush=True,
        )
    write_csv(DEST / (f["id"] + "_screen.csv"), report)
    return len(report)


if __name__ == "__main__":
    fields = scenarios("mixed") + scenarios("development")
    wanted = [204, 197, 176, 183, 190, 198, 199, 206, 209, 200]
    with ProcessPoolExecutor(max_workers=2) as pool:
        print(
            list(
                pool.map(
                    test,
                    [next(f for f in fields if int(f["id"][-3:]) == i) for i in wanted],
                )
            )
        )
