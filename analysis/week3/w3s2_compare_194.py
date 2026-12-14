"""Compare the five-site R6 bid from 194 with Team 07's 1,504.20 MW bid."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from time import monotonic

from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case
from w3s2_rival_replay import BID, FS, OURS, OUT, TRIM

DEST = OUT / "compare_194"
SOURCE = next(f for f in FS if f["id"] == "holdout_194")
FIVE = SOURCE["teams"][5]
BUSES = [s[0] for s in FIVE]
assert BUSES == ["8126", "8060", "8112", "8127", "2113"]
assert all(s[1:] == [300, 0, 225] for s in FIVE)
assert sum(sorted(t) == sorted(FIVE) for f in FS for t in f["teams"]) == 1
assert len(FS) == 47


def together(f):
    # In its source field, keep R6 and all other original bids intact.
    if f == SOURCE:
        return f, 6
    g = deepcopy(f)
    i = g["nearest"]
    assert g["gaps"][i] == 0
    g["teams"][i] = FIVE
    return g, i + 1


def panels():
    for f in FS:
        g, j = together(f)
        yield ("both", OURS, g, j)
        yield ("switch", FIVE, f, 0)


def result(key, t, f):
    path = DEST
    if key == "original" or (key == "both" and f == SOURCE):
        path, key = TRIM, BID
    r, status = read_case(path, key, t, f)
    assert status == "ok", (key, f["id"], status)
    return r


def run(items, workers):
    DEST.mkdir(exist_ok=True, parents=True)
    jobs = []
    for key, t, f, j in items:
        assert ([t] + f["teams"])[j] == FIVE
        assert len(f["teams"]) == (1 if f["id"] == "pair_only" else 9)
        if key == "both" and f == SOURCE:
            result(key, t, f)
            continue
        if read_case(DEST, key, t, f)[1] == "ok":
            continue
        jobs.append((key, t, f, str(DEST), dict(OPTIONS, strict=True)))
    bad = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tasks = {ex.submit(worker, v): (v[0], v[2]["id"]) for v in jobs}
        for ii, fut in enumerate(as_completed(tasks), 1):
            row = fut.result()
            print(ii, round(monotonic() - start, 1), *tasks[fut], row, flush=True)
            if isinstance(row, str):
                bad.append((tasks[fut], row))
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=6)
    items = list(panels())
    DEST.mkdir(exist_ok=True, parents=True)
    (DEST / "panels.json").write_text(json.dumps(items, indent=1))
    run(items, cli.parse_args().workers)
