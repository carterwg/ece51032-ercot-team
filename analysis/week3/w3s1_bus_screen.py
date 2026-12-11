"""Reusable DCOPF bus screen on frozen rival net withdrawals from a W3S1 replay."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
import json
from pathlib import Path
from types import SimpleNamespace

from tools.activsg2000 import dcopf

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "ercot-connection-game"
ARTIFACT = GAME / "data/processed/activsg2000_representative_v1"
RULES = GAME / "data/teaching/dispatch_scoring_rules_representative_v1.json"
OUT = ROOT / "runs/w3s1-bruteforce"
WEEK2 = ROOT / "analysis/week2"
SIZES = (100, 200, 300, 400, 500, 750, 1000, 1500)
SCREEN_HOURS = tuple(day + hour for day in range(0, 120, 24) for hour in (1, 6, 13, 20))


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def hosting_table():
    return {
        row["bus_id"]: float(row["hosting_capacity_lower_bound_mw"])
        for row in read_csv(WEEK2 / "bus_screening_metrics_all_2000.csv")
        if row["hosting_capacity_lower_bound_mw"]
    }


def visibility_table():
    totals = Counter()
    for path in sorted((WEEK2 / "public_results").glob("new_installations_by_bus_*.csv")):
        for row in read_csv(path):
            totals[row["bus_id"]] += float(row["load_mw"])
    return totals


@lru_cache(maxsize=1)
def replay_withdrawals():
    withdrawals = defaultdict(Counter)
    for row in read_csv(OUT / "baseline/site_net_withdrawal.csv"):
        if row["team_id"] != "team07":
            withdrawals[int(row["period_index"])][row["bus_id"]] += float(row["net_withdrawal_mw"])
    return withdrawals


class PeriodScreen:
    def __init__(self, period, background):
        artifact = dcopf.load_prepared_artifact(ARTIFACT)
        buses, generators, branches, injections = dcopf.prepared_period_inputs(
            ARTIFACT, artifact, period_index=period
        )
        self.network = dcopf.GurobiReusableDCOPFModel(
            buses=buses, generators=generators, branches=branches, base_mva=100
        )
        self.model = self.network._model
        self.model.Params.Method = 1
        self.model.Params.DualReductions = 0
        self.rows = self.network._balance_rows
        self.rhs = {b.bus_id: b.demand_mw - injections.get(b.bus_id, 0) + background[b.bus_id]
                    for b in buses}
        self.model.setAttr("RHS", list(self.rows.values()), list(self.rhs.values()))
        self.previous = {}
        self.network._optimize()
        self.branches = branches

    def price(self, change, targets):
        for bus in self.previous.keys() | change.keys():
            self.rows[bus].RHS = self.rhs[bus] + change.get(bus, 0)
        self.previous = change
        try:
            self.network._optimize()
        except dcopf.DCOPFInfeasible:
            return None
        return [max(0, min(5000, self.rows[bus].Pi)) for bus in targets]

    def binding_signatures(self):
        return [row.ConstrName.removeprefix("line-").split(":", 1)[::-1]
                for row in self.model.getConstrs()
                if row.ConstrName.startswith("line-") and abs(row.Pi) > 1e-6]


def screen_period(task):
    period, probes = task
    screen = PeriodScreen(period, replay_withdrawals()[period])
    binding = [":".join(parts) for parts in screen.binding_signatures()]
    return period, binding, [screen.price({bus: size}, [bus]) for bus, size in probes]


def main():
    import numpy as np
    from team_strategy.clustering.groups import ptdf_features

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--all-hours", action="store_true")
    parser.add_argument("--suffix", default="")
    args = parser.parse_args()
    hours = tuple(range(120)) if args.all_hours else SCREEN_HOURS
    hosting = hosting_table()
    eligible = sorted(bus for bus, capacity in hosting.items() if capacity >= 300)
    probes = [(bus, size) for bus in eligible for size in SIZES if hosting[bus] >= 1.3 * size]
    rules = json.loads(RULES.read_text())
    weights = rules["period_weight_hours"]
    by_period = {}
    binding = set()
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        for period, signatures, prices in executor.map(screen_period, ((t, probes) for t in hours)):
            by_period[period] = prices
            binding.update(signatures)
            print(f"Screened hour {period} at {len(probes)} placements", flush=True)
    for row in read_csv(WEEK2 / "bus_ptdf_diversified_top20.csv"):
        binding.update(row["materially_limiting_signed_branches"].split(";"))
    binding.discard("")
    buses, _, branches, _ = dcopf.prepared_period_inputs(
        ARTIFACT, dcopf.load_prepared_artifact(ARTIFACT), period_index=109
    )
    ptdf = ptdf_features(SimpleNamespace(buses=buses, branches=branches), eligible, binding)
    values = np.array(ptdf["rating_normalized_load_ptdf"])
    centered = values - values.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(centered, axis=1, keepdims=True)
    normalized = centered / np.maximum(norms, 1e-12)
    correlation = normalized @ normalized.T
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform

    distance = np.clip(1 - correlation, 0, 2)
    corridors = fcluster(linkage(squareform(distance, checks=False), method="complete"),
                         t=0.50000001, criterion="distance")
    np.savez_compressed(OUT / f"corridor_correlations{args.suffix}.npz", buses=eligible, correlation=correlation,
                        signatures=ptdf["signatures"])
    visible = visibility_table()
    data = {}
    for bus, corridor in zip(eligible, corridors):
        data[bus] = {
            "bus_id": bus, "area": bus[0], "corridor": int(corridor),
            "hosting_mw": hosting[bus], "visible_awarded_mw": visible[bus],
        }
        for size in SIZES:
            data[bus][f"lmp_{size}"] = ""
            data[bus][f"feasible_hours_{size}"] = ""
    for i, (bus, size) in enumerate(probes):
        valid = [(t, by_period[t][i][0]) for t in hours if by_period[t][i] is not None]
        data[bus][f"feasible_hours_{size}"] = len(valid)
        if len(valid) == len(hours):
            data[bus][f"lmp_{size}"] = sum(weights[t] * price for t, price in valid) / sum(
                weights[t] for t in hours
            )
    write_csv(OUT / f"bus_metrics{args.suffix}.csv", list(data.values()))
    (OUT / f"screen_hours{args.suffix}.json").write_text(json.dumps(hours))


if __name__ == "__main__":
    main()
