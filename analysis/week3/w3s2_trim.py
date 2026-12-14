"""Matched W3S2 trial of site-level battery increments in MW. No submission writes."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from decimal import Decimal
from time import monotonic

from w3s2_live import LIVE, portfolio
from w3s2_live_sensitivity import controls
from w3s2_rebalance import OPTIONS, REF, worker

OUT = LIVE.parent / "trim"
FS = json.loads((LIVE / "all_fields.json").read_text())
assert len(FS) == 47 and FS == portfolio()["all"]
assert len({f["id"] for f in FS}) == 47
assert all(f["gaps"][f["nearest"]] == min(f["gaps"]) == 0 for f in FS)
HOT = [46, 45, 36, 16, 22, 29, 30, 41, 43, 5, 26]


def plan(name):
    # Each integer suffix is a hundredth of a MW. U is uniform, F freezes 1041.
    parts = name.split("_")
    m = parts[0]
    b = int(m[1:]) if len(m) > 1 else 0
    assert m[0] in ("U", "F")
    add = {bus: b for bus, *_ in REF}
    if m[0] == "F":
        add["1041"] = 100
    for s in parts[1:]:
        bus, amount = s.split("x")
        assert bus in add
        add[bus] = int(amount)
    t = [
        [bus, c, 0, float(Decimal(c) + Decimal(add[bus]) / 100)] for bus, c, g, p in REF
    ]
    assert sum(s[1] for s in t) == 1500 and all(s[3] >= s[1] for s in t)
    return t


def description(name):
    if "_" not in name and name.startswith("U"):
        return f"Uniform +{int(name[1:]) / 100:.2f} MW"
    return f"Targeted, 1041 at {plan(name)[7][3]:.2f} MW"


assert plan("U100") == controls()["buffer_1509"]
assert plan("F50") == controls()["buffer_1505"]


def run(names, ids, workers):
    OUT.mkdir(exist_ok=True, parents=True)
    order = [*HOT, *[j for j in range(47) if j not in HOT]]
    tasks = [
        (nm, plan(nm), FS[j], str(OUT), OPTIONS)
        for j in order
        if not ids or j in ids
        for nm in names
    ]
    bad = []
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        wait = {ex.submit(worker, a): a for a in tasks}
        for i, fut in enumerate(as_completed(wait), 1):
            nm, _t, f, *_ = wait[fut]
            result = fut.result()
            print(i, round(monotonic() - start, 1), nm, f["id"], result, flush=True)
            if isinstance(result, str):
                bad.append((nm, f["id"]))
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("names", nargs="+")
    a.add_argument("--ids", nargs="+", type=int)
    a.add_argument("--workers", type=int, default=6)
    v = a.parse_args()
    run(v.names, v.ids, v.workers)
