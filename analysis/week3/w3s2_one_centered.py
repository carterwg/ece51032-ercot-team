"""Finish difficult 1:1 tie-breaks after shifting the quadratic to a local origin.

(1-a)^2 = (1-v)^2 + 2(v-1)(a-v) + (a-v)^2. The first two terms
are affine in a. The new epigraph represents only the residual (a-v)^2.
Changing v preserves the true objective. Rebuild every previous tangent at
the new origin, and measure the gap in the same original weighted units.
"""

import os

for v in (
    "OPENBLAS_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
):
    os.environ[v] = "1"
import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import w3s2_campaign as campaign
import w3s2_grid as grid
from w3s2_review import verify


def centered(s, days=(4,), force=False, verbose=False):
    with grid.model("allocation") as m:
        a = m.addMVar(len(s.bus), lb=(s.net == 0).astype(float), ub=1.0)
        blocks = [grid.Day(s, m, k, a, alloc=True) for k in days]
        m.setObjective(s.w @ a, grid.gp.GRB.MAXIMIZE)
        grid.optimize(m, blocks, verbose)
        best = m.ObjVal
        if force:
            return best
        m.addConstr(s.w @ a >= best * (1 - 1e-7))
        m.Params.Method = 0
        m.Params.TimeLimit = 35
        y = m.addMVar(len(s.w), lb=0)
        ids = np.arange(len(s.w))
        points = [(ids, np.full(len(s.w), x)) for x in np.linspace(0, 1, 9)]

        def tangent(t, v, i, x):
            # Tangent to t * (a-v)^2 at x. Avoid subtracting large constants.
            return m.addConstr(y[i] >= (t * (x - v[i])) * (2 * a[i] - x - v[i]))

        def build(center, scale):
            m.setObjective(
                (2 * s.w * (center - 1)) @ a + (s.w / scale) @ y, grid.gp.GRB.MINIMIZE
            )
            return [tangent(scale, center, i, x) for i, x in points]

        v = np.ones(len(s.w))
        scale = 128.0
        rows = build(v, scale)
        for iteration in range(100):
            grid.solve_lp(m)
            if m.Status != 2:
                raise RuntimeError(("centered", m.Status))
            aa = np.clip(a.X, 0, 1)
            gap = (aa - v) ** 2 - y.X / scale
            err = float(s.w @ np.maximum(0, gap))
            if err < 1e-6:
                if not sum(block.separate() for block in blocks):
                    s.tie_gap = err
                    return aa, best
                m.Params.Method = 1
                continue
            take = np.flatnonzero(gap > 1e-11)
            points.append((take, aa[take]))
            if iteration in (13, 31, 53, 78):
                for row in rows:
                    m.remove(row)
                v = aa.copy()
                scale = 32768.0
                m.Params.Method = 1
                rows = build(v, scale)
            else:
                rows.append(tangent(scale, v, take, aa[take]))
        raise RuntimeError(("centered tolerance", err))


def recompute(arg):
    campaign.allocation = centered
    r = campaign.job(arg)
    if "error" in r:
        return r["field"], r["name"], r["error"].splitlines()[-1]
    verify(r)
    return r["field"], r["name"], r["award"], r["tie_gap"], r["seconds"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=3)
    cli.add_argument("--group", default="one_grid")
    args = cli.parse_args()
    path = grid.OUT / args.group
    dest = grid.OUT / (args.group + "_centered")
    dest.mkdir(exist_ok=True)
    fs = {f["id"]: f for f in json.loads((path / "fields.json").read_text())}
    jobs = []
    for file in sorted(path.glob("*__*.json")):
        row = json.loads(file.read_text())
        if "error" in row or (dest / file.name).exists():
            jobs.append(
                (row["name"], row["team"], fs[row["field"]], dest, row["options"])
            )
    jobs.sort(key=lambda t: (not t[0].startswith(("local", "split_1508")), t[2]["id"]))
    print(len(jobs), "cases", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for task in as_completed([pool.submit(recompute, j) for j in jobs]):
            print(task.result(), flush=True)
