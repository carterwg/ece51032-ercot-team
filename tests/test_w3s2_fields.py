"""The scenario fixtures should be reproducible before any optimization starts."""

import csv
import json
from collections import Counter

from analysis.week3.w3s2_fields import FAMILIES, GRID, fields, stress


def test_reproducible_independent_panels():
    dev, holdout = (fields(stage, 100) for stage in ("dev", "holdout"))
    assert fields("dev", 14) == dev[:14]
    assert fields("holdout", 14) == holdout[:14]
    panel = dev + holdout
    assert len({f["id"] for f in panel}) == len(panel)
    # Ignore team order and site order to detect repeated rival combinations.
    key = lambda f: json.dumps(sorted(sorted(t) for t in f["teams"]))
    assert len({key(f) for f in panel}) == len(panel)
    for group in (dev, holdout):
        counts = Counter(f["family"] for f in group)
        assert set(counts) == set(FAMILIES)
        assert max(counts.values()) - min(counts.values()) <= 1
        assert any(p > c for f in group for team in f["teams"] for _, c, _, p in team)


def test_fields_and_assumed_standings():
    with (GRID / "bus.csv").open() as f:
        buses = {r["bus_id"] for r in csv.DictReader(f)}
    ref = [["1048", 750, 0, 375], ["7080", 750, 0, 750]]
    for field in fields("dev", 100) + fields("holdout", 100) + stress(ref):
        assert len(field["teams"]) == len(field["gaps"]) == 9
        assert field["gaps"][field["nearest"]] == 0
        assert field["gaps"].count(0) == 1
        assert 2 <= sum(g < 1e9 for g in field["gaps"]) <= 4
        for team in field["teams"]:
            assert all(b in buses and c > 0 and 0 <= g <= c and p >= 0 for b, c, g, p in team)
            assert sum(site[1] for site in team) == 1500
            assert len({site[0] for site in team}) == len(team)


def test_stress_only_changes_the_designated_rivals():
    ref = [["1048", 750, 0, 375], ["7080", 750, 0, 750]]
    base, *shocks = stress(ref)
    assert base["family"] == "stress_control"
    i = base["nearest"]
    for f in shocks:
        assert f["gaps"] == base["gaps"]
        changed = {j for j in range(9) if f["teams"][j] != base["teams"][j]}
        assert i in changed
        assert len(changed) == (2 if f["family"] == "stress_two_copies" else 1)
        if f["family"] == "stress_neighbor":
            assert f["teams"][i] == [["1047", 1500, 0, 1500]]
