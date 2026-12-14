"""Symmetry check for repeated identical bids and adjudication of difficult allocation ties.

Identical copies of a site can use a common fraction at the tie-break optimum.
Averaging their hourly schedules preserves feasibility and improves any unequal
fractions under the strictly convex weighted cut objective. Group the identical
sites for allocation only. Recheck every dispatch with all original bidders.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic
from unittest.mock import patch

import numpy as np
import w3s2_campaign as campaign
from w3s2_copy1505 import DEST, OURS, cases, read_case
from w3s2_grid import Study, allocation
from w3s2_one_centered import centered
from w3s2_review import verify

CHECK = DEST / "grouped"


def grouped(s, days=(4,), force=False, verbose=False):
    assert not force

    def qualifies(j, t):
        use = s.owner[s.new] == j
        return (
            t == OURS
            and not np.any(s.cap_prior[use])
            and not any(k in s.shared for k in np.flatnonzero(use))
        )

    ids = [j for j, t in enumerate(s.teams) if qualifies(j, t)]
    assert ids[0] == 0
    rest = set(ids[1:])
    if rest:
        teams = [t if j not in rest else [] for j, t in enumerate(s.teams)]
        v = Study(teams, s.strict)
        n = len(OURS)
        assert np.array_equal(v.new[:n], np.arange(n))
        for vec in (v.c, v.p, v.net, v.w, v.sp):
            vec[:n] *= len(ids)
        assert abs(v.w.sum() - s.w.sum()) < 1e-5 and abs(v.sp.sum() - s.sp.sum()) < 1e-5
    else:
        v = s
    try:
        a, best = allocation(v, days=days, verbose=verbose)
    except RuntimeError:
        a, best = centered(v, days=days, verbose=verbose)
    s.tie_gap = v.tie_gap
    complete = np.concatenate(
        [a[v.owner == (0 if j in rest else j)] for j in range(len(s.teams))]
    )
    assert abs(complete @ s.w - a @ v.w) < 1e-5 and len(complete) == len(s.bus)
    return complete, best


def solve(j):
    name, t, f, _, opt = j
    with patch.object(campaign, "allocation", grouped):
        r = campaign.job((name, t, f, str(CHECK), opt))
    if "error" in r:
        return r["error"].splitlines()[-1]
    verify(r)
    return round(r["award"], 4)


def trials(study):
    if study == "near_retry":
        from w3s2_copy1505 import DATA
        from w3s2_copy1505_spread import cases as alternatives

        for j in alternatives("near"):
            if read_case(DATA, *j[:3])[1] != "ok":
                yield j
        return
    if study == "pool":
        from w3s2_copy1505_spread import cases as different

        yield from different("pooled")
    elif study == "missing":
        from w3s2_copy1505 import DATA

        for kind in ("mirror", "alone", "copy1", "copy2"):
            for j in cases(kind):
                if read_case(DATA, *j[:3])[1] != "ok":
                    yield j
    else:
        yield from cases(study)


def run(studies, n):
    CHECK.mkdir(exist_ok=True, parents=True)
    missing = {}
    for st in studies:
        for j in trials(st):
            if read_case(CHECK, *j[:3])[1] != "ok":
                missing[(j[0], j[2]["id"])] = j
    print("Tasks", len(missing), flush=True)
    start = monotonic()
    with ProcessPoolExecutor(max_workers=n) as p:
        tasks = {p.submit(solve, j): k for k, j in missing.items()}
        for i, ft in enumerate(as_completed(tasks), 1):
            print(i, round(monotonic() - start, 1), *tasks[ft], ft.result(), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("studies", nargs="+")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    run(args.studies, args.workers)
