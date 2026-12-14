"""Replay the inferred W2S2 winner alongside our W3S2 1,504.20 MW strategy."""

import argparse
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from math import fsum

from w3s2_grid import OUT, ROOT, read
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case
from w3s2_trim import FS, plan
from w3s2_trim import OUT as TRIM

BID = "U20_1047x40_7077x84_7079x100_7390x78_8159x43_2091x15"
OURS = plan(BID)
DEST = OUT / "rival_replay_1504p2"
W2 = ROOT / "analysis/week2/results/submission2/winner_study"
W2BID = [
    [r["bus_id"], int(r["inferred_load_mw"]), 0, float(r["inferred_battery_mw"])]
    for r in read(W2 / "likely_sites.csv")
]
assert len(W2BID) == 10 and all(s[1:] == [150, 0, 112.5] for s in W2BID)
assert OURS == [
    [
        r["bus_id"],
        float(r["connection_capacity_mw"]),
        float(r["generator_capacity_mw"]),
        float(r["storage_power_mw"]),
    ]
    for r in read(OUT / "choices/trim_1504p2/team07_week3_sub2.csv")
]
assert fsum(s[3] for s in OURS) == 1504.2


def cases():
    # Only these two new bids. All W3S1 sites are still carried into dispatch.
    yield {
        "id": "pair",
        "family": "head_to_head",
        "teams": [W2BID],
        "gaps": [0],
        "nearest": 0,
    }
    # Optional full class replay uses inferred W2 awards as W3 requests.
    groups = defaultdict(list)
    for x in read(W2 / "possible_bus_splits.csv"):
        groups[x["group"]].append(
            [
                x["bus_id"],
                float(x["load_mw"]),
                float(x["generator_mw"]),
                float(x["storage_power_mw"]),
            ]
        )
    assert sorted(groups["Inferred winner"]) == sorted(W2BID)
    keys = [
        r["group"]
        for r in read(W2 / "possible_class_groups.csv")
        if r["group"] != "Team 07"
    ]
    assert len(keys) == 9 and keys[0] == "Inferred winner"
    yield {
        "id": "awards",
        "family": "w2_awards",
        "teams": [W2BID] + [groups[g] for g in keys[1:]],
        "gaps": [0] * 9,
        "nearest": 0,
        "labels": keys,
    }
    # Keep the other eight bids and the original prior gaps in each case.
    for f in FS:
        c = deepcopy(f)
        j = c["nearest"]
        assert c["gaps"][j] == 0
        c["teams"][j] = W2BID
        assert sum(sorted(t) == sorted(W2BID) for t in c["teams"]) == 1
        yield c

    # Also replace the winning bid in each of our four cumulative losses.
    # If that was the closest challenger, the main panel already covers it.
    for f in FS:
        r, status = read_case(TRIM, BID, OURS, f)
        assert status == "ok"
        if r["first"]:
            continue
        j = max(range(9), key=lambda i: r["scores"][i + 1] - f["gaps"][i])
        if j != f["nearest"]:
            c = deepcopy(f)
            c["id"] = "swap_" + f["id"]
            c["nearest"] = j
            c["teams"][j] = W2BID
            c["gaps"][j] = 0
            yield c


def replay(f):
    if f["id"].startswith(("holdout", "live")) and f == next(
        x for x in FS if x["id"] == f["id"]
    ):
        return TRIM, BID
    return DEST, "repeat"


def lookup(f):
    loc, key = replay(f)
    r, status = read_case(loc, key, OURS, f)
    assert status == "ok", (f["id"], status)
    return r


def run(workers):
    DEST.mkdir(parents=True, exist_ok=True)
    fields = list(cases())
    assert len(fields) == 52
    jobs = []
    for f in fields:
        loc, key = replay(f)
        if loc == TRIM:
            lookup(f)
            continue
        if read_case(loc, key, OURS, f)[1] == "ok":
            continue
        jobs.append((key, OURS, f, str(loc), dict(OPTIONS, strict=True)))
    (DEST / "fields.json").write_text(json.dumps(fields, indent=1))
    errors = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tasks = {ex.submit(worker, job): job[2]["id"] for job in jobs}
        for i, future in enumerate(as_completed(tasks), 1):
            value = future.result()
            print(i, tasks[future], value, flush=True)
            if isinstance(value, str):
                errors.append((tasks[future], value))
    if errors:
        raise RuntimeError(errors)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=6)
    run(cli.parse_args().workers)
