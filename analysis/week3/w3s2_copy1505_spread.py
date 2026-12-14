"""Distinct bus controls and alternative buses in the original electrical corridors."""

import argparse
import json
import random
from copy import deepcopy
from functools import cache, lru_cache

from w3s2_copy1505 import BY_ID, CAPPED, DEST, FIELDS, LIVE, OURS, field, job, run
from w3s2_grid import OUT, read
from w3s2_results import write_csv

SEED = 51032
REG = OUT / "diversity"
GEO = {r["bus"]: r for r in read(REG / "geography.csv")}
HEAD = {b: float(v["headroom_mw"]) for b, v in GEO.items()}
AREA = {b: v["area"] for b, v in GEO.items()}
SIG = {
    r["bus"]: tuple(1.5 * float(v) for k, v in r.items() if k != "bus")
    for r in read(OUT.parent / "w3s2-siting/signed.csv")
}
LMP = {r["bus"]: float(r["mean_settlement_lmp"]) for r in read(REG / "lmp/buses.csv")}
assert set(GEO) == set(SIG) == set(LMP) and len(SIG) == 2000
OWN = {b for b, *_ in OURS}


@lru_cache(maxsize=250000)
def distance(a, b):
    return max(abs(u - v) for u, v in zip(SIG[a], SIG[b], strict=True))


def near():
    seq = []
    for b, c, _, p in OURS:
        j = min(
            (
                k
                for k in SIG
                if k not in OWN and k not in seq and AREA[k] == AREA[b] and HEAD[k] >= c
            ),
            key=lambda k: (distance(b, k), -HEAD[k], k),
        )
        seq.append(j)
    return seq


ALT = near()


@cache
def pool(c):
    return [
        k
        for k in sorted(SIG)
        if k not in OWN and HEAD[k] >= c and min(distance(k, b) for b in OWN) >= 3
    ]


def spread(seed):
    rng = random.Random(SEED + seed)
    sizes = [3, 4, 5, 5, 6, 6, 8, 10, 10]
    rng.shuffle(sizes)
    ratios = [1.0] * 9 if seed % 2 == 0 else [1.0] * 5 + [0.75, 0.85, 0.9, 0.95]
    rng.shuffle(ratios)
    ts = []
    used = set()
    for i, (n, r) in enumerate(zip(sizes, ratios, strict=True)):
        c = 1500 / n
        choices = [k for k in pool(c) if k not in used]
        sortby = [
            lambda b: LMP[b],
            lambda b: -HEAD[b],
            lambda b: LMP[b] - 0.002 * HEAD[b],
        ][(i + seed) % 3]
        shortlist = sorted(choices, key=sortby)
        chosen = []
        for _ in range(n):
            possible = []
            for b in shortlist:
                if all(distance(b, k) >= 3 for k in chosen):
                    possible.append(b)
                    if len(possible) == 20:
                        break
            chosen.append(rng.choice(possible))
        used.update(chosen)
        ts.append([[b, c, 0, round(c * r, 6)] for b in chosen])
    assert len(used) == sum(sizes)
    return {
        "id": f"spread_{seed:02}",
        "family": "Different electrical profiles",
        "teams": ts,
        "nearest": 0,
        "gaps": [0] * 9,
    }


def cases(study):
    if study in ("near", "nearcap", "partial", "equal"):
        for idx in FIELDS if study == "near" else LIVE:
            f = deepcopy(BY_ID[idx])
            team = deepcopy(CAPPED if study == "nearcap" else OURS)
            for j, s in enumerate(team):
                if study in ("near", "nearcap") or (study == "partial" and j % 2 == 0):
                    s[0] = ALT[j]
                if study == "equal":
                    s[1] = 187.5
                    s[3] = 188.125
            f["teams"][f["nearest"]] = team
            yield job(study, f)
    elif study in ("spread", "spread1", "spread2"):
        for seed in range(12):
            f = spread(seed)
            n = 0 if study == "spread" else int(study[-1])
            for i in range(n):
                f["teams"][i] = deepcopy(OURS)
            yield job(study, f)
    elif study == "pooled":
        for n in (1, 2, 9):
            for idx in FIELDS if n < 9 else [210]:
                f = field(idx, n)
                if not any(
                    i in (0, 1, 8) and t == OURS for i, t in enumerate(f["teams"])
                ):
                    continue
                name, t, g, folder, opts = job(f"pool{n}", f)
                yield (name, t, g, folder, {**opts, "strict": False})
    else:
        raise ValueError(study)


def save():
    DEST.mkdir(parents=True, exist_ok=True)
    write_csv(
        DEST / "alternative_buses.csv",
        [
            {
                "original_bus": b,
                "alternate_bus": j,
                "area": AREA[b],
                "mw": c,
                "power_mw": p,
                "peak_screen_mw": HEAD[j],
                "max_difference_mw_per_150_mw": round(distance(b, j), 6),
            }
            for (b, c, _, p), j in zip(OURS, ALT, strict=True)
        ],
    )
    (DEST / "spread_bids.json").write_text(
        json.dumps([spread(i) for i in range(12)], indent=1)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("groups", nargs="*")
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    save()
    if a.groups:
        run((t for name in a.groups for t in cases(name)), a.workers)
