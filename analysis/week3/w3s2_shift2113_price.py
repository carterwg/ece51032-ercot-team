"""Locate price changes efficiently by temporarily keeping other teams' original awards.
Final results must use new allocations from w3s2_shift2113.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic

from w3s2_grid import Day, model, optimize
from w3s2_shift2113 import DEST, INDEX, WEIGHT, Study, checked, np, team, write_csv


def probe(idx, coords):
    f = INDEX[idx]
    s = Study([team(0, 0)] + f["teams"], strict=True)
    saved = checked("eight", "1505", f) if idx else None
    a = np.concatenate(saved["alphas"]) if idx else np.ones(8)
    assert all(a[:8] == 1)
    assert [r[0] for r in s.teams[0][-3:]] == ["1041", "2091", "2113"]
    assert np.array_equal(s.new[:8], np.arange(8))
    rows = {
        (x, y): {
            "scenario": f["id"],
            "x": x,
            "y": y,
            "cost": 0.0,
            "flat": 0.0,
            "days": 0,
        }
        for x, y in coords
    }
    for day in [0, 1, 2, 3, 4]:
        with model("dispatch") as m:
            d = Day(s, m, day, a, alloc=False)
            init = d.hd.copy()
            paths = s.z.h[:, s.bus[5:7]] - s.z.h[:, s.bus[7], None]
            w = WEIGHT[d.hours]
            prev = np.zeros(len(paths))
            power = d.power[:, 5:8]
            soc = d.soc[:, 5:8]
            for x, y in coords:
                ds = np.array([x, y, -x - y])
                move = paths[:, 0] * x + paths[:, 1] * y
                if x or y or np.any(prev):
                    d.hd[:] = init + move[None, :]
                    diff = move - prev
                    for row, _, line in d.rows:
                        row.RHS = row.RHS + diff[line]
                    p = s.sp[5:8] + ds
                    power.LB = np.broadcast_to(-p, (24, 3))
                    power.UB = np.broadcast_to(s.c[5:8] + ds, (24, 3))
                    soc.LB = np.broadcast_to(-2 * p, (23, 3))
                    soc.UB = np.broadcast_to(2 * p, (23, 3))
                prev = move
                try:
                    optimize(m, [d])
                except RuntimeError as err:
                    if err.args[0][0] == "status" and err.args[0][1] in (3, 4):
                        continue
                    raise
                price = d.prices()[:, :8]
                c = s.c[:8].copy()
                c[5:8] += ds
                q = c - d.power.X[:, :8]
                assert q.min() >= -1e-5 and np.max(abs(q.mean(0) - c)) < 1e-5
                row = rows[x, y]
                row["days"] += 1
                row["cost"] += w @ (q * price).sum(axis=1) / (WEIGHT.sum() * 1500)
                row["flat"] += w @ price @ c / (WEIGHT.sum() * 1500)
    base = rows[0, 0]
    assert base["days"] == 5
    assert (
        abs(
            base["cost"]
            - (saved["bill"] / (WEIGHT.sum() * 1500) if idx else 18.04619614589)
        )
        < 1e-5
    )
    for r in rows.values():
        if r["days"] < 5:
            r["cost"] = r["flat"] = None
        r["reduction"] = base["cost"] - r["cost"] if r["cost"] else None
    return list(rows.values())


def run(xs, ys, ids, n, label):
    coords = [
        (x, y) for j, y in enumerate(ys) for x in (xs if j % 2 == 0 else xs[::-1])
    ]
    start = monotonic()
    rows = []
    with ProcessPoolExecutor(max_workers=n) as pool:
        tasks = {pool.submit(probe, i, coords): i for i in ids}
        for f in as_completed(tasks):
            v = f.result()
            z = [r for r in v if r["days"] == 5]
            rows.extend(v)
            print(
                tasks[f],
                round(monotonic() - start, 1),
                len(z),
                sorted((round(r["cost"], 5), r["x"], r["y"]) for r in z)[:4],
                flush=True,
            )
            write_csv(DEST / (label + ".csv"), rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--xs",
        type=int,
        nargs="+",
        default=[0, 5, 10, 15, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 30, 35],
    )
    p.add_argument("--ys", type=int, nargs="+", default=[0, 20, 30, 40, 50, 60])
    p.add_argument(
        "--ids",
        type=int,
        nargs="+",
        default=[0, 168, 171, 173, 175, 183, 188, 195, 196, 200, 205, 210],
    )
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--label", default="screen")
    a = p.parse_args()
    run(a.xs, a.ys, a.ids, a.workers, a.label)
