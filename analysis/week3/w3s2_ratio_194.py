"""W3S2 bids at 194's five buses. Compare alternatives against each frozen nine-rival field."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from decimal import Decimal
from time import monotonic

from w3s2_compare_194 import BUSES, FIVE, FS, OURS, SOURCE, result
from w3s2_grid import OUT
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case

DEST = OUT / "ratio_194"
# Requested totals plus a cost-matched 1,504.20 MW control.
TOTALS = ("1125", "1275", "1350", "1425", "1470", "1485", "1500", "1504.20", "1505")
ORDER = ("1505", "1500", "1485", "1470", "1425", "1350", "1275", "1504.20", "1125")
assert set(ORDER) == set(TOTALS)


def layout(total):
    power = Decimal(total) / 5
    if total == "1125":
        return FIVE
    return [[b, 300, 0, float(power)] for b in BUSES]


def trial(mode, total, f):
    team = layout(total)
    if mode == "switch":
        return team, f, 0
    assert mode == "together"
    g = deepcopy(f)
    # 194 already has this rival at R6. Keep other eight rivals unchanged.
    slot = 5 if f == SOURCE else f["nearest"]
    g["teams"][slot] = team
    return OURS, g, slot + 1


def key(mode, total):
    return mode + "_" + total.replace(".", "p")


def get(mode, total, f):
    t, g, _j = trial(mode, total, f)
    if total == "1125":
        return result("switch" if mode == "switch" else "both", t, g)
    r, status = read_case(DEST, key(mode, total), t, g)
    assert status == "ok", (mode, total, f["id"], status)
    return r


def run(mode, totals, workers):
    DEST.mkdir(exist_ok=True, parents=True)
    (DEST / "layouts.json").write_text(
        json.dumps({n: layout(n) for n in TOTALS}, indent=1)
    )
    jobs = []
    special = [26, 0, 28, 33, 16, 41, 42, 43, 44, 45, 46]
    fields = [FS[i] for i in special] + [
        f for i, f in enumerate(FS) if i not in special
    ]
    for total in totals:
        for f in fields:
            name = key(mode, total)
            t, g, _j = trial(mode, total, f)
            if total == "1125":
                get(mode, total, f)
            elif read_case(DEST, name, t, g)[1] != "ok":
                jobs.append((name, t, g, str(DEST), dict(OPTIONS, strict=True)))
    print("new solves", len(jobs), flush=True)
    failures = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tasks = {ex.submit(worker, v): (v[0], v[2]["id"]) for v in jobs}
        for i, fut in enumerate(as_completed(tasks), 1):
            value = fut.result()
            print(i, round(monotonic() - start, 1), *tasks[fut], value, flush=True)
            if isinstance(value, str):
                failures.append((tasks[fut], value))
    if failures:
        raise RuntimeError(failures)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["switch", "together"])
    cli.add_argument("--totals", nargs="+", choices=TOTALS, default=ORDER)
    cli.add_argument("--workers", type=int, default=6)
    args = cli.parse_args()
    run(args.mode, args.totals, args.workers)
