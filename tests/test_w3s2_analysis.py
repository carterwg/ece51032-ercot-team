"""Decision-rule and release checks independent of the solver."""

import csv
from decimal import Decimal
from pathlib import Path

from analysis.week3.w3s2_fields import fields
from analysis.week3.w3s2_results import ranking, stats, variants


def test_outright_and_boundary_ties():
    gaps = [0] * 9
    result = ranking([100, 100] + [0] * 8, gaps)
    assert result["tied_first"] == 1 and result["win"] == 0 and result["severe"] == 0
    result = ranking([100, 103, 102, 100] + [0] * 6, gaps)
    assert (result["rank_best"], result["rank_worst"], result["boundary"]) == (3, 4, 1)
    assert ranking([100, 103, 102, 101] + [0] * 6, gaps)["severe"] == 1
    assert ranking([100, 100.011] + [0] * 8, gaps)["rank_best"] == 2
    assert ranking([100, 99.989] + [0] * 8, gaps)["win"] == 1


def test_two_for_one_and_unresolved():
    def sample(s):
        r = ranking([100] + [s] * 9, [0] * 9)
        return {
            **r,
            "full": True,
            "award": 1500,
            "cut": 0,
            "battery": 0,
            "gen": 0,
            "score": 100,
            "bill": 0,
            "cost": 0,
        }

    a, b = sample(90), sample(110)
    assert stats([a, a, b], 3)["J"] == 0
    missing = stats([a, a, b], 4)
    assert missing["J_lo"] == -0.5 and missing["J_hi"] == 0.25
    assert missing["full_lo"] == 0.75 and missing["full_hi"] == 1
    assert stats([], 3)["J"] is None


def test_prior_gap_and_identity():
    f = fields("dev", 1)[0]
    conditions = dict(variants(f))
    assert len(conditions) == 17
    scores = [0] * 10
    scores[f["nearest"] + 1] = 400_000
    assert ranking(scores, conditions["baseline"])["rank_best"] == 2
    assert ranking(scores, conditions["lead_500000"])["win"] == 1
    for i in range(9):
        assert conditions[f"nearest_{i + 1}"][i] == 0
    assert conditions["w3s2_only"] == [0] * 9


def test_selected_csv():
    root = Path(__file__).resolve().parents[1]
    week = root / "submissions/week3"

    def read(file):
        with file.open(newline="") as f:
            return list(csv.DictReader(f))

    old = read(week / "team07_week3_sub1.csv")
    new = read(week / "team07_week3_sub2.csv")
    assert len({r["site_id"] for r in old + new}) == len(old + new)
    assert len({r["bus_id"] for r in new}) == len(new)
    assert sum(Decimal(r["connection_capacity_mw"]) for r in new) == 1500
    assert all(r["team_id"] == "team07" and Decimal(r["generator_capacity_mw"]) == 0 for r in new)
    for r in new:
        assert Decimal(r["storage_energy_mwh"]) == 4 * Decimal(r["storage_power_mw"])
