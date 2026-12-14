"""W3S2 replay of our W2S2 bus with 1,501 MW of storage. No submission writes."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from time import monotonic

from w3s2_battery_effect import FS, bid
from w3s2_grid import OUT, ROOT, read
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case

DEST = OUT / "single_1501"
OLD = read(ROOT / "submission_archive/week_2_submission_2/team07_week2_sub2.csv")
assert OLD == read(ROOT / "submissions/week2/team07_week2_sub2.csv") and len(OLD) == 1
BUS = OLD[0]["bus_id"]
assert BUS == "6161" and [
    float(OLD[0][k])
    for k in (
        "connection_capacity_mw",
        "generator_capacity_mw",
        "storage_power_mw",
        "storage_energy_mwh",
    )
] == [1500, 0, 1500, 6000]
PAIR = {
    "id": "pair_only",
    "family": "Only two new teams",
    "teams": [[]],
    "gaps": [0],
    "nearest": 0,
}
ORDER = [5, 0, 26, 28, 33, 41, 42, 43, 44, 45, 46]
ORDER.extend(k for k in range(len(FS)) if k not in ORDER)


def one(bus):
    return [[bus, 1500, 0, 1501]]


def case(bus, mode, field):
    s = one(bus)
    if mode == "switch":
        return s, field, 0
    if mode == "control":
        s[0][3] = 1500
        mode = "1505"
    assert mode in ("1505", "1504.20")
    g = deepcopy(field)
    i = g["nearest"]
    assert g["gaps"][i] == 0
    g["teams"][i] = s
    return bid("eight", mode), g, i + 1


def job(bus, mode, field):
    t, f, _ = case(bus, mode, field)
    return (f"b{bus}_{mode}", t, f, str(DEST), dict(OPTIONS, strict=True))


def result(bus, mode, field):
    key, t, f, *_ = job(bus, mode, field)
    row, status = read_case(DEST, key, t, f)
    assert status == "ok", (key, field["id"], status)
    return row


def run(buses, modes, n):
    DEST.mkdir(exist_ok=True, parents=True)
    jobs = [job(b, m, PAIR) for b in buses for m in modes if m != "switch"]
    jobs.extend(job(b, m, FS[i]) for i in ORDER for b in buses for m in modes)
    jobs = [a for a in jobs if read_case(DEST, *a[:3])[1] != "ok"]
    print("New solves", len(jobs), flush=True)
    bad = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=n) as ex:
        tasks = {ex.submit(worker, a): (a[0], a[2]["id"]) for a in jobs}
        for i, ft in enumerate(as_completed(tasks), 1):
            v = ft.result()
            if isinstance(v, str):
                bad.append((tasks[ft], v))
            print(i, round(monotonic() - start, 1), *tasks[ft], v, flush=True)
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--buses", nargs="+", default=[BUS])
    p.add_argument(
        "--modes", nargs="+", default=["1505", "switch", "control", "1504.20"]
    )
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    run(a.buses, a.modes, a.workers)
