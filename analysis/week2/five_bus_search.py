"""Screen and evaluate fixed 300 MW five-site Week 2 S1 bids."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from contextlib import contextmanager
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import joint_competition as joint
import line_siting
from team_strategy.contracts import Plan, SiteProposal

APPROVED = ("1041", "2096", "1061", "3059", "1047", "3041", "5015", "2048",
            "2011", "2074", "7209", "3077", "3042", "8147", "6045")
RUNNERS_UP = ("1090", "3078", "1063", "1084", "1053", "3058", "5063", "2079",
              "5204", "3115", "6141", "3137", "3064", "3056", "6051")
OUTPUT = joint.ROOT / "runs/week2-five-bus-search"
ARCHIVE = joint.ROOT / "analysis/week2/results/five_bus_search"
PRESCREEN = ARCHIVE.parent / "five_bus_prescreen"
SCREENED_HOURS = 4
DESIRED_MW = 1490
FULL_MW = 1499.99


@dataclass(frozen=True)
class Field:
    rivals: dict
    category: str
    description: str


def sort_buses(buses):
    return tuple(sorted(buses, key=int))


def layout_key(buses):
    return "_".join(sort_buses(buses))


def load_rankings():
    source = joint.ROOT / "analysis/week2/bus_screening_metrics_all_2000.csv"
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    orders = (
        sorted(rows, key=lambda row: (float(row["overall_rank"]), int(row["bus_id"]))),
        sorted(rows, key=lambda row: (float(row["minimum_hosting_capacity_mw_rank"]),
                                      int(row["bus_id"]))),
    )
    return tuple(tuple(row["bus_id"] for row in order) for order in orders)


def make_rivals(layouts, *, battery_mw=0):
    if len(layouts) != 9:
        raise ValueError("A Week 2 field requires nine rivals")
    result = {}
    for index, buses in enumerate(layouts, 1):
        if len(set(buses)) != len(buses) or len(buses) not in {1, 2, 4, 5}:
            raise ValueError(f"Invalid equal-share rival placement: {buses}")
        count = len(buses)
        sites = tuple(SiteProposal(bus, 1500 / count, 0, battery_mw / count,
                                   4 * battery_mw / count) for bus in sort_buses(buses))
        result[f"rival-{index:02d}"] = ("equal-share rival", Plan(sites))
    return result


def rotate_shapes(pool, counts, stride):
    return tuple(tuple(pool[(team * stride + site) % len(pool)] for site in range(count))
                 for team, count in enumerate(counts))


def build_library():
    composite, hosting = load_rankings()
    library = {}
    for name, ranking in (("composite", composite), ("hosting", hosting)):
        for battery in (0, 5):
            key = f"top9_{name}" + ("_battery5" if battery else "")
            library[key] = Field(make_rivals(tuple((bus,) for bus in ranking[:9]), battery_mw=battery),
                                 "qualifying", f"Nine distinct top-{name} buses, with {battery} MW storage per rival.")
    wide = tuple(dict.fromkeys((*APPROVED, "8087", "5179", "8155", "5262", "5263", "3048", "2127", "6254")))
    shared = tuple(dict.fromkeys((*composite[:9], *hosting[:9])))
    overlap = APPROVED[::2] + APPROVED[1::2]
    for shape, counts in (("five", (5,) * 9), ("mixed", (1,) * 3 + (2,) * 3 + (5,) * 3)):
        for placement, pool, stride in (("spread", wide, 7), ("shared", shared, 2),
                                        ("overlap", overlap, 4)):
            library[f"{shape}_{placement}"] = Field(make_rivals(rotate_shapes(pool, counts, stride)),
                                                   "qualifying", f"{shape} bids with {placement} placement.")
    for field in line_siting.TOPOLOGIES:
        library[field] = Field(line_siting.rival_plans(field), "qualifying", "Archived line-siting field.")
    for field in ("balanced", "rank_crowd", "ptdf_adoption"):
        library[f"holdout_{field}"] = Field(joint.rival_plans(field), "holdout",
                                          "Existing team-authored mixed-equipment field reserved from initial search.")
    library["diagnostic_5033"] = Field(make_rivals((("5033",),) * 9), "diagnostic", "Nine rivals at bus 5033.")
    library["diagnostic_5033_battery"] = Field(make_rivals((("5033",),) * 9, battery_mw=5.5),
                                               "diagnostic", "Archived 5.5 MW / 22 MWh co-location reference.")
    corridor = tuple((bus,) for bus in ("5033", "5295", "5047", "5015", "5063", "5049", "2113", "8126", "5322"))
    library["diagnostic_composite_corridor"] = Field(make_rivals(corridor), "diagnostic",
                                                    "All nine rivals placed in the same prescreen corridor group.")
    return library


def benchmarks():
    composite, hosting = load_rankings()
    return {"composite_top5": sort_buses(composite[:5]), "hosting_top5": sort_buses(hosting[:5]),
            "archived_five": sort_buses(("8087", "3048", "7209", "5262", "8155"))}


def field_payload(field):
    return {owner: [{"bus": site.bus_id, "request_mw": site.connection_mw,
                     "generator_mw": site.generator_mw, "battery_mw": site.storage_power_mw,
                     "battery_mwh": site.storage_energy_mwh} for site in plan.sites]
            for owner, (_, plan) in field.rivals.items()}


def adaptive_fields(buses, targets=None):
    """Finite, reproducible placements around a frozen finalist."""
    buses = sort_buses(buses)
    targets = tuple(targets or buses)
    if len(set(buses)) != 5 or not set(targets) <= set(buses):
        raise ValueError("Stress targets must belong to a five-bus candidate")
    composite, hosting = load_rankings()
    spread = tuple(dict.fromkeys((*composite[:5], *hosting[:5], "6254", "8155", "5179")))
    suffix = layout_key(buses)
    fields = {}
    for bus in targets:
        others = tuple(item for item in spread if item != bus)[:8]
        layouts = ((bus,), *((item,) for item in others))
        fields[f"stress_{suffix}_single_{bus}"] = Field(
            make_rivals(layouts), "qualifying", f"One 1,500 MW rival moves to selected bus {bus}."
        )
        fields[f"stress_{suffix}_single_{bus}_battery5"] = Field(
            make_rivals(layouts, battery_mw=5), "qualifying",
            f"One 1,500 MW rival at {bus} and the same rival field with batteries."
        )
    fields[f"stress_{suffix}_copy_three"] = Field(
        make_rivals((buses,) * 3 + tuple((bus,) for bus in spread[:6])), "qualifying",
        "Three rivals copy the five-site candidate, while six rivals use ranked single sites."
    )
    with (PRESCREEN / "standalone_and_group_mapping.csv").open() as handle:
        mapping = {row["bus_id"]: row for row in csv.DictReader(handle)}
    for bus in targets:
        group = mapping[bus]["group"]
        neighbors = sorted((row for row in mapping.values() if row["group"] == group and row["bus_id"] != bus),
                           key=lambda row: (-float(row["standalone_lower_bound_mw"]), int(row["bus_id"])))
        same_corridor = (bus, *(row["bus_id"] for row in neighbors[:2]))
        if len(same_corridor) < 3:
            continue
        dispersed = tuple(item for item in spread if item not in same_corridor)[:6]
        fields[f"stress_{suffix}_corridor_{bus}"] = Field(
            make_rivals(tuple((item,) for item in (*same_corridor, *dispersed))), "qualifying",
            f"Three rivals choose distinct buses in {bus}'s corridor. Six use other ranked buses."
        )
    return fields


def load_saved_field(record):
    rivals = {}
    for owner, rows in record["rivals"].items():
        plan = Plan(tuple(SiteProposal(row["bus"], row["request_mw"], row["generator_mw"],
                                       row["battery_mw"], row["battery_mwh"]) for row in rows))
        rivals[owner] = ("saved rival bid", plan)
    return Field(rivals, record["category"], record["description"])


def save_library(output, library):
    payload = {name: {"category": f.category, "description": f.description, "rivals": field_payload(f)}
               for name, f in library.items()}
    output.mkdir(parents=True, exist_ok=True)
    path = output / "scenario_library.json"
    if path.exists():
        previous = json.loads(path.read_text())
        for name, content in previous.items():
            if name in payload and payload[name] != content and any((output / "cases").glob(f"{name}__*")):
                raise ValueError(f"Scenario {name} changed after evaluation began")
        payload = previous | payload
    data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with NamedTemporaryFile("w", dir=output, delete=False) as handle:
        handle.write(data)
    Path(handle.name).replace(path)
    return payload


def gurobi_master(weights_mw, cuts, *, minimum_total=None, off_grid=None):
    """Solve the instructor's allocation master with the same objective and cuts."""
    import gurobipy as gp

    scaled = max(weights_mw)
    weights = [weight / scaled for weight in weights_mw]
    off_grid = list(off_grid) if off_grid is not None else [False] * len(weights)
    with gp.Model("allocation_master") as model:
        model.Params.OutputFlag = 0
        model.Params.Threads = 1
        model.Params.FeasibilityTol = 1e-8
        model.Params.OptimalityTol = 1e-9
        model.Params.DualReductions = 0
        alpha = [model.addVar(lb=float(fixed), ub=1.0) for fixed in off_grid]
        for gradient, rhs in cuts:
            model.addConstr(gp.LinExpr(gradient, alpha) <= rhs)
        served = gp.LinExpr(weights, alpha)
        if minimum_total is None:
            model.setObjective(served, gp.GRB.MAXIMIZE)
        else:
            model.addConstr(served >= minimum_total / scaled)
            model.setObjective(gp.quicksum(w * (1 - a) * (1 - a)
                                           for w, a in zip(weights, alpha, strict=True)))
        model.optimize()
        if model.Status == gp.GRB.INFEASIBLE:
            return None
        if model.Status != gp.GRB.OPTIMAL:
            from tools.activsg2000.dcopf import DCOPFUnresolved

            raise DCOPFUnresolved(f"Gurobi allocation master unresolved: {model.Status}")
        return [min(1.0, max(0.0, variable.X)) for variable in alpha]


@contextmanager
def allocation_master(use_gurobi):
    from tools.activsg2000 import allocation

    original = allocation._solve_master
    if use_gurobi:
        allocation._solve_master = gurobi_master
    try:
        yield
    finally:
        allocation._solve_master = original


def run_case(output, field_name, field, buses, full_hours=False, use_gurobi=False):
    if len(buses) != 5 or len(set(buses)) != 5:
        raise ValueError(f"A candidate requires five distinct buses: {buses}")
    job = (output / "cases", field_name, layout_key(buses), 0, 0, not full_hours)
    case = output / "cases" / f"{field_name}__{layout_key(buses)}__g0_p0"
    with allocation_master(use_gurobi):
        result = joint.evaluate(job, field.rivals, locations=sort_buses(buses),
                                screened_hours=None if full_hours else SCREENED_HOURS)
        if not full_hours and result["status"] == "failed" and result["error"].startswith("Invalid joint result"):
            (case / "screened_attempt.json").write_text(json.dumps(result, indent=2) + "\n")
            # Keep all 120 hours and the same allocator. Remove the two speed
            # shortcuts so numerical failure in the screened path can recover.
            retry_job = (*job[:-1], False)
            result = joint.evaluate(retry_job, field.rivals, locations=sort_buses(buses), screened_hours=None)
    if use_gurobi:
        result["allocation_master"] = "gurobi"
        joint.save_json(case / "result.json", result)
    return result


def run_batch(output, jobs, workers, stop_below=None, full_hours=False, use_gurobi=False):
    failures = []
    candidates = iter(jobs)
    stop = False
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tasks = {}

        def queue_case():
            case = next(candidates, None)
            if case is not None:
                name, field, buses = case
                tasks[pool.submit(run_case, output, name, field, buses, full_hours, use_gurobi)] = (name, buses)

        for _ in range(workers):
            queue_case()
        while tasks:
            done, _ = wait(tasks, return_when=FIRST_COMPLETED)
            for task in done:
                name, buses = tasks.pop(task)
                result = task.result()
                if result["status"] == "valid":
                    print(name, layout_key(buses), round(result["allocated_mw"], 6),
                          "MW", round(result["wall_time_s"], 1), "s", flush=True)
                    if stop_below is not None and result["allocated_mw"] < stop_below:
                        stop = True
                else:
                    failures.append((name, buses, result["error"]))
                    print("FAILED", failures[-1], flush=True)
            if not stop:
                for _ in done:
                    queue_case()
    if stop:
        print("Remaining cases were not scheduled after a qualifying shortfall.", flush=True)
    return failures


def read_results(output):
    return [json.loads(path.read_text()) for path in sorted((output / "cases").glob("*/result.json"))]


def write_results(output):
    results = read_results(output)
    library = json.loads((output / "scenario_library.json").read_text())
    hashes_by_field = {}
    for row in results:
        case = output / "cases" / f"{row['field']}__{row['location']}__g0_p0" / "inputs"
        if not case.is_dir():
            continue
        hashes = {path.name: sha256(path.read_bytes()).hexdigest()
                  for path in sorted(case.glob("rival-*.csv"))}
        if len(hashes) != 9 or hashes != hashes_by_field.setdefault(row["field"], hashes):
            raise ValueError(f"Unmatched rival inputs in {row['field']}")
    with NamedTemporaryFile("w", dir=output, newline="", delete=False) as stream:
        columns = ("location", "field", "category", "status", "allocated_mw", "class_allocated_mw",
                   "competition_scope", "wall_time_s", "awards_by_bus")
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in results:
            values = {name: row.get(name, "") for name in columns}
            values["category"] = library[row["field"]]["category"]
            values["awards_by_bus"] = " ".join(f'{site["bus_id"]}={site["connection_capacity_mw"]:.6f}'
                                               for site in row.get("our_sites", ()))
            writer.writerow(values)
    Path(stream.name).replace(output / "matrix.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--fields", nargs="+", default=("top9_composite", "top9_hosting", "hub_mix"))
    parser.add_argument("--layout", action="append", help="Five comma-separated bus IDs.")
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--stress-layout", action="append", default=[],
                        help="Freeze candidate-relative fields for these five comma-separated buses.")
    parser.add_argument("--stress-target", action="append", default=[],
                        help="Limit new direct and corridor challenges to these candidate buses.")
    parser.add_argument("--stress-only", action="store_true",
                        help="Evaluate only the newly defined stress fields.")
    parser.add_argument("--qualifying", action="store_true",
                        help="Evaluate all qualifying fields after the explicitly listed fields.")
    parser.add_argument("--stop-below", type=float,
                        help="Stop scheduling a single candidate after a valid award below this threshold.")
    parser.add_argument("--full-hours", action="store_true",
                        help="Disable internal hour screening and the peak-day feasibility shortcut.")
    parser.add_argument("--gurobi-master", action="store_true",
                        help="Use Gurobi instead of HiGHS for the same allocation master in a fresh run.")
    args = parser.parse_args()
    library = build_library()
    stress = {}
    for arg in args.stress_layout:
        stress.update(adaptive_fields(tuple(arg.split(",")), args.stress_target))
    library.update(stress)
    saved = save_library(args.output, library)
    for name, record in saved.items():
        if name not in library:
            library[name] = load_saved_field(record)
    layouts = list(benchmarks().values()) if args.controls else []
    layouts.extend(sort_buses(arg.split(",")) for arg in args.layout or ())
    if args.stop_below is not None and len(set(layouts)) != 1:
        parser.error("--stop-below requires exactly one layout")
    field_names = tuple(stress) if args.stress_only else args.fields
    if args.qualifying:
        field_names = tuple(dict.fromkeys((*field_names, *(name for name, field in library.items()
                                                           if field.category == "qualifying"))))
    jobs = [(name, library[name], buses) for name in field_names for buses in dict.fromkeys(layouts)]
    if args.gurobi_master and any((args.output / "cases").glob("*/result.json")):
        parser.error("--gurobi-master needs an output directory without previous results")
    failures = run_batch(args.output, jobs, args.workers, args.stop_below, args.full_hours, args.gurobi_master)
    write_results(args.output)
    if failures:
        raise SystemExit(f"{len(failures)} failed evaluations")


if __name__ == "__main__":
    main()
