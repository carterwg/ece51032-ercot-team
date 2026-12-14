"""Matched 100 / 200 / 300 MW W3S2 transfers from the nine-site bid to the 194 buses."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from decimal import Decimal
from time import monotonic

from w3s2_compare_194 import BUSES, FS, OURS, OUT
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case

DEST = OUT / "transfers_194"
PANEL = {f["id"]: f for f in FS}
TARGETS = [168, 194, 196, 201]
FIRST = TARGETS + [173, 200, 186, 198, 172, 180, 181, 209, 184, 204]


def fields(numbers):
    ids = [f"holdout_{k}" if k < 210 else FS[k - 168]["id"] for k in numbers or FIRST]
    if not numbers:
        ids += [k for k in PANEL if k not in ids]
    return [PANEL[k] for k in ids]


def split(mw, buses):
    q, r = divmod(mw, len(buses))
    return {b: q + (j < r) for j, b in enumerate(buses)}


def transfers(name):
    # First component is the moved MW. Explicit splits use busxMW joined by dashes.
    amount, src, dst = name.split("+")[0].split("_")
    mw = int(amount)
    assert mw in (100, 200, 300)
    if src == "cost":
        src = f"6076x100-7079x{mw - 100}" if mw > 100 else "6076"
    if dst == "all":
        dst = "-".join(BUSES)
    if dst == "top":
        dst = "2113-8126-8060"

    def decode(code):
        if "x" in code:
            return {b: int(v) for b, v in (s.split("x") for s in code.split("-"))}
        return split(mw, code.split("-"))

    taken, added = decode(src), decode(dst)
    assert sum(taken.values()) == sum(added.values()) == mw
    assert set(taken) <= {s[0] for s in OURS} and set(added) <= set(BUSES)
    assert min([*taken.values(), *added.values()]) > 0
    return taken, added


def plan(name):
    taken, added = transfers(name)
    t = []
    pool = Decimal(0)
    for b, c, g, p in OURS:
        a = taken.get(b, 0)
        assert a <= c
        released = Decimal(str(p)) * a / c
        pool += released
        if c > a:
            t.append([b, c - a, g, float(Decimal(str(p)) - released)])
    remaining = pool
    for i, (b, v) in enumerate(added.items()):
        power = (
            remaining
            if i == len(added) - 1
            else round(pool * v / sum(added.values()), 6)
        )
        remaining -= power
        t.append([b, v, 0, float(power)])
    if "+" in name:
        # Optional sensitivity. Reallocate some of the 2113 cushion to existing sites.
        # e.g. +7390x30-8159x15 adds 0.30 and 0.15 MW at these buses.
        shifts = {
            b: Decimal(v.replace("m", "-")) / 100
            for b, v in (x.split("x") for x in name.split("+")[1].split("-"))
        }
        assert set(added) == {"2113"} and set(shifts) <= {r[0] for r in t[:-1]}
        shifts["2113"] = -sum(shifts.values())
        for row in t:
            row[3] = float(Decimal(str(row[3])) + shifts.get(row[0], 0))
    assert sum(s[1] for s in t) == 1500
    assert abs(sum(Decimal(str(s[3])) for s in t) - Decimal("1504.20")) < Decimal(
        "0.00000001"
    )
    assert all(s[3] >= s[1] > 0 for s in t)
    return t


def run(names, numbers, workers):
    DEST.mkdir(exist_ok=True, parents=True)
    items = []
    for f in fields(numbers):
        for n in names:
            t = plan(n)
            if read_case(DEST, n, t, f)[1] != "ok":
                items.append((n, t, f, str(DEST), dict(OPTIONS, strict=True)))
    print("pending", len(items), flush=True)
    bad = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tasks = {ex.submit(worker, a): (a[0], a[2]["id"]) for a in items}
        for i, fut in enumerate(as_completed(tasks), 1):
            value = fut.result()
            print(i, round(monotonic() - start, 1), *tasks[fut], value, flush=True)
            if isinstance(value, str):
                bad.append((tasks[fut], value))
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("names", nargs="+")
    p.add_argument("--ids", nargs="+", type=int)
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    run(a.names, a.ids, a.workers)
