"""Five fixed W3S2 rival lineups. Run from the team root. No submission writes."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from pathlib import Path
from time import monotonic

from w3s2_grid import NATIVE, OUT, ROOT, S1, read
from w3s2_rebalance import BASE, OPTIONS, REF, candidates, scenarios, worker
from w3s2_results import write_csv

LIVE = OUT / "live"
LABELS = [
    "Returning bidders",
    "Low-price rush",
    "Capacity rush",
    "Diversified rivals",
    "Extra battery stress",
]
IDS = [
    "live_01_returning",
    "live_02_price",
    "live_03_capacity",
    "live_04_diversified",
    "live_05_extra",
]
NAMES = [
    "Ten sites",
    "Three sites",
    "Five sites",
    "75% storage",
    "Peak host A",
    "Peak host B",
    "Flexible A",
    "Flexible B",
    "Self-powered",
]
# Illustrative prior gaps in millions. Report all-level W3S2 scores as well.
GAPS_M = [1, 2000, 250, 0, 8206, 8500, 17000, 5000, 45400]


def equal(buses, pct=100, extra=0):
    buses = buses.split() if isinstance(buses, str) else buses
    size = 1500 // len(buses)
    assert len(set(buses)) == len(buses) and size * len(buses) == 1500
    return [[b, size, 0, round(size * pct / 100 + extra, 6)] for b in buses]


def fields():
    path = OUT / "diversity"
    geo = json.loads((path / "initial.json").read_text())
    top = [x[0] for x in geo["three_cap"]]
    regions = [x[0] for x in geo["areas"]]
    overlap = read(path / "overlap.csv")

    def ranking(key):
        return [
            r["bus"]
            for r in sorted([r for r in overlap if r[key]], key=lambda r: int(r[key]))
        ]

    flow = ranking("electrical")
    econ = ranking("economic")
    price = read(path / "lmp/buses.csv")

    def cheap(n):
        return [
            x["bus"]
            for x in sorted(price, key=lambda x: int(x["rank"]))
            if float(x["peak_screen_mw"]) >= 1500 / n
        ][:n]

    prev = [
        x["bus_id"]
        for x in read(
            ROOT / "analysis/week2/results/submission2/winner_study/likely_sites.csv"
        )
    ]
    assert len(prev) == len(flow) == len(econ) == len(top) == 10

    def replay(j):
        return [x["bus_id"] for x in read(S1 / f"inputs/team-{j:03}.csv")]

    # A non-grid ninth rival preserves class size with no new net demand.
    control = [["6161", 1500, 1500, 0]]
    returning = [
        equal(replay(7)),
        equal(replay(4)),
        equal(replay(5)),
        equal(prev, 75),
        equal("8060"),
        equal("8129 2113", 75),
        equal(replay(8), 85),
        equal(regions, 90),
        control,
    ]
    low = [
        equal(cheap(10)),
        equal("1061 3141 7079"),
        equal("1041 3038 3085 7150 1047"),
        equal(top, 75),
        equal("8060"),
        equal("8129 2113", 75),
        equal(cheap(15), 50),
        equal(econ, 90),
        control,
    ]
    capacity = [
        equal(top),
        equal("8061 5049 2113"),
        equal("8057 8126 2021 8112 2002"),
        equal(prev, 75),
        equal("8060"),
        equal("8061 8129 5049", 100),
        equal(regions, 95),
        equal("7079 1047 7150 6076 8159", 85),
        control,
    ]
    balanced = [
        equal(econ),
        equal("1047 7079 6076"),
        equal("7150 7390 2091 8159 1053"),
        equal(top, 75),
        equal("8060 8112"),
        equal("8129 5049 2113", 85),
        equal(regions, 90),
        equal(flow),
        control,
    ]
    extra = deepcopy(balanced)
    extra[7] = equal(flow, extra=1)
    out = [
        {
            "id": sid,
            "family": label,
            "teams": teams,
            "gaps": [g * 1e6 for g in GAPS_M],
            "nearest": 3,
        }
        for sid, label, teams in zip(
            IDS, LABELS, [returning, low, capacity, balanced, extra], strict=True
        )
    ]
    check(out)
    return out


def check(fs):
    universe = {x["bus_id"] for x in read(NATIVE / "bus.csv")}
    hosts = {
        x["bus"]
        for x in read(OUT / "diversity/geography.csv")
        if int(x["overall"]) <= 13
    }
    prior8 = {x["bus_id"] for x in read(S1 / "inputs/team-008.csv")}
    for i, f in enumerate(fs):
        ts = f["teams"]
        assert (
            len(ts) == len(f["gaps"]) == 9
            and min(f["gaps"]) == f["gaps"][f["nearest"]] == 0
        )
        assert [len(t) for t in ts[:4]] == [10, 3, 5, 10]
        for j, t in enumerate(ts):
            assert len({s[0] for s in t}) == len(t)
            assert sum(s[1] for s in t) == 1500
            assert all(
                b in universe and l > 0 and g == (l if j == 8 else 0) and p >= 0
                for b, l, g, p in t
            )
            if j < 3:
                assert all(p == l for b, l, g, p in t)
            if j == 3:
                assert all(p == l * 0.75 for b, l, g, p in t)
            if j in [4, 5]:
                assert 1 <= len(t) <= 3 and {s[0] for s in t} <= hosts
            if i == 4 and j == 7:
                assert all(p == l + 1 and b not in prior8 for b, l, g, p in t)
            else:
                assert all(p <= l - g for b, l, g, p in t)
    assert fs[3]["teams"][:7] == fs[4]["teams"][:7]
    assert [s[:3] for s in fs[3]["teams"][7]] == [s[:3] for s in fs[4]["teams"][7]]
    assert fs[3]["teams"][8] == fs[4]["teams"][8]


def plans():
    data = read(OUT / "choices/rebalance_1495/team07_week3_sub2.csv")
    proposal = [
        [
            x["bus_id"],
            float(x["connection_capacity_mw"]),
            float(x["generator_capacity_mw"]),
            float(x["storage_power_mw"]),
        ]
        for x in data
    ]
    assert proposal == candidates()["pair2"]
    return {"split_1495": proposal, "protected_1515": REF, "original_1495": BASE}


def earlier():
    return scenarios("development") + scenarios("mixed")


def portfolio():
    main = fields()
    return {
        "five": main,
        "capped": earlier() + main[:4],
        "all": earlier() + main,
        "earlier": earlier(),
    }


def save(dest, fs, bids):
    dest.mkdir(exist_ok=True, parents=True)
    for name, obj in (("fields", fs), ("bids", bids)):
        path = dest / (name + ".json")
        if path.exists() and json.loads(path.read_text()) != obj:
            raise ValueError(f"Different input in {path}. Choose a fresh directory.")
        path.write_text(json.dumps(obj, indent=1))
    write_csv(
        dest / "rivals.csv",
        [
            {
                "scenario": f["id"],
                "rival": "R" + str(j),
                "profile": NAMES[j - 1]
                if f["id"].startswith(("live_", "vary_"))
                else f["family"],
                "sites": len(t),
                "bus_id": b,
                "load_mw": l,
                "generator_mw": g,
                "battery_mw": p,
                "battery_mwh": 4 * p,
                "starting_gap_m": f["gaps"][j - 1] / 1e6,
            }
            for f in fs
            for j, t in enumerate(f["teams"], 1)
            for b, l, g, p in t
        ],
    )


def run(dest, fs, bids, workers):
    save(dest, fs, bids)
    start = monotonic()
    bad = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        jobs = {
            ex.submit(worker, (n, t, f, str(dest), OPTIONS)): (f["id"], n)
            for f in fs
            for n, t in bids.items()
        }
        for future in as_completed(jobs):
            result = future.result()
            print(round(monotonic() - start, 2), *jobs[future], result, flush=True)
            if isinstance(result, str):
                bad.append(jobs[future])
    if bad:
        raise RuntimeError(bad)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--output", type=Path, default=LIVE)
    ap.add_argument(
        "--suite", choices=["five", "capped", "all", "earlier"], default="five"
    )
    ap.add_argument(
        "--bids",
        type=Path,
        help="Optional mapping from names to lists of [bus, load, generator, battery MW].",
    )
    args = ap.parse_args()
    run(
        args.output,
        portfolio()[args.suite],
        json.loads(args.bids.read_text()) if args.bids else plans(),
        args.workers,
    )
