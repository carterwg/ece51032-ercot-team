"""Fast grid-only allocation proxy for stress fields.

Use per-period DCOPF infeasibility certificates to add only the network cuts
needed by the class-wide allocation. The team bids retain their economic
capital charges for ranking. The proxy does not dispatch batteries or small
private generators. Every promoted layout needs the equipment-aware evaluator.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from math import fsum

import gurobipy as gp
import numpy as np

from w3s1_bus_screen import OUT, RULES, PeriodScreen
from w3s1_campaign import TEAM, candidate_rows, rival_field

HOURS = (1, 13, 25, 37, 49, 61, 73, 85, 97, 109)
WEIGHTS = json.loads(RULES.read_text())["period_weight_hours"]
TOTAL_WEIGHT = fsum(WEIGHTS)
COST_POWER = 1_400_000


def flatten(candidate, field):
    sites = []
    for team in [candidate_rows(candidate), *field]:
        for row in team:
            c = float(row["connection_capacity_mw"])
            g = float(row["generator_capacity_mw"])
            sites.append((row["team_id"], row["bus_id"], c, g, float(row["storage_power_mw"])))
    return sites


class AllocationScreen:
    def __init__(self, hours):
        self.hours = hours
        self.networks = {hour: PeriodScreen(hour, Counter()) for hour in hours}
        for network in self.networks.values():
            network.model.Params.InfUnbdInfo = 1

    def combined_allocation(self, buses, gross, gen, net, weight):
        """Resolve slow certificate cases in one sampled-hour network model."""
        from scipy.sparse import block_diag, coo_matrix, hstack, vstack

        grids = []
        coupling = []
        rhs = []
        senses = []
        lower = []
        upper = []
        for network in self.networks.values():
            model = network.model
            model.update()
            grid = model.getA()
            grids.append(grid)
            variables = model.getVars()
            lower.extend(model.getAttr("LB", variables))
            upper.extend(model.getAttr("UB", variables))
            rows = model.getConstrs()
            values = model.getAttr("RHS", rows)
            for bus, row in network.rows.items():
                values[row.index] = network.rhs[bus]
            rhs.extend(values)
            senses.extend(model.getAttr("Sense", rows))
            coupling.append(coo_matrix(
                (-net, ([network.rows[bus].index for bus in buses], np.arange(len(buses)))),
                shape=(grid.shape[0], len(buses)),
            ).tocsr())
        matrix = hstack((vstack(coupling), block_diag(grids)), format="csr")
        with gp.Model("sampled hours allocation") as combined:
            combined.Params.OutputFlag = 0
            combined.Params.Threads = 1
            combined.Params.Method = 2
            combined.Params.Crossover = 0
            combined.Params.FeasibilityTol = 1e-8
            combined.Params.BarConvTol = 1e-9
            x = combined.addMVar(len(buses) + len(lower), lb=np.r_[(gross == gen).astype(float), lower],
                                ub=np.r_[np.ones(len(buses)), upper])
            alpha = x[:len(buses)]
            combined.addMConstr(matrix, x, np.array(senses), np.array(rhs))
            served = weight @ alpha
            combined.setObjective(served, gp.GRB.MAXIMIZE)
            combined.optimize()
            if combined.Status != gp.GRB.OPTIMAL:
                raise RuntimeError(f"Combined allocation LP status {combined.Status}")
            combined.addConstr(served >= combined.ObjVal*(1-1e-7))
            combined.setObjective((alpha-1) @ np.diag(weight) @ (alpha-1), gp.GRB.MINIMIZE)
            combined.optimize()
            if combined.Status != gp.GRB.OPTIMAL:
                raise RuntimeError(f"Combined allocation QP status {combined.Status}")
            return np.clip(alpha.X, 0, 1)

    def case(self, sites):
        teams = [x[0] for x in sites]
        buses = [x[1] for x in sites]
        gross = np.array([x[2] for x in sites])
        gen = np.array([x[3] for x in sites])
        storage = np.array([x[4] for x in sites])
        net = np.where(gross == gen, 0, gross)
        weight = np.maximum(gross - gen, 1e-6)
        with gp.Model("shared allocation screen") as model:
            model.Params.OutputFlag = 0
            model.Params.Threads = 1
            model.Params.FeasibilityTol = 1e-8
            model.Params.OptimalityTol = 1e-8
            alpha = model.addMVar(len(sites), lb=(gross == gen).astype(float), ub=1, name="alpha")
            served = weight @ alpha
            model.setObjective(served, gp.GRB.MAXIMIZE)
            point = np.ones(len(sites))
            cut_count = 0
            stage = 1
            core = (gross == gen).astype(float)

            def separate(trial):
                nonlocal cut_count
                demand = Counter()
                for bus, size in zip(buses, net * trial):
                    if size:
                        demand[bus] += size
                prices = {}
                for hour, network in self.networks.items():
                    rate = network.price(demand, buses)
                    if rate is None:
                        cert = np.array([network.rows[bus].FarkasDual for bus in buses]) * net
                        bound = float(cert @ trial) + network.model.FarkasProof
                        scale = float(np.max(np.abs(cert)))
                        if scale <= 1e-12:
                            raise RuntimeError("Infeasibility was independent of proposed sites")
                        model.addConstr((cert/scale) @ alpha >= bound/scale + 1e-8)
                        cut_count += 1
                    else:
                        prices[hour] = rate
                return prices

            while cut_count < 100:
                middle = .5 * core + .5 * point
                if stage == 1 and cut_count and np.max(np.abs(middle - point)) > 1e-6:
                    interior = separate(middle)
                    if len(interior) == len(self.hours):
                        core = middle
                        prices = separate(point)
                    else:
                        prices = {}
                else:
                    prices = separate(point)
                if len(prices) == len(self.hours):
                    if stage == 2 or cut_count == 0:
                        break
                    # Stage 1 is now feasible and optimal across all sampled hours.
                    model.addConstr(served >= float(weight @ point)*(1-1e-7))
                    model.setObjective((alpha-1) @ np.diag(weight) @ (alpha-1), gp.GRB.MINIMIZE)
                    stage = 2
                model.optimize()
                if model.Status != gp.GRB.OPTIMAL:
                    prices = {}
                    break
                point = np.clip(alpha.X, 0, 1)
        if len(prices) != len(self.hours):
            point = self.combined_allocation(buses, gross, gen, net, weight)
            for reduction in (0, 1e-7, 1e-6):
                checked = np.where(gross == gen, 1, point * (1-reduction))
                demand = Counter()
                for bus, size in zip(buses, net * checked):
                    if size:
                        demand[bus] += size
                prices = {hour: network.price(demand, buses) for hour, network in self.networks.items()}
                if all(rate is not None for rate in prices.values()):
                    point = checked
                    break
            else:
                raise RuntimeError("Combined allocation did not pass hourly redispatch")
        allocated = point * gross
        charge_mw = point * net
        avg_prices = np.average([prices[t] for t in self.hours], axis=0, weights=[WEIGHTS[t] for t in self.hours])
        bills = charge_mw * avg_prices * TOTAL_WEIGHT
        capital = point * (2_000_000*gen + COST_POWER*storage) + 25_000_000*allocated
        scores = TOTAL_WEIGHT*1000*allocated - bills - capital
        team_score = Counter()
        for owner, score in zip(teams, scores):
            team_score[owner] += score
        own = [i for i, owner in enumerate(teams) if owner == TEAM]
        ranking = sorted(team_score, key=lambda team: (-team_score[team], team))
        return {
            "award": round(float(allocated[own].sum()), 6),
            "bill": round(float(bills[own].sum()), 2),
            "rank": ranking.index(TEAM)+1,
            "score": round(float(scores[own].sum()), 2),
            "class_award": round(float(allocated.sum()), 6),
            "lmp_by_site": json.dumps({buses[i]: round(float(avg_prices[i]), 5) for i in own}),
            "award_by_site": json.dumps({buses[i]: round(float(allocated[i]), 5) for i in own}),
            "cuts": cut_count,
            "status": "ok",
        }


def execute(task):
    scenarios, hours = task
    model = AllocationScreen(hours)
    results = []
    for key, sites in scenarios:
        candidate, family, level, seed = key
        row = dict(candidate=candidate, family=family, level=level, seed=seed)
        try:
            row.update(model.case(sites))
        except (RuntimeError, gp.GurobiError) as error:
            row.update(award="", bill="", rank="", score="", class_award="", lmp_by_site="", award_by_site="", cuts="",
                       status=str(error))
        results.append(row)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--candidate-file", default="layouts.json")
    parser.add_argument("--field-file", default="proxy_fields.json")
    parser.add_argument("--output", default="allocation_proxy.csv")
    args = parser.parse_args()
    candidates = json.loads((OUT / args.candidate_file).read_text())
    fields = json.loads((OUT / args.field_file).read_text())
    queue = []
    common = {}
    for level, seed in fields:
        for item in candidates:
            candidate = (*item, "E0") if len(item) == 3 else item
            label, family, _, _ = candidate
            if level == "L0" or (level == "L1" and seed < 400):
                key = (level, seed)
                if key not in common:
                    common[key] = rival_field(level, seed)
                field = common[key]
            else:
                field = rival_field(level, seed, candidate)
            queue.append(((label, family, level, seed), flatten(candidate, field)))
    chunks = [queue[start:start+24] for start in range(0, len(queue), 24)]
    import csv
    completed = 0
    with (OUT / args.output).open("w", newline="") as stream, ProcessPoolExecutor(max_workers=args.workers) as pool:
        writer = None
        for result in pool.map(execute, ((chunk, HOURS) for chunk in chunks)):
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=list(result[0]))
                writer.writeheader()
            writer.writerows(result)
            stream.flush()
            completed += len(result)
            print(f"Allocation proxy {completed}/{len(queue)} complete", flush=True)


if __name__ == "__main__":
    main()
