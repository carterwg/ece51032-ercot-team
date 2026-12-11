"""Generate replayable Week 3 fields and append full-horizon course evaluator results."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import fcntl
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from w3s1_bus_screen import ARTIFACT, OUT, ROOT, RULES, hosting_table, read_csv, visibility_table, write_csv

TEAM = "team07"
REPEAT = ROOT / "runs/week2-s2-repeat-battery/reconstructed-w2s1-inputs"
HEADER = ("team_id", "site_id", "bus_id", "connection_capacity_mw", "generator_capacity_mw",
          "storage_power_mw", "storage_energy_mwh")
HISTORICAL = (
    ("W2S1", "control", (("2011", 300), ("5015", 300), ("5179", 300), ("5358", 300), ("8155", 300))),
    ("W2S1-four", "control", (("7209", 375), ("6254", 375), ("6141", 375), ("1081", 375))),
    *((f"single-{bus}", "F1" if bus not in ("1047", "3038") else "control", ((bus, 1500),))
      for bus in ("6161", "6197", "7076", "1047", "3038", "5033", "5179", "8087", "7209", "2002", "3048", "5262")),
)
POOL = "5033 5295 5260 8087 7209 3048 5179 5262 8155 6003 2011 5360 5394 3046 6292 8082 5049 5358 6062 6197 6254 8043 8057 8126 6141 1079 3053 2002 5204 8112 1081 6350 6161 7076".split()
RECORD = ("candidate_id", "family", "modifier", "buses", "mw_split", "field_id", "level", "seed",
          "our_award_mw", "our_alpha_min", "our_energy_cost", "our_capex", "our_score", "our_rank",
          "top_score", "top_team", "score_gap_to_top", "class_award_mw", "our_lmp_purchase_weighted",
          "our_lmp_by_site", "region_load_added_mw", "runtime_s", "status", "detail")


def sites(team, layout, battery=0, generator=0, first_only=False):
    return [
        dict(zip(HEADER, (team, f"w3-s1-{i+1:04d}", bus, capacity, min(capacity, generator) if i == 0 else 0,
                          min(capacity, battery) if i == 0 or not first_only else 0,
                          4 * min(capacity, battery) if i == 0 or not first_only else 0)))
        for i, (bus, capacity) in enumerate(layout)
    ]


def candidate_rows(candidate):
    _, _, layout, modifier = candidate
    power = {"E0": 0, "E1": 1, "E5": 5, "E5first": 5, "E10first": 10, "E-control": 100}[modifier]
    ordered = sorted(layout, key=lambda site: (-site[1], site[0]))
    return sites(TEAM, ordered, power, first_only=modifier.endswith("first") or modifier == "E-control")


@lru_cache(maxsize=1)
def reconstructed_rivals():
    return [read_csv(path) for path in sorted(REPEAT.glob("team-*.csv"))
            if path.name != "team-000.csv"]


def repeat():
    return [[site.copy() for site in team] for team in reconstructed_rivals()]


def typical_field(seed):
    """Balanced nine-team grid-first field with sparse tie-breaker storage."""
    rng = random.Random(seed)
    pools = {
        "1": "1079 1081 1107 1154".split(), "2": "2002 2011 2017 2127".split(),
        "3": "3048 3053 3058 3046".split(), "5": "5033 5179 5260 5358 5204 5295".split(),
        "6": "6141 6197 6254 6334 6062".split(), "7": "7209 7076 7018 7422".split(),
        "8": "8087 8155 8043 8057 8112".split(),
    }
    pools["4"] = ["4195"]
    hosting = hosting_table()
    # Area totals near the reconstructed W2 awards, varied with fixed seeds.
    counts = {"1": 4, "2": 3, "3": 4, "4": 1, "5": 14, "6": 9, "7": 3, "8": 7}
    rng.shuffle(areas := list(counts))
    for gain, loss in zip(areas[:3], areas[3:6]):
        if counts[loss] > 1:
            counts[gain] += 1
            counts[loss] -= 1
    # Allocate the 300 MW blocks across area pools with high standalone hosting.
    blocks = []
    for area, count in counts.items():
        eligible = [bus for bus in pools[area] if hosting.get(bus, 0) >= 390]
        rng.shuffle(eligible)
        blocks.extend(eligible[i % len(eligible)] for i in range(count))
    rng.shuffle(blocks)
    field = []
    for i in range(9):
        layout = list(Counter(blocks[5*i:5*(i+1)]).items())
        field.append(sites(f"rival-{i+1:02d}", [(bus, count*300) for bus, count in layout],
                           rng.choice((1, 5)) if i in (2, 5) else 0))
    return field


@lru_cache(maxsize=1)
def rival_inputs():
    hosting = hosting_table()
    visible = visibility_table()
    metrics_path = OUT / "bus_metrics.csv"
    metrics = read_csv(metrics_path) if metrics_path.exists() else []
    return hosting, visible, metrics


def stress_target(level, seed, candidate):
    _, _, layout, _ = candidate
    if seed < 400:
        return min(layout, key=lambda site: (-site[1], site[0]))[0]
    _, visible, metrics = rival_inputs()
    if level == "L2" and metrics:
        rows = {row["bus_id"]: row for row in metrics}
        def price(site):
            bus, mw = site
            row = rows.get(bus, {})
            values = [(abs(int(key[4:])-mw), float(value))
                      for key, value in row.items() if key.startswith("lmp_") and value]
            return (min(values)[1] if values else 5000, -mw, -visible[bus], bus)
        return min(layout, key=price)[0]
    return min(layout, key=lambda site: (-site[1], -visible[site[0]], site[0]))[0]


def limit_overlap(field, hosting, metrics, candidate, seed):
    """Hold the draw fixed, relocating extra rival sites in our corridors."""
    if not metrics:
        return
    corridor = {row["bus_id"]: row["corridor"] for row in metrics}
    own = {corridor[bus] for bus, _ in candidate[2] if bus in corridor}
    alternatives = [b for b in sorted(hosting) if corridor.get(b) not in own]
    used = set()
    rng = random.Random(seed + 15000)
    for team in field:
        for row in team:
            bus = row["bus_id"]
            group = corridor.get(bus)
            if group not in own:
                continue
            if group not in used:
                used.add(group)
                continue
            mw = float(row["connection_capacity_mw"])
            eligible = [b for b in alternatives if hosting[b] >= 1.3*mw]
            regional = [b for b in eligible if b[0] == bus[0]]
            if eligible:
                row["bus_id"] = rng.choice(regional or eligible)


@lru_cache(maxsize=1)
def price_pools():
    _, visible, metrics = rival_inputs()
    if metrics:
        map_pool = [row["bus_id"] for row in sorted(
            (row for row in metrics if row["lmp_100"]),
            key=lambda row: (float(row["lmp_100"]), -float(row["hosting_mw"]))
        )[:100]]
        screened = [row["bus_id"] for row in sorted(
            (row for row in metrics if row["lmp_500"]),
            key=lambda row: (float(row["lmp_500"]), -float(row["hosting_mw"]))
        )[:100]]
    else:
        map_pool = sorted(visible, key=visible.get, reverse=True)
        screened = POOL
    return map_pool, screened


def rival_field(level, seed, candidate=None):
    if level == "L0" and seed == 0:
        return repeat()
    if seed == 890 and level == "L3":
        field = repeat()
        # Replace the historical large-storage plans with two local copiers.
        anchor = stress_target(level, seed, candidate)
        field[2] = sites("rival-03", [(anchor, 1500)], 0)
        field[3] = sites("rival-04", [(anchor, 1500)], 1)
        return field
    if 800 <= seed < 900 and level in ("L2", "L3", "L4"):
        field = repeat()
        # Vary which rivals get replaced while keeping the W2S1 background.
        rng = random.Random(seed)
        rng.shuffle(field)
        return targeted_field(field, level, seed, candidate, rng, hosting_table())

    if level == "L0" and seed >= 200:
        field = repeat()
        # Small changes to an auditable full-award base. Keep its large battery
        # and retain the reconstructed geographic demand unless a team is replaced.
        alternatives = (
            (5, (("2002", 500), ("6107", 500), ("8155", 500))),
            (6, (("5236", 650), ("1079", 600), ("4195", 250))),
            (8, (("2011", 375), ("5179", 375), ("6197", 375), ("8057", 375))),
            (7, (("3048", 375), ("2011", 375), ("5033", 375), ("6254", 375))),
        )
        rival, new_layout = alternatives[(seed-200) % len(alternatives)]
        field[rival-1] = sites(f"rival-{rival:02d}", new_layout, 1 if seed % 2 else 0)
        return field
    if level == "L0" and seed >= 100:
        return typical_field(seed)
    rng = random.Random(seed)
    hosting, visible, metrics = rival_inputs()
    repeats = repeat()
    map_pool, screened = price_pools()
    field = []
    has_self_power = False
    for i in range(9):
        team = f"rival-{i+1:02d}"
        shape = rng.choices(("repeat", "long", "short", "single", "swarm", "map"),
                            (25, 20, 25, 10, 10, 10))[0]
        mode = rng.choices(("none", "tie", "battery", "generator", "self"),
                           (55, 25, 12, 6, 2))[0]
        if level == "L0":
            shape = rng.choice(("long", "short", "short", "single"))
            mode = "tie" if i in (3, 6) else "none"
        if shape == "repeat":
            layout = [(r["bus_id"], float(r["connection_capacity_mw"])) for r in repeats[i]]
            layout = sorted(layout, key=lambda x: -x[1])
        else:
            count = {"long": rng.choice((10, 15)), "short": rng.choice((3, 4, 5)), "single": 1,
                     "swarm": rng.randint(25, 75), "map": rng.choice((5, 10, 15))}[shape]
            size = round(1500 / count, 5)
            pool_name = rng.choices(("screen", "visible", "random"), (40, 30, 30))[0]
            pool = map_pool if shape == "map" else {
                "screen": screened + POOL, "visible": list(visible), "random": list(hosting)
            }[pool_name]
            eligible = list(dict.fromkeys(bus for bus in pool if hosting.get(bus, 0) >= 1.3 * size))
            if len(eligible) < count:
                eligible = [bus for bus, cap in hosting.items() if cap >= 1.3 * size]
            buses = rng.sample(eligible, count)
            layout = [(bus, size) for bus in buses[:-1]] + [(buses[-1], round(1500-size*(count-1), 5))]
        battery = rng.choice((1, 2, 5)) if mode == "tie" else rng.choice((50, 100, 200, 500)) if mode == "battery" else 0
        generator = rng.choice((20, 50, 100)) if mode == "generator" else 0
        rows = sites(team, layout, battery, generator, first_only=mode == "battery")
        if mode == "self" and not has_self_power:
            for row in rows:
                row["generator_capacity_mw"] = row["connection_capacity_mw"]
            has_self_power = True
        field.append(rows)
    if seed >= 400 and level in ("L1", "L2", "L3", "L4") and candidate:
        limit_overlap(field, hosting, metrics, candidate, seed)
    if level in ("L2", "L3", "L4"):
        return targeted_field(field, level, seed, candidate, rng, hosting)
    return field


def targeted_field(field, level, seed, candidate, rng, hosting):
    largest = stress_target(level, seed, candidate)
    count = rng.choice((1, 2)) if level == "L2" else 2 if level == "L3" else 3
    for j in range(count):
        team = field[-1-j][0]["team_id"]
        neighbor_pool = [bus for bus in POOL if bus[0] == largest[0] and bus != largest
                         and hosting.get(bus, 0) >= 1950]
        target = largest if level != "L2" or seed % 3 == 0 or not neighbor_pool else rng.choice(neighbor_pool)
        if level == "L2" and seed % 3 == 2 and len(neighbor_pool) >= 3:
            rival_layout = [(bus, 500) for bus in rng.sample(neighbor_pool, 3)]
        else:
            rival_layout = [(target, 1500)]
        field[-1-j] = sites(team, rival_layout, 0 if j == 0 else rng.choice((1, 5)))
    return field


def write_field(field_id, field, level, seed):
    path = OUT / "fields" / field_id
    path.mkdir(parents=True, exist_ok=True)
    for i, rows in enumerate(field, 1):
        write_csv(path / f"team-{i:03d}.csv", rows)
    (path / "seed.json").write_text(json.dumps({"level": level, "seed": seed}) + "\n")
    return path


def one_job(candidate, field, level, seed, timeout, generation):
    name, family, layout, modifier = candidate
    start = monotonic()
    row = dict(candidate_id=name, family=family, modifier=modifier, field_id=field.name + ("-gfull" if generation == "full" else ""), level=level, seed=seed,
               buses=" ".join(b for b, _ in layout), mw_split=" ".join(str(m) for _, m in layout))
    path = OUT / "bids" / f"{name}__{modifier}" / "team07_week3_sub1.csv"
    local_env = os.environ | {"OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    try:
        proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "evaluate",
                               str(path), str(field), generation], env=local_env, capture_output=True,
                              text=True, timeout=timeout)
        if proc.returncode:
            row.update(status="fail", detail=proc.stderr[-1200:] or proc.stdout[-1200:])
        else:
            row.update(json.loads(proc.stdout.splitlines()[-1]))
    except subprocess.TimeoutExpired:
        row.update(status="timeout", detail=f"Exceeded {timeout}s")
    row["runtime_s"] = round(monotonic() - start, 2)
    return row


def adjusted_generation_inputs(paths, parent):
    """Replace must-run generation with same-site net load for grid dispatch."""
    generation = defaultdict(dict)
    translated = []
    for path in paths:
        rows = read_csv(path)
        net = []
        for row in rows:
            output = float(row["generator_capacity_mw"])
            if output > 0:
                capacity = float(row["connection_capacity_mw"]) - output
                generation[row["team_id"]][row["site_id"]] = (output, capacity == 0, row["bus_id"])
                if capacity == 0:
                    continue
                row.update(connection_capacity_mw=capacity, generator_capacity_mw=0)
            net.append(row)
        if net:
            target = parent / path.name
            write_csv(target, net)
            translated.append(target)
    return translated, generation


def full_generation_scores(batch, generation, rules):
    from ercot_game.batch_evaluation import TeamScore
    from ercot_game.csv_submission import TEAM_GENERATOR_COST_CURVE

    by_team = {score.team_id: score for score in batch.team_scores}
    capex_rate = rules.generator_capital_cost_per_mw
    it_value = sum(rules.weight_for(t)*rules.it_value_per_mwh[t] for t in range(120))
    hours = sum(rules.period_weight_hours)
    fuel_rate = sum(fraction*cost for fraction, cost in TEAM_GENERATOR_COST_CURVE)
    for team, sites in generation.items():
        fractions = (batch.projection_diagnostics.site_fraction_by_team.get(team, {})
                     if batch.projection_diagnostics else {})
        installed = sum(output*(1 if off_grid else fractions.get(site, 1))
                        for site, (output, off_grid, _) in sites.items())
        score = by_team.get(team, TeamScore(team, 0, True, True, 0, 0, 0, 0, 0, 0, 0, "joint"))
        extra_value = installed*it_value
        extra_fuel = installed*fuel_rate*hours
        extra_site = installed*rules.site_cost_per_mw
        extra_gen_cost = installed*capex_rate
        by_team[team] = replace(score, score=score.score+extra_value-extra_fuel-extra_site-extra_gen_cost,
                                served_load_mwh=score.served_load_mwh+installed*hours/rules.present_value_factor,
                                it_value=score.it_value+extra_value, site_cost=score.site_cost+extra_site,
                                generator_operating_cost=score.generator_operating_cost+extra_fuel,
                                generator_capital_cost=score.generator_capital_cost+extra_gen_cost)
    ordered = sorted(by_team.values(), key=lambda item: (-item.score, item.team_id))
    return tuple(replace(score, rank=rank) for rank, score in enumerate(ordered, 1))


def evaluation(path, field, generation_rule):
    from ercot_game.base_load import site_net_withdrawal_rows
    from ercot_game.batch_evaluation import capped_lmp, evaluate_csv_batch, load_scoring_rules
    rules = load_scoring_rules(RULES, artifact_dir=ARTIFACT, horizon=120)
    paths = [path, *sorted(field.glob("team-*.csv"))]
    storage_solver = os.environ.get("W3S1_STORAGE_SOLVER", "benders")
    solver_backend = os.environ.get("W3S1_SOLVER_BACKEND", "gurobi")
    with TemporaryDirectory(prefix="w3s1-full-generation-") as temp:
        if generation_rule == "full":
            paths, generation = adjusted_generation_inputs(paths, Path(temp))
        batch = evaluate_csv_batch(paths, artifact_dir=ARTIFACT, horizon=120, rules=rules,
                                   submission_number=1, energy_cost_enabled=True,
                                   storage_solver_backend=solver_backend, storage_solver_threads=1, storage_solver=storage_solver)
    scores = full_generation_scores(batch, generation, rules) if generation_rule == "full" else batch.team_scores
    if len(scores) != 10 or batch.rejected_submissions or batch.dispatch is None:
        raise RuntimeError(f"Joint evaluation did not succeed: {batch.failure_reason}; {batch.rejected_submissions}")
    our = next(team for team in scores if team.team_id == TEAM)
    top = scores[0]
    if not our.feasible or batch.competition_scope not in ("joint", "joint_projection"):
        raise RuntimeError(f"Non-joint or infeasible outcome: {batch.competition_scope} {our.failure_reason}")
    periods = {p.period_index: p for p in batch.dispatch.periods}
    purchase = Counter()
    cost = Counter()
    region_load = Counter()
    for item in site_net_withdrawal_rows(batch):
        region_load[item["bus_id"][0]] += item["load_mw"] * rules.weight_for(item["period_index"]) / sum(rules.period_weight_hours)
        if item["team_id"] != TEAM:
            continue
        t, bus = item["period_index"], item["bus_id"]
        price = capped_lmp(periods[t].dcopf.balance_dual_by_bus[bus], rules.energy_price_cap_per_mwh)
        qty = max(0, item["net_withdrawal_mw"]) * rules.weight_for(t)
        purchase[bus] += qty
        cost[bus] += qty * price
    site_fraction = (batch.projection_diagnostics.site_fraction_by_team.get(TEAM, {})
                     if batch.projection_diagnostics else {})
    if generation_rule == "full":
        for team, sites_by_id in generation.items():
            fractions = (batch.projection_diagnostics.site_fraction_by_team.get(team, {})
                         if batch.projection_diagnostics else {})
            for site_id, (output, off_grid, bus) in sites_by_id.items():
                region_load[bus[0]] += output*(1 if off_grid else fractions.get(site_id, 1))
    print(json.dumps(dict(
        status="ok", our_award_mw=our.served_load_mwh / 8760, our_alpha_min=min(site_fraction.values(), default=1),
        our_energy_cost=our.energy_cost, our_capex=our.storage_capital_cost + our.site_cost + our.generator_capital_cost,
        our_score=our.score, our_rank=our.rank, top_score=top.score, top_team=top.team_id,
        score_gap_to_top=top.score-our.score,
        class_award_mw=sum(team.served_load_mwh for team in scores) / 8760,
        our_lmp_purchase_weighted=our.energy_cost / purchase.total() if purchase.total() else None,
        our_lmp_by_site=json.dumps({bus: round(cost[bus]/qty, 6) for bus, qty in purchase.items() if qty}),
        region_load_added_mw=json.dumps({area: round(value, 4) for area, value in region_load.items()}),
        detail=", ".join(text for text in (
            "full-output generation sensitivity" if generation_rule == "full" else "",
            "monolithic storage retry" if storage_solver == "monolithic" else "",
            f"{solver_backend} backend" if solver_backend != "gurobi" else "",
        ) if text),
    )))


def run_jobs(candidates, field_specs, workers, timeout, generation):
    result_path = OUT / "results.csv"
    done = {(r["candidate_id"], r["modifier"], r["field_id"]) for r in read_csv(result_path)
            if r["status"] == "ok"} if result_path.exists() else set()
    jobs = []
    fields = {}
    for candidate in candidates:
        name, _, layout, modifier = candidate
        path = OUT / "bids" / f"{name}__{modifier}" / "team07_week3_sub1.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        write_csv(path, candidate_rows(candidate))
        for level, seed in field_specs:
            suffix = ""
            if level in ("L2", "L3", "L4"):
                suffix = "-" + stress_target(level, seed, candidate)
            if seed >= 400 and level in ("L1", "L2", "L3", "L4"):
                suffix += "-" + name
            field_id = f"{level}-{seed}{suffix}"
            if (name, modifier, field_id + ("-gfull" if generation == "full" else "")) in done:
                continue
            if field_id not in fields:
                field_path = OUT / "fields" / field_id
                fields[field_id] = (field_path if (field_path / "seed.json").exists() else
                                    write_field(field_id, rival_field(level, seed, candidate), level, seed))
            jobs.append((candidate, fields[field_id], level, seed, timeout, generation))
    order = {tuple(spec): i for i, spec in enumerate(field_specs)}
    jobs.sort(key=lambda job: order[job[2], job[3]])
    run_prepared_jobs(jobs, workers, result_path)


def run_prepared_jobs(jobs, workers, result_path):
    """Evaluate prebuilt ten-team inputs and append campaign-format rows."""
    print(f"Running {len(jobs)} evaluations", flush=True)
    with result_path.open("a", newline="") as stream, ThreadPoolExecutor(max_workers=workers) as pool:
        writer = csv.DictWriter(stream, fieldnames=RECORD)
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            if result_path.stat().st_size == 0:
                writer.writeheader()
                stream.flush()
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)
        futures = [pool.submit(one_job, *job) for job in jobs]
        for future in as_completed(futures):
            row = future.result()
            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                writer.writerow(row)
                stream.flush()
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)
            print(row["candidate_id"], row["modifier"], row["field_id"], row["status"],
                  row.get("our_award_mw"), row.get("our_rank"), row.get("our_energy_cost"), flush=True)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "evaluate":
        evaluation(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "economic")
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "run"))
    parser.add_argument("--candidates", type=Path)
    parser.add_argument("--fields", type=Path)
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--generation", choices=("economic", "full"), default="economic")
    args = parser.parse_args()
    if args.mode == "controls":
        candidates = [(*item, mod) for item in HISTORICAL for mod in
                      (("E0", "E5") if item[0] in ("single-6161", "single-6197", "single-7076") else ("E0",))]
        fields = [("L0", 0)]
    else:
        candidates = json.loads(args.candidates.read_text())
        fields = json.loads(args.fields.read_text())
    run_jobs(candidates, fields, args.workers, args.timeout, args.generation)


if __name__ == "__main__":
    main()
