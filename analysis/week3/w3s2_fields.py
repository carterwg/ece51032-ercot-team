"""Deterministic, synthetic W3S2 rival bids, unrelated to team07's choice.

Run from the repository root, e.g.
    .venv/bin/python analysis/week3/w3s2_fields.py holdout 14
No simulation is performed. Sites are [bus, connection MW, must-run MW,
battery MW]. Use 4 MWh per battery MW. Absolute frequencies are a design
choice, not probabilities. The holdout uses fresh seeds and the same mix.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from copy import deepcopy
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GRID = ROOT / "ercot-connection-game/data/processed/activsg2000_representative_v1"
PUBLIC = ROOT / "submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv"
SEEDS = {"dev": 101, "holdout": 877, "stress": 463}
FAMILIES = ("historical", "storage", "low_price", "hosting", "dispersed", "generation", "optimized")

# First 13 individual W3S2 peak hosts, followed by alternatives. The correlated
# buses in the same pocket can be popular even though their limits don't add.
HOSTS = "8061 8057 8060 8129 8126 8130 8131 5049 2113 2021 8127 8112 2002".split()
POCKETS = [
    s.split()
    for s in (
        "8057 8060 8061",
        "8129 8126 8130 8131 8127 5049",
        "2113 2021 2002 2101",
        "2011 2054 2127 1079",
        "5033 5179 5015 5358",
        "6161 6197 6239 6141",
        "1047 1048 1087 1058",
        "7076 7080 7081 7079",
        "7209 7204 7422 7320",
        "8082 8155 8067 8043",
        "3050 4146 3045 3058",
    )
]
# Far West and Coast locations from W3S1 tested layouts and the 300 MW
# price screen in runs/w3s1-bruteforce/bus_metrics_final.csv. They may now
# be expensive or constrained. Never screen cases using our resulting awards.
PRICE = "1047 1048 1087 1058 1069 7076 7079 7080 7081 7082 7209 7204 7211 7422 7320 3018 3050 4146 7341 1033 1081".split()
# Frozen examples from inferred W3S1 inputs 004-009. Ownership is uncertain.
REPLAY = [
    ("2002 6107 8082", [500] * 3),
    ("1079 5236 8082 3041 6038", [600, 500, 200, 100, 100]),
    ("8155 5131 5179 6036 6333 7422", [750] + [150] * 5),
    ("1071 2011 2096 4195 5018 5055 5279 5358 5380 8067", [150] * 10),
    ("1081 2127 3058 3088 5063 5164 5204 5317 5322 6254 7018 7042 7186 8057 8067", [100] * 15),
    (
        "1033 1047 3018 3050 4014 4146 6004 6056 6066 6161 6197 6239 7076 7341 8043",
        [75, 125, 50, 225, 75, 225, 50, 75, 50, 75, 75, 75, 75, 200, 50],
    ),
]


@lru_cache(None)
def _sources():
    with PUBLIC.open() as f:
        rows = list(csv.DictReader(f))
    history = [x["bus_id"] for x in rows if float(x["grid_load_mw"]) >= 50]
    generators = [x["bus_id"] for x in rows if float(x["generator_mw"]) > 0]
    ratios = {
        x["bus_id"]: min(1.5, float(x["storage_power_mw"]) / float(x["grid_load_mw"]))
        for x in rows
        if x["bus_id"] in history
    }
    return history, generators, ratios


def _layout(rng, style):
    history, generators, _ = _sources()
    if style == "replay":
        locations, sizes = rng.choice(REPLAY)
        return list(zip(locations.split(), sizes))
    if style == "optimized":
        candidates = rng.sample(POCKETS, rng.choice([3, 5, 6, 10]))
        buses = [rng.choice(group) for group in candidates]
        if len(buses) == 6:
            return list(zip(buses, [750] + [150] * 5))
    elif style == "low_price":
        buses = rng.sample(PRICE, rng.choice([5, 6, 10, 15]))
    elif style == "hosting":
        buses = rng.sample(HOSTS, rng.choice([1, 2, 3, 5]))
    elif style == "dispersed":
        buses = rng.sample(history, rng.choice([10, 15, 25]))
    elif style == "generation":
        buses = rng.sample(generators, rng.choice([3, 5, 10]))
    else:
        buses = rng.sample(history, rng.choice([5, 10, 15]))
    return [(bus, 1500 // len(buses)) for bus in buses]


def _bid(rng, style, equipment):
    _, _, ratios = _sources()
    layout = _layout(rng, style)
    g = {"self": 1, "hybrid": 0.5}.get(equipment, 0)
    p = rng.choice(
        {
            "self": [0],
            "hybrid": [0.5, 0.75, 1],
            "light": [0, 0.1, 0.25, 0.5],
            "normal": [0.5, 0.67, 0.75, 0.75, 0.85, 1],
            "heavy": [0.85, 1, 1, 1, 1.1, 1.2],
            "optimized": [0.76, 0.83, 0.92, 1.01, 1.1, 1.2],
            "history": [1],
        }[equipment]
    )
    if equipment == "history":
        return [[b, c, 0, round(c * ratios[b], 4)] for b, c in layout]
    return [[b, c, c * g, round((c - c * g) * p, 4)] for b, c in layout]


def _draw(rng, family):
    # Base: two fully backed bids, one partial, one thin bid and five
    # storage-competitive bids. W2S2 had 3,700 MW private generation overall
    # and awarded 75%, 100%, and 120% battery blocks at multiple buses.
    gear = ["heavy", "normal", "history", "normal", "heavy", "light", "hybrid", "self", "self"]
    if family == "storage":
        gear = ["heavy"] * 5 + ["optimized", "normal", "normal", "hybrid"]
    elif family == "generation":
        gear = ["normal", "heavy", "history", "normal", "hybrid", "hybrid"] + ["self"] * 3
    elif family == "optimized":
        gear = ["optimized"] * 4 + ["heavy", "normal", "normal", "hybrid", "self"]
    elif family in ("low_price", "dispersed", "hosting"):
        gear = ["normal", "heavy", "normal", "heavy", "light", "normal", "hybrid", "hybrid", "self"]
    teams = []
    for i, equip in enumerate(gear):
        if equip == "self":
            style = "generation"
        elif equip == "history":
            style = "historical"
        elif i < 4 and family in ("low_price", "dispersed", "hosting", "optimized"):
            style = family
        elif family == "historical" and i < 6:
            style = rng.choice(["historical", "replay"])
        else:
            style = rng.choice(["historical", "replay", "hosting", "dispersed", "low_price", "optimized"])
        teams.append(_bid(rng, style, equip))
    return teams


def _standings(rng, teams, nclose):
    # Hypotheses, never observed rival totals. W2 placed two rivals level
    # with us. At least five were >=$8.206B back at the published median.
    # W3S1's replay has first through tenth separated by about $170M.
    # Vary which grid-dependent portfolios belong to nearby challengers.
    credible = [i for i, t in enumerate(teams) if sum(x[2] for x in t) == 0]
    near = rng.sample(credible, nclose)
    rest = [i for i in range(9) if i not in near]
    rng.shuffle(rest)
    # Generator-heavy bidders may be contenders, but more often represent
    # the bottom of W2 given their ten-year fuel costs.
    rest.sort(key=lambda i: sum(x[2] for x in teams[i]))
    amounts = [0, rng.choice([1, 5, 25, 100]), 250, 750][:nclose]
    amounts += [2_000, 5_000][nclose - 2 :] + [8_206, 8_500, 15_000, 17_000, 45_400]
    gaps = [0.0] * 9
    for idx, millions in zip(near + rest, amounts, strict=True):
        gaps[idx] = float(millions * 1_000_000)
    return gaps, near[0]


def fields(split, n):
    """Return a reproducible prefix, balanced over seven rival styles."""
    if split not in SEEDS or n < 0:
        raise ValueError("Expected dev, holdout or stress and a nonnegative count")
    out = []
    for i in range(n):
        rng = random.Random(f"w3s2-v1-{SEEDS[split]}-{i}")
        family = FAMILIES[i % len(FAMILIES)]
        teams = _draw(rng, family)
        rng.shuffle(teams)
        gaps, nearest = _standings(rng, teams, 2 + i % 3)
        out.append(dict(id=f"{split}_{i:03d}", family=family, teams=teams, gaps=gaps, nearest=nearest))
    return out


@lru_cache(None)
def _upstream():
    edges = defaultdict(list)
    with (GRID / "branch_limits.csv").open() as f:
        for r in csv.DictReader(f):
            if int(r["status"]):
                a, b = r["from_bus_id"], r["to_bus_id"]
                m = float(r["thermal_limit_mva"])
                edges[a].append((m, b))
                edges[b].append((m, a))
    return {b: max(group)[1] for b, group in edges.items()}


def stress(team):
    """Matched tests of copies, ratio changes and direct neighbors.

    First row is the control. Every shock modifies that same background.
    Pass one reference bid and reuse the resulting suite across finalists.
    """
    base = fields("stress", 1)[0]
    idx = base["nearest"]
    second = sorted(range(9), key=base["gaps"].__getitem__)[1]
    bus = str(max(team, key=lambda x: x[1])[0])
    upstream = _upstream()[bus]
    stronger = [[str(b), c, g, round(p + 0.05 * (c - g), 4)] for b, c, g, p in team]
    result = []
    for name, replacement, copy2 in [
        ("control", None, False),
        ("copy", team, False),
        ("two_copies", team, True),
        ("more_storage", stronger, False),
        ("same_bus", [[bus, 1500, 0, 1500]], False),
        ("neighbor", [[upstream, 1500, 0, 1500]], False),
        ("neighbor_oversized", [[upstream, 1500, 0, 1800]], False),
    ]:
        row = deepcopy(base)
        row.update(id=f"stress_{name}", family=f"stress_{name}")
        if replacement is not None:
            row["teams"][idx] = deepcopy(replacement)
        if copy2:
            row["teams"][second] = deepcopy(team)
        result.append(row)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SEEDS)
    parser.add_argument("n", type=int)
    args = parser.parse_args()
    print(json.dumps(fields(args.split, args.n), indent=2))
