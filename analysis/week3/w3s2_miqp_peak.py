"""Use a warm peak-day allocation LP to steer which MIQP proposals get complete replays.
No tie-break or prices in this screen. Never use for reported rank or score.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic

import gurobipy as gp
import numpy as np
from w3s2_battery_effect_report import checked
from w3s2_grid import Day, Study, model, optimize
from w3s2_miqp_probe import BUSES, BY_ID, OURS, ROOT
from w3s2_results import write_csv


def scan(i, entries):
    start = monotonic()
    f = BY_ID[i]
    base = checked("eight", "1505", f)
    s = Study([[[b, 1, 0, 1.1] for b in BUSES]] + f["teams"], True)
    n = len(BUSES)
    assert np.all(s.new[:n] == np.arange(n))
    # Normalize candidate variables to 750 MW. Upper bound is request/750.
    s.c[:n] = s.net[:n] = s.w[:n] = 750
    s.p[:n] = s.sp[:n] = 825
    results = []
    with model("sizing_screen") as m:
        a = m.addMVar(len(s.bus), lb=(s.net == 0).astype(float), ub=1.0)
        day = Day(s, m, 4, a, alloc=True)
        rates = m.addMVar(n, lb=0)
        # The Day class already bounds discharge by awarded MW. The following
        # rows impose exact charging, discharge and energy limits on each site.
        m.addConstr(day.power[:, :n] <= rates)
        m.addConstr(day.power[:, :n] >= -rates)
        m.addConstr(day.soc[:, :n] <= 2 * rates)
        m.addConstr(day.soc[:, :n] >= -2 * rates)
        link = m.addConstr(rates <= 750 * a[:n])
        m.setObjective(s.w @ a, gp.GRB.MAXIMIZE)
        m.update()
        lc = link.tolist()
        av = a[:n].tolist()
        ratio = np.ones(n)
        for name, team in entries.items():
            data = {b: (c, p) for b, c, _, p in team}
            assert len(data) == len(team) and data.keys() <= set(BUSES)
            assert all(c > 0 and 0 < p <= 1.1 * c for c, p in data.values())
            x = np.array([data.get(b, (0, 0))[0] for b in BUSES])
            assert x.sum() == 1500
            a[:n].UB = x / 750
            for k, b in enumerate(BUSES):
                if b in data:
                    v = data[b][1] / data[b][0]
                    if v != ratio[k]:
                        m.chgCoeff(lc[k], av[k], -750 * v)
                        ratio[k] = v
            optimize(m, [day])
            w = a.X
            if name == "base":
                assert (
                    base["active"] == [4] and abs(m.ObjVal - base["class_grid"]) < 1e-4
                ), (i, base["class_grid"], m.ObjVal)
            mw = s.totals(s.c * w)
            p = s.p * w
            p[:n] = 750 * w[:n] * ratio
            battery = s.totals(p)
            g = s.totals(s.g * w)
            net = mw - g
            # Anchor rival electricity costs at the baseline per-MW rates
            # only to estimate very large rank changes during screening.
            qb = np.array(base["bills"]) / 1e6
            oldg = [
                sum(c[2] * v for c, v in zip(t, aa, strict=True))
                for t, aa in zip([OURS] + f["teams"], base["alphas"], strict=True)
            ]
            etc = np.divide(qb, np.maximum(1e-4, np.array(base["awards"]) - oldg))
            etc[(etc < 0.1) | (etc > 3)] = 1.27
            v = (
                mw * 36.52657429856
                - battery * 1.4
                - g * (2 + 157.5 * 61526.57429856 / 1e6)
                - net * etc
                - np.array([0] + base["gaps"]) / 1e6
            )
            results.append(
                {
                    "id": i,
                    "bid": name,
                    "mw": mw[0],
                    "estimated_margin": v[0] - max(v[1:]),
                    "system": m.ObjVal,
                    "short": " ".join(
                        f"{b}:{x[k] - w[k] * 750:.1f}"
                        for k, b in enumerate(BUSES)
                        if x[k] - 750 * w[k] > 0.1
                    ),
                    **{f"r{j}": mw[j] for j in range(1, 10)},
                }
            )
    return results, monotonic() - start


def run(bids, ids, workers, tag):
    dest = ROOT / ("peak_" + tag)
    dest.mkdir(exist_ok=True, parents=True)
    entries = {"base": OURS, **bids}
    (dest / "inputs.json").write_text(json.dumps(entries))
    results = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tasks = {pool.submit(scan, i, entries): i for i in ids}
        for ft in as_completed(tasks):
            i = tasks[ft]
            rows, t = ft.result()
            write_csv(dest / f"{i}.csv", rows)
            results.extend(rows)
            print(
                i,
                len(rows),
                round(t, 2),
                sum(r["mw"] > 1499.9 and r["estimated_margin"] > 0 for r in rows),
                flush=True,
            )
    write_csv(dest / "all.csv", results)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("file")
    cli.add_argument("--tag", required=True)
    cli.add_argument("--ids", nargs="+", type=int, required=True)
    cli.add_argument("--workers", default=2, type=int)
    c = cli.parse_args()
    run(json.loads((ROOT / c.file).read_text()), c.ids, c.workers, c.tag)
