"""Recalculate scores for the exact bid at fixed simulated awards and settlement prices.
Check every team's capital and fuel costs using course scoring inputs. Rebuild
team07's bill from 120 hours of purchases. Rival bills come from the simulation.
"""

import csv
import json
from decimal import Decimal
from math import fsum

from ercot_game.batch_evaluation import load_scoring_rules
from ercot_game.csv_submission import TEAM_GENERATOR_COST_CURVE
from w3s2_rebalance import DEST, candidates, scenarios
from w3s2_rebalance_report import GROUPS
from w3s2_results import ranking, read_case, write_csv
from w3s2_validate import RULES


def check():
    rules = load_scoring_rules(RULES)
    weights = [rules.weight_for(h) for h in range(120)]
    fuel = fsum(x * y for x, y in TEAM_GENERATOR_COST_CURVE) * fsum(weights)
    value = fsum(x * y for x, y in zip(weights, rules.it_value_per_mwh, strict=True))
    pack = rules.storage_capital_cost_per_mw + 4 * rules.storage_capital_cost_per_mwh
    path = DEST.parent / "choices" / "rebalance_1495" / "team07_week3_sub2.csv"
    assert json.loads(path.with_suffix(".csv.check.json").read_text())["valid"]
    with path.open() as stream:
        sites = list(csv.DictReader(stream))
    keys = [
        "connection_capacity_mw",
        "generator_capacity_mw",
        "storage_power_mw",
        "storage_energy_mwh",
    ]
    assert [sum(Decimal(s[k]) for s in sites) for k in keys] == [1500, 0, 1495, 5980]
    bid = [[s["bus_id"], *[float(s[k]) for k in keys[:3]]] for s in sites]
    assert bid == candidates()["pair2"]
    rows = []
    for group in GROUPS:
        for f in scenarios(group):
            r, status = read_case(DEST / group, "pair2", bid, f)
            assert status == "ok"
            ours = fsum(
                w * fsum(p * q for p, q in zip(ps, qs, strict=True))
                for w, ps, qs in zip(weights, r["price"], r["purchases"], strict=True)
            )
            scores = []
            for team, alpha, bill in zip(
                [bid] + f["teams"], r["alphas"], r["bills"], strict=True
            ):
                c, g, p = [
                    fsum(site[k] * a for site, a in zip(team, alpha, strict=True))
                    for k in [1, 2, 3]
                ]
                scores.append(
                    c * (value - rules.site_cost_per_mw)
                    - p * pack
                    - g * (fuel + rules.generator_capital_cost_per_mw)
                    - bill
                )
            errors = max(abs(a - b) for a, b in zip(scores, r["scores"], strict=True))
            assert errors < 0.01 and abs(ours - r["bill"]) < 2
            scores[0] += r["bill"] - ours
            result = ranking(scores, f["gaps"])
            assert (result["rank_best"], result["win"], result["severe"]) == (
                r["rank"],
                r["first"],
                r["severe"],
            )
            rows.append(
                {
                    "panel": group,
                    "field": f["id"],
                    "rank": result["rank_best"],
                    "margin_usd": result["margin"],
                    "max_scoring_error_usd": errors,
                    "bill_error_usd": abs(ours - r["bill"]),
                }
            )
    assert len(rows) == 98
    write_csv(DEST / "score_checks.csv", rows)
    print(
        len(rows),
        "checks passed. Maximum absolute difference in score and bill in dollars",
        max(r["max_scoring_error_usd"] for r in rows),
        max(r["bill_error_usd"] for r in rows),
    )


if __name__ == "__main__":
    check()
