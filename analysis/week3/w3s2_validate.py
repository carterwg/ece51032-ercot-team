"""Independent W3S2 verification of fixed final awards with the course DCOPF.

Run from the team repository with .venv/bin/python analysis/week3/w3s2_validate.py
case.json, where the JSON contains 'teams' and 'alphas' as described in validate().
This validates feasibility and scores at the supplied awards, not their optimality.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from time import monotonic

from ercot_game.batch_evaluation import capped_lmp, load_scoring_rules
from ercot_game.csv_submission import TEAM_GENERATOR_COST_CURVE
from tools.activsg2000 import dcopf

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "ercot-connection-game/data"
GRID = DATA / "processed/activsg2000_representative_v1"
RULES = DATA / "teaching/dispatch_scoring_rules_representative_v1.json"
REPLAY = ROOT / "analysis/week3/w3s2_carryover"
HOURS = 120


def _rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def _carryover():
    """Check the inferred S1 sites against every rounded public bus total."""
    published = _rows(REPLAY / "official_bus_totals.csv")
    expected = {r["bus_id"]: r for r in published}
    totals = defaultdict(lambda: [Decimal(0)] * 4)
    sites = [[] for _ in range(10)]
    for i in range(10):
        for r in _rows(REPLAY / "inputs" / f"team-{i:03d}.csv"):
            bus = r["bus_id"]
            c, g, p, e = (
                Decimal(r[k])
                for k in (
                    "connection_capacity_mw",
                    "generator_capacity_mw",
                    "storage_power_mw",
                    "storage_energy_mwh",
                )
            )
            if not 0 <= g <= c or p < 0 or e != 4 * p:
                raise ValueError(f"Invalid S1 site {r['site_id']}")
            for j, value in enumerate((c, g, p, e)):
                totals[bus][j] += value
            sites[i].append((bus, float(c), float(g), float(p)))
    if len(expected) != len(published) or totals.keys() != expected.keys():
        raise ValueError("Incomplete or duplicate W3S1 public bus records")
    for bus, values in totals.items():
        row = expected[bus]
        keys = ("load_mw", "generator_mw", "storage_power_mw", "storage_energy_mwh")
        if any(x.quantize(Decimal(".001")) != Decimal(row[k]) for k, x in zip(keys, values)):
            raise ValueError(f"W3S1 reconstruction mismatch at {bus}")
        if Decimal(row["grid_load_mw"]) != Decimal(row["load_mw"]) - Decimal(row["generator_mw"]):
            raise ValueError(f"Inconsistent W3S1 grid demand at {bus}")
    if [sum(x) for x in zip(*totals.values())] != [15000, 0, 124, 496]:
        raise ValueError("Unexpected W3S1 carryover")
    return sites, math.fsum(float(r["grid_load_mw"]) for r in published)


def validate(teams, alphas, *, hourly=False, pooled=True, s1_owners=None):
    """Validate ten nested lists of [bus,C,G,P] and matching final site fractions.

    All capacity inputs are requested MW. Fractions must already include any
    evaluator safety adjustment. Output follows the input team order in USD.
    The S1 reconstruction is one possible grouping of the public bus totals.
    s1_owners[i] selects which S1 portfolio owns S2 team i (identity by
    default). The revised instructor model dcc595d pools batteries by owner
    and bus over both rounds. pooled=False checks the stricter site variant.
    """
    started = monotonic()
    if len(teams) != 10 or len(alphas) != 10:
        raise ValueError("Expected ten teams including team07")
    rules = load_scoring_rules(RULES)
    prior, published_mw = _carryover()
    order = list(range(10)) if s1_owners is None else list(s1_owners)
    if sorted(order) != list(range(10)) or order[0] != 0:
        raise ValueError("S1 owners must be a permutation with team07 first")
    demand = defaultdict(float)
    owner_load = defaultdict(lambda: defaultdict(float))
    assets, new_sites = [], []
    awarded, private, battery = [], [], []
    previous_sites = [prior[i] for i in order]
    carry_shares = [[1.0] * len(t) for t in previous_sites]
    # Current batteries first, then carried ones, as in the course adapter.
    for i, (rows, shares) in enumerate(zip([*teams, *previous_sites], [*alphas, *carry_shares], strict=True)):
        sites = []
        csum = gsum = psum = 0.0
        for j, (site, alpha) in enumerate(zip(rows, shares, strict=True)):
            bus = str(site[0])
            c, g, p = map(float, site[1:])
            a = float(alpha)
            if not (all(map(math.isfinite, (c, g, p, a))) and 0 <= g <= c and p >= 0 and 0 <= a <= 1):
                raise ValueError(f"Invalid site {site} with final fraction {a}")
            key = f"{i:02d}-{j:04d}"
            net = a * (c - g)
            power = a * p
            csum += a * c
            gsum += a * g
            psum += power
            demand[bus] += net
            owner = str(i % 10) if pooled else key
            owner_load[owner][bus] += net
            if power > 0:
                assets.append(dcopf.StorageDispatchAsset(key, owner, bus, power, 4 * power, 2 * power))
            sites.append((key, bus, net))
        if i < 10:
            new_sites.append(sites)
            awarded.append(csum)
            private.append(gsum)
            battery.append(psum)

    owners = {owner: (dict(loads),) * 24 for owner, loads in owner_load.items()}
    base_load = [
        math.fsum(float(v) for k, v in row.items() if k != "period") for row in _rows(GRID / "demand_bus.csv")
    ]
    limits = {
        row["branch_id"]: float(row["thermal_limit_mva"])
        for row in _rows(GRID / "branch_limits.csv")
        if int(row["status"])
    }
    weights = [rules.weight_for(t) for t in range(HOURS)]
    bills = [0.0] * len(teams)
    day_seconds, day_costs, records = [], [], []
    max_balance = max_flow_error = max_soc_error = max_terminal_error = max_storage_error = 0.0
    min_lmp, max_lmp = math.inf, -math.inf
    # This is the instructor's post-projection monolithic daily solve.
    # The proportional generator tie-break does not change prices. All
    # private generation is fixed behind the meter under the revised rules.
    for start in range(0, HOURS, 24):
        before = monotonic()
        result = dcopf.solve_prepared_daily_blocks(
            GRID,
            period_indices=range(start, start + 24),
            additional_demand_mw_by_period=(dict(demand),) * 24,
            storage_assets=tuple(assets),
            owner_load_mw_by_team=owners,
            storage_solver="monolithic",
            solver_threads=1,
            parallel_workers=1,
        )
        if result.status != "optimal" or len(result.periods) != 24:
            raise RuntimeError(f"Unresolved course dispatch for day {start // 24}")
        day_seconds.append(monotonic() - before)
        day_costs.append(result.objective_cost)
        previous = {s.storage_id: s.initial_soc_mwh for s in assets}
        for t, period in enumerate(result.periods, start):
            charge, discharge = period.storage_charge_mw, period.storage_discharge_mw
            net_demand = (
                base_load[t]
                + math.fsum(demand.values())
                + math.fsum(charge.values())
                - math.fsum(discharge.values())
            )
            max_balance = max(max_balance, abs(net_demand - math.fsum(period.generation_mw.values())))
            max_flow_error = max(
                max_flow_error, max(abs(flow) - limits[k] for k, flow in period.flow_mw_by_branch.items())
            )
            injections = defaultdict(float)
            for s in assets:
                k = s.storage_id
                level = period.storage_soc_mwh[k]
                injections[s.team_id, s.bus_id] += discharge[k] - charge[k]
                max_storage_error = max(
                    max_storage_error,
                    discharge[k] - s.power_mw,
                    charge[k] - s.power_mw,
                    level - s.energy_mwh,
                    -level,
                )
                max_soc_error = max(max_soc_error, abs(previous[k] + charge[k] - discharge[k] - level))
                previous[k] = level
            for (owner, bus), injection in injections.items():
                max_storage_error = max(max_storage_error, injection - owner_load[owner][bus])
            for idx, sites in enumerate(new_sites):
                # Only S2 withdrawals are billed. As in dcc595d plan_adapter,
                # aggregate all S2 rows at the bus before applying the floor.
                grid = defaultdict(float)
                for key, bus, net in sites:
                    grid[bus] += net + charge.get(key, 0.0) - discharge.get(key, 0.0)
                for bus, withdrawal in grid.items():
                    price = capped_lmp(period.balance_dual_by_bus[bus], rules.energy_price_cap_per_mwh)
                    bills[idx] += max(0.0, withdrawal) * price * weights[t]
                    min_lmp, max_lmp = min(min_lmp, price), max(max_lmp, price)
                if not hourly:
                    continue
                for key, bus, net in sites:
                    price = capped_lmp(period.balance_dual_by_bus[bus], rules.energy_price_cap_per_mwh)
                    q = net + charge.get(key, 0.0) - discharge.get(key, 0.0)
                    bill = q * price * weights[t] if grid[bus] > 0 else 0.0
                    records.append(
                        dict(
                            period=t,
                            team=idx,
                            site=key,
                            bus=bus,
                            price=price,
                            net_withdrawal_mw=q,
                            weighted_bill=bill,
                            charge_mw=charge.get(key, 0.0),
                            discharge_mw=discharge.get(key, 0.0),
                            soc_mwh=period.storage_soc_mwh.get(key, 0.0),
                        )
                    )
        max_terminal_error = max(
            max_terminal_error, max(abs(previous[s.storage_id] - s.initial_soc_mwh) for s in assets)
        )
    if max(max_storage_error, max_soc_error, max_terminal_error) > 1e-4:
        raise ValueError("Course storage constraints violated")
    if max(max_balance, max_flow_error) > 1e-4:
        raise ValueError("Course network constraints violated")
    fuel_rate = math.fsum(fraction * rate for fraction, rate in TEAM_GENERATOR_COST_CURVE)
    fuel = [g * fuel_rate * math.fsum(weights) for g in private]
    capital = [
        c * rules.site_cost_per_mw
        + g * rules.generator_capital_cost_per_mw
        + p * (rules.storage_capital_cost_per_mw + 4 * rules.storage_capital_cost_per_mwh)
        for c, g, p in zip(awarded, private, battery)
    ]
    it = math.fsum(w * v for w, v in zip(weights, rules.it_value_per_mwh, strict=True))
    scores = [it * c - b - f - cap for c, b, f, cap in zip(awarded, bills, fuel, capital)]
    out = dict(
        bills=bills,
        awards=awarded,
        scores=scores,
        fuel=fuel,
        capital=capital,
        generation=private,
        storage=battery,
        solver="course_dcopf_monolithic_highs",
        pooled=pooled,
        s1_owners=order,
        balance_error_mw=max_balance,
        branch_excess_mw=max_flow_error,
        dispatch_status="optimal",
        periods=HOURS,
        retained_mw=15000.0,
        published_mw=published_mw,
        storage_constraint_error=max_storage_error,
        soc_error_mwh=max_soc_error,
        terminal_error_mwh=max_terminal_error,
        daily_generation_cost=day_costs,
        min_settlement_price=min_lmp,
        max_settlement_price=max_lmp,
        day_seconds=day_seconds,
        runtime_s=monotonic() - started,
    )
    if hourly:
        out["hourly"] = records
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--hourly", action="store_true")
    parser.add_argument("--per-site", action="store_true")
    parser.add_argument("--output", type=Path, help="Write clean JSON separately from native solver logs")
    args = parser.parse_args()
    case = json.loads(args.case.read_text())
    result = json.dumps(
        validate(
            case["teams"],
            case["alphas"],
            hourly=args.hourly,
            pooled=not args.per_site,
            s1_owners=case.get("s1_owners"),
        ),
        allow_nan=False,
    )
    if args.output:
        args.output.write_text(result + "\n")
    else:
        print(result)
