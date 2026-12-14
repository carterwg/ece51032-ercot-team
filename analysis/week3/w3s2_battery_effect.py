"""Isolate W3S2 storage effects in the 47 matched fields and direct competition."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from decimal import Decimal
from time import monotonic

from w3s2_grid import OUT, read
from w3s2_ratio_194 import layout as five
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case
from w3s2_transfers import DEST as TRANSFER
from w3s2_transfers import FS
from w3s2_transfers import plan as eight
from w3s2_trim import OUT as TRIM
from w3s2_trim import plan as nine

HERE = OUT / "battery_1500_1505"
KEY = "300_7077x125-7150x100-7390x75_2113+7390x85-6076x20-8159x45-7079xm30"
NINE_KEY = "U20_1047x40_7077x84_7079x100_7390x78_8159x43_2091x15"
EIGHT = eight(KEY)
assert EIGHT == [
    [
        x["bus_id"],
        float(x["connection_capacity_mw"]),
        float(x["generator_capacity_mw"]),
        float(x["storage_power_mw"]),
    ]
    for x in read(OUT / "choices" / ("transfer_" + KEY) / "team07_week3_sub2.csv")
]
SHAPES = {"five": five("1504.20"), "eight": EIGHT, "nine": nine(NINE_KEY)}
WATTS = ("1500", "1504.20", "1505")


def bid(shape, mw):
    assert mw in WATTS
    t = deepcopy(SHAPES[shape])
    if shape == "five":
        t = five(mw)
    elif mw == "1500":
        for s in t:
            s[3] = s[1]
    elif mw == "1505":
        s = next(x for x in t if x[0] == "1041")
        assert s[3] == 75.2
        s[3] = 76
    assert sum(s[1] for s in t) == 1500 and all(s[2] == 0 for s in t)
    assert sum(Decimal(str(s[3])) for s in t) == Decimal(mw)
    return t


def together(shape, f):
    g = deepcopy(f)
    i = f["nearest"]
    assert f["gaps"][i] == 0
    g["teams"][i] = bid(shape, "1500")
    return g, i + 1


def job(shape, mode, f):
    if mode == "direct":
        f, _ = together(shape, f)
    t = bid(shape, "1505" if mode == "direct" else mode)
    return (shape + "_" + mode, t, f, str(HERE), dict(OPTIONS, strict=True))


def lookup(shape, mode, f):
    if shape == "five" and mode != "direct":
        from w3s2_ratio_194 import get

        return get("switch", mode, f)
    if shape == "nine" and mode in ("1504.20", "1505"):
        k = NINE_KEY if mode == "1504.20" else "F" + NINE_KEY[1:]
        p = TRIM
    elif shape == "eight" and mode == "1504.20":
        p, k = TRANSFER, KEY
    else:
        k, _, f, _, _ = job(shape, mode, f)
        p = HERE
    t = bid(shape, "1505" if mode == "direct" else mode)
    r, status = read_case(p, k, t, f)
    assert status == "ok", (p, k, f["id"], status)
    return r


def run(workers):
    HERE.mkdir(exist_ok=True, parents=True)
    order = [5, 0, 26, 28, 33, 41, 43, 44, 45, 46]
    order.extend(i for i in range(47) if i not in order)
    opts = [
        ("eight", "1500"),
        ("eight", "1505"),
        ("five", "direct"),
        ("eight", "direct"),
        ("nine", "1500"),
    ]
    tasks = [job(sh, mode, FS[i]) for sh, mode in opts for i in order]
    tasks = [a for a in tasks if read_case(HERE, *a[:3])[1] != "ok"]
    print("new simulations", len(tasks), flush=True)
    bad = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(worker, a): (a[0], a[2]["id"]) for a in tasks}
        for i, f in enumerate(as_completed(futures), 1):
            v = f.result()
            if isinstance(v, str):
                bad.append((futures[f], v))
            print(i, round(monotonic() - start, 2), *futures[f], v, flush=True)
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers", type=int, default=6)
    run(p.parse_args().workers)
