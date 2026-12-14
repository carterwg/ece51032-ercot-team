"""Fixed 8-site bid. Set selected storage to 75% and replay the same nine rivals."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic

from w3s2_copy1505 import BY_ID, FIELDS, OPTIONS, OURS, OUT, worker
from w3s2_results import read_case

ROOT = OUT / "select75"
DATA = ROOT / "cases"
BUSES = tuple(b for b, *_ in OURS)
SINGLES = tuple(1 << i for i in range(len(BUSES)))
ALL = sum(SINGLES)
PROTECTED = {"6076", "7079", "7390", "2113"}
FLEX = sum(m for m, b in zip(SINGLES, BUSES, strict=True) if b not in PROTECTED)
COMBINATIONS = tuple(m for m in range(1, ALL + 1) if m & FLEX == m and m not in SINGLES)
assert len(COMBINATIONS) == 11
ORDER = [194, 168, 210, 213, 175, 180, 202, 190, 196, 211, 212]
ORDER += [j for j in FIELDS if j not in ORDER]
assert len(set(ORDER)) == len(ORDER) == 46
assert all(
    min(f["gaps"]) == f["gaps"][f["nearest"]] == 0 and len(f["teams"]) == 9
    for f in BY_ID.values()
)


def label(mask):
    return (
        "_".join(b for b, v in zip(BUSES, SINGLES, strict=True) if mask & v)
        or "original"
    )


def plan(mask):
    assert 0 <= mask <= ALL
    return [
        [b, c, g, c * 0.75 if mask & v else p]
        for (b, c, g, p), v in zip(OURS, SINGLES, strict=True)
    ]


def job(mask, idx):
    return (
        "s" + str(mask),
        plan(mask),
        BY_ID[idx],
        str(DATA),
        dict(OPTIONS, strict=True),
    )


def read(mask, idx):
    j = job(mask, idx)
    return read_case(DATA, *j[:3])


def run(masks, workers):
    DATA.mkdir(parents=True, exist_ok=True)
    priorities = (
        [196, 201, 180, 194, 200, 187, 172, 181, 173, 175, 198]
        if all(m in COMBINATIONS for m in masks)
        else []
    )
    ordering = priorities + [i for i in ORDER if i not in priorities]
    jobs = [(m, i) for i in ordering for m in masks if read(m, i)[1] != "ok"]
    print("solving", len(jobs), "cases", masks, flush=True)
    start = monotonic()
    failures = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tasks = {pool.submit(worker, job(m, i)): (m, i) for m, i in jobs}
        for n, ft in enumerate(as_completed(tasks), 1):
            m, i = tasks[ft]
            answer = ft.result()
            print(n, round(monotonic() - start, 2), label(m), i, answer, flush=True)
            if isinstance(answer, str):
                failures.append((m, i, answer))
    if failures:
        raise RuntimeError(failures)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("masks", nargs="*", type=int, default=list(SINGLES))
    cli.add_argument("--workers", type=int, default=8)
    cli.add_argument("--combinations", action="store_true")
    args = cli.parse_args()
    run(list(COMBINATIONS) if args.combinations else args.masks, args.workers)
