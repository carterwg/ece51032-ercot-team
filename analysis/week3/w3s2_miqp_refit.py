"""One W3S1-style re-centering pass about an actual screened W3S2 MIQCP proposal."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic
from unittest.mock import patch

import numpy as np
import w3s2_miqp_model as engine
import w3s2_miqp_probe as probe
from w3s2_miqp_model import v
from w3s2_miqp_probe import BUSES, ROOT, design

DIR = ROOT / "refit"
ANCHOR = "flow_bill_4_0"
REFERENCE = json.loads((ROOT / "flow.json").read_text())[ANCHOR]
X0 = v(REFERENCE)
# All derivatives are balanced by adjusting the site's request at 2113.
STEPS = {
    "1041": 25,
    "3056": -25,
    "7190": -50,
    "6076": 25,
    "6102": 50,
    "7079": -100,
    "1047": 75,
    "2091": 50,
    "8159": -50,
    "1053": -75,
    "8155": -75,
    "6333": 50,
    "1081": 50,
    "2048": 50,
    "7341": 50,
    "7150": 50,
    "6067": 50,
    "7077": 25,
}
IDS = [173, 194, 196, 201, 209, 200, 187, 211, 182, 180]
KEYS = ["ref", *STEPS]


def bid(key):
    if key == "ref":
        return REFERENCE
    weights = {b: q for b, q, *_ in REFERENCE}
    weights[key] = weights.get(key, 0) + STEPS[key]
    weights["2113"] -= STEPS[key]
    return design(weights)


def path(k, i):
    return DIR / (str(i) + "_" + k + ".npz")


def sample(t):
    with patch.multiple(probe, DIR=DIR, bid=bid, STEPS=STEPS):
        return probe.one(t)


def run(n):
    DIR.mkdir(exist_ok=True, parents=True)
    tasks = [(k, i) for k in KEYS for i in IDS if not path(k, i).exists()]
    start = monotonic()
    with ProcessPoolExecutor(max_workers=n) as pool:
        req = {pool.submit(sample, t): t for t in tasks}
        for z, ft in enumerate(as_completed(req), 1):
            res = (
                ft.result()
                if ft.exception() is None
                else ("FAIL", repr(ft.exception()))
            )
            print(z, round(monotonic() - start, 1), *req[ft], res, flush=True)
    if any(not path(k, i).exists() for k, i in tasks):
        raise RuntimeError(
            "Some probes failed. Inspect the log and resume this command."
        )


def proposals():
    keys = [k for k in KEYS if all(path(k, i).exists() for i in IDS)]
    assert len(keys) == len(KEYS)
    for i in IDS:
        with np.load(path("ref", i)) as z:
            assert tuple(z["buses"]) == BUSES
    with patch.multiple(
        engine, BASE=X0, STEPS=STEPS, PROBES=KEYS, TRAIN=IDS, path=path
    ):
        jobs = []
        for mode in ("regret", "minimax", "rank", "bill", "mean", "bill_regret"):
            for j, (k, moved) in enumerate(((9, 150), (11, 150), (10, 225), (8, 200))):
                c = {"3056": 0, "7190": 0} if j in (1, 2) else {"3056": 25, "7190": 75}
                if j != 0:
                    c.update({"6076": 50, "7077": 0, "8159": 175})
                low = {"1041": 100, "2091": 75} if j in (2, 3) else {"1041": 75}
                jobs.append(
                    (
                        f"{mode}{j}",
                        {
                            "mode": mode,
                            "k": k,
                            "move": moved,
                            "radius": 100 if j < 2 else 125,
                            "mini": 25,
                            "lower": low,
                            "cap": c,
                        },
                    )
                )
        engine.run("pivot", 3, 100, jobs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--solve", action="store_true")
    args = parser.parse_args()
    if args.solve:
        proposals()
    else:
        run(args.workers)
