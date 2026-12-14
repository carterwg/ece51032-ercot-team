"""Replay crowding scenarios with our original eight-site 1505 MW W3S2 request fixed."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from time import monotonic

from w3s2_battery_effect import bid
from w3s2_grid import OUT
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case
from w3s2_service_price_fields import SCENARIOS

DEST = OUT / "copy1505"
DATA = DEST / "replays"
OURS = bid("eight", "1505")
assert OURS == [
    ["1047", 200, 0, 200.4],
    ["6076", 100, 0, 100.4],
    ["7079", 500, 0, 500.7],
    ["7390", 125, 0, 126.3375],
    ["8159", 125, 0, 125.88],
    ["1041", 75, 0, 76],
    ["2091", 75, 0, 75.15],
    ["2113", 300, 0, 300.1325],
]
BY_ID = {i: f for i, f in enumerate(SCENARIOS, 168)}
LIVE = list(range(210, 214))
FIELDS = LIVE + list(range(168, 210))
CAPPED = bid("eight", "1500")


def order(f):
    i = f["nearest"]
    return [i] + sorted(
        (j for j in range(9) if j != i), key=lambda j: (f["gaps"][j], j)
    )


def field(idx, n, plan="copy", slot=None):
    f = deepcopy(BY_ID[idx])
    seq = order(f)
    if slot is not None:
        seq = [slot] + [j for j in seq if j != slot]
    for j in seq[:n]:
        if plan == "copy":
            t = OURS
        elif plan == "cap":
            t = CAPPED
        elif plan == "flat":
            t = [[b, c, 0, round(c * 1505 / 1500, 6)] for b, c, g, p in OURS]
            t[-1][3] = round(t[-1][3] + 1505 - sum(s[3] for s in t), 6)
        else:
            raise ValueError(plan)
        f["teams"][j] = deepcopy(t)
    return f


def job(name, f):
    assert len(f["teams"]) == 9 and all(
        sum(s[1] for s in t) == 1500 for t in f["teams"]
    )
    return (name, OURS, f, str(DATA), dict(OPTIONS, strict=True))


def cases(study):
    if study == "mirror":
        for n in (1, 2, 3, 4, 5, 6, 7, 8, 9):
            for idx in LIVE if n < 9 else [210]:
                yield job("copy" + str(n), field(idx, n))
    elif study == "positions":
        for idx in LIVE:
            for j in range(9):
                if j != BY_ID[idx]["nearest"]:
                    yield job(f"slot{j + 1}", field(idx, 1, slot=j))
    elif study == "alone":
        for n in (1, 2, 3, 4, 5, 6, 7, 8, 9):
            f = field(210, n)
            for j in order(f)[n:]:
                f["teams"][j] = [["6161", 1500, 1500, 0]]
            yield job("only" + str(n), f)
    elif study == "allcap":
        for n in [2, 3, 5, 9]:
            for idx in LIVE if n < 9 else [210]:
                yield job("cap" + str(n), field(idx, n, "cap"))
    else:
        for idx in FIELDS:
            name = "copy" if study.startswith("copy") else study[:-1]
            yield job(study, field(idx, int(study[-1]), name))


def run(jobs, workers):
    DATA.mkdir(exist_ok=True, parents=True)
    pending = {}
    for a in jobs:
        if read_case(DATA, *a[:3])[1] != "ok":
            pending[a[0], a[2]["id"]] = a
    print("New solves", len(pending), flush=True)
    errors = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tasks = {ex.submit(worker, a): k for k, a in pending.items()}
        for i, ft in enumerate(as_completed(tasks), 1):
            k = tasks[ft]
            v = ft.result()
            if isinstance(v, str):
                errors.append((k, v))
            print(i, round(monotonic() - start, 1), *k, v, flush=True)
    if errors:
        raise RuntimeError(errors)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("sets", nargs="+")
    p.add_argument("--workers", type=int, default=7)
    a = p.parse_args()
    run((j for name in a.sets for j in cases(name)), a.workers)
