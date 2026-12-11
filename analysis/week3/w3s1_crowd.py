"""Measure three same-area crowd shapes with frozen replay net withdrawals."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from math import fsum
import statistics

from w3s1_bus_screen import ARTIFACT, OUT, RULES, PeriodScreen, hosting_table, read_csv, replay_withdrawals, write_csv

HOURS = (13, 25, 61, 85, 109)
NAMES = ("colocated", "nearby", "spread")


def run_period(period):
    model = PeriodScreen(period, replay_withdrawals()[period])
    hosting = hosting_table()
    buses = sorted(bus for bus in hosting if hosting[bus] >= 300)
    area = defaultdict(list)
    for bus in sorted(buses, key=lambda b: (-hosting[b], b)):
        area[bus[0]].append(bus)
    adjacent = defaultdict(set)
    for branch in model.branches:
        adjacent[branch.from_bus_id].add(branch.to_bus_id)
        adjacent[branch.to_bus_id].add(branch.from_bus_id)
    rows = []
    for bus in buses:
        own = next(size for size in (1500, 750, 500, 300, 100) if hosting[bus] >= 1.3*size)
        eligible = [b for b in area[bus[0]] if b != bus]
        nearby = [b for b in adjacent[bus] if b in hosting and hosting[b] >= 1950 and b[0] == bus[0]]
        if not nearby:
            two_hop = {b for neighbor in adjacent[bus] for b in adjacent[neighbor]} - {bus}
            nearby = [b for b in two_hop if b in hosting and hosting[b] >= 1950 and b[0] == bus[0]]
        neighbor = max(nearby, key=lambda b: (hosting[b], b)) if nearby else eligible[0]
        patterns = [{bus: 1500}, {neighbor: 1500}, {b: 500 for b in eligible[:3]}]
        base = model.price({bus: own}, (bus,))
        outcomes = []
        for layout in patterns:
            demand = Counter(layout)
            demand[bus] += own
            stressed = model.price(demand, (bus,))
            outcomes.append(stressed[0]-base[0] if stressed is not None and base is not None else None)
        rows.append((bus, own, *outcomes))
    return period, rows


def main():
    weights = json.loads(RULES.read_text())["period_weight_hours"]
    samples = defaultdict(dict)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for period, rows in pool.map(run_period, HOURS):
            for bus, own, *outcomes in rows:
                samples[bus, own][period] = outcomes
            print(f"Crowd screen hour {period} complete", flush=True)
    metrics = []
    for (bus, own), values in samples.items():
        row = {"bus_id": bus, "crowd_probe_own_mw": own}
        changes = []
        for i, shape in enumerate(NAMES):
            valid = [(value[i], weights[period]) for period, value in values.items() if value[i] is not None]
            change = fsum(v*w for v, w in valid)/fsum(w for _, w in valid) if valid else None
            row[f"crowd_{shape}_feasible_hours"] = len(valid)
            row[f"crowd_{shape}_delta_lmp"] = change
            # A physically infeasible stress earns a finite screening penalty.
            changes.append((max(0, change or 0)*len(valid)+12*(len(HOURS)-len(valid)))/len(HOURS))
        row["crowd_penalty_per_mwh"] = statistics.mean(changes)
        metrics.append(row)
    write_csv(OUT / "crowd_metrics.csv", metrics)


if __name__ == "__main__":
    main()
