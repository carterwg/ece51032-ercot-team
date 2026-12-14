"""Diagnostic only. Separately constrain extra charge rate or usable energy in the 1,505 MW runs."""

from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import w3s2_grid as grid
from w3s2_battery_effect import FS, HERE, job, lookup
from w3s2_rebalance import worker
from w3s2_results import read_case, write_csv


def gain_fields():
    return [
        (s, j)
        for s in ("eight", "five")
        for j, f in enumerate(FS, 168)
        if lookup(s, "1505", f)["first"] and not lookup(s, "1500", f)["first"]
    ]


MODES = ["charge_only", "energy_only"]
FOLDER = HERE / "diagnostics"


def solve(case):
    shape, i, mode = case
    field = FS[i - 168]
    nm, t, f, _, opt = job(shape, "1505", field)
    key = nm + "_" + mode
    assert mode in MODES

    class Restrict(grid.Day):
        def __init__(self, s, m, day, alpha, *, alloc):
            super().__init__(s, m, day, alpha, alloc=alloc)
            n = len(t)
            assert (s.owner[:n] == 0).all() and (s.new[:n] == range(n)).all()
            limit = s.c[:n] * alpha[:n]
            if mode == "charge_only":
                # Keep the 1,500 MW plan's usable energy window about half SOC.
                m.addConstr(self.soc[:, :n] <= 2 * limit)
                m.addConstr(self.soc[:, :n] >= -2 * limit)
            else:
                # Keep the 1,500 MW plan's charging limit.
                m.addConstr(self.power[:, :n] >= -limit)

    with patch.object(grid, "Day", Restrict):
        v = worker((key, t, f, str(FOLDER), opt))
    print(shape, i, mode, v, flush=True)
    r, status = read_case(FOLDER, key, t, f)
    assert status == "ok", status
    return r["award"]


def run():
    trials = gain_fields()
    FOLDER.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        tests = [(s, j, m) for s, j in trials for m in MODES]
        got = dict(zip(tests, pool.map(solve, tests), strict=True))
    rows = []
    for s, i in trials:
        f = FS[i - 168]
        rows.append(
            {
                "layout": s,
                "scenario": f["id"],
                "base_mw": lookup(s, "1500", f)["award"],
                "charge_only_mw": got[s, i, "charge_only"],
                "energy_only_mw": got[s, i, "energy_only"],
                "both_mw": lookup(s, "1505", f)["award"],
            }
        )
    write_csv(HERE / "mechanism.csv", rows)


if __name__ == "__main__":
    run()
