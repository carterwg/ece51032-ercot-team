"""Week 2 S1 matched rival fields and full-horizon instructor evaluation."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager, nullcontext
from dataclasses import asdict, replace
import json
from math import fsum
from os import environ
from pathlib import Path
from time import perf_counter

from ercot_game.batch_evaluation import ALLOCATION_SCREENED_HOURS, evaluate_csv_batch, load_scoring_rules
from team_strategy.context import load_context
from team_strategy.contracts import Plan, RoundKey, SiteProposal
from team_strategy.evaluation.campaign import save_json
from team_strategy.submissions.csv_export import export_plan, plan_csv

ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "configs/rounds/week2_release_1500mw.json"
EVALUATOR_VERSION = "instructor-ercot-game-0.3+7a402e7"


def load_week2_context():
    evaluator_dir = Path(environ.get("ERCOT_WEEK2_EVALUATOR", ROOT / "ercot-connection-game"))
    context = load_context(
        release_file=RELEASE,
        round=RoundKey(2, 1),
        team_id="our-team",
        scenario_dir=evaluator_dir / "data/processed/activsg2000_representative_v1",
        rules_file=evaluator_dir / "data/teaching/dispatch_scoring_rules_representative_v1.json",
        max_team_connection_capacity_mw=1500,
    )
    if context.connection_budget_mw != 1500:
        raise ValueError("Week 2 requires the instructor's 1,500 MW grid revision 2 release")
    return context


BUS_CHOICES = ("5033", "6141", "2011", "5360", "6003", "8155")
PORTFOLIOS = {
    "ten_sites": ("5033", "6141", "2011", "5360", "6003", "8155", "3048", "5295", "5260", "5047"),
    "ten_sites_joint": ("2127", "3058", "5049", "5358", "6062", "6197", "6254", "8043", "8057", "8126"),
}

# Each dict lists one team's buses in site order. Rows of one field are fixed
# across our plans, so changes in a match come from our plan alone.
TOPOLOGY = {
    "balanced": (
        "3048 5045 5179 5033 5049 5236 6107 5260 5015 5018 5358 5047 5295 5063 6210 6239 6141 6003 8155 2011 5360 5262 5394 6334 2096",
        "5033 6141", "5295 5260 6107 6210 6239", "2011 5360 6003 8155 5262 5394 6334 2096 3088 5451",
        "3048 5179 5045", "8126 6062 6298 7414 7095", "6003 8155", "5033", "6141 8067 3058 2127 6254",
    ),
    "rank_crowd": (
        "5033 5047 5358 5179 8155 6141 6239 6210 6107 5295 5260 5063 5049 5236 3048 5045 5015 5018 6003 2011 5360 5262 5394 6334 2096",
        "5033 6141", "5033 5047 6141 5295 5260", "5033 6141 6003 8155 2011 5360 5262 5394 6107 5358",
        "5033 6141 5295", "5033 6141 5047 6003 8155", "5033 6141", "6141", "5033 6141 2011 5360 6003",
    ),
    "ptdf_adoption": (
        "5033 2011 5360 6003 8155 5262 5263 5394 3046 6334 2096 3088 5451 5236 5479 2017 8112 3053 6107 5388 6141 3048 5045 5295 5260",
        "2011 6003", "5360 8155 5262 5394 6334", "2127 3058 5049 5358 6062 6197 6254 8043 8057 8126",
        "2011 5360 8155", "5033 6003 2011 5360 8155", "2011 5360", "6003", "8155 6003 5263 5394 3053",
    ),
}

ARCHETYPES = (
    ("25 small sites", 60, .10, 0),
    ("two bulk grid sites", 750, 0, 0),
    ("five backed sites", 300, .20, 0),
    ("ten mid-size sites", 150, .08, 0),
    ("three grid-oriented sites", 500, .04, 0),
    ("five mixed self-supply sites", 300, (.25, .10, .50, .75, 0), 0),
    ("two hybrid sites", 750, .45, 150),
    ("single high-self-supply site", 1500, .65, 0),
    ("five alternative sites", 300, .15, 0),
)

COLOCATED_STRESS_FIELD = "all_at_5033"
COLOCATED_BATTERY_FIELD = "all_at_5033_with_batteries"
COLOCATED_LARGE_BATTERY_FIELD = "all_at_5033_with_85mw_batteries"
COLOCATED_RIVAL_BATTERY_POWER = {
    COLOCATED_STRESS_FIELD: 0.0,
    COLOCATED_BATTERY_FIELD: 5.5,
    COLOCATED_LARGE_BATTERY_FIELD: 85.0,
}


def rival_plans(field):
    if field in COLOCATED_RIVAL_BATTERY_POWER:
        power = COLOCATED_RIVAL_BATTERY_POWER[field]
        plan = Plan((SiteProposal("5033", 1500, 0, power, 4 * power),))
        label = "single site at 5033 with storage" if power else "single grid-only site at 5033"
        return {f"rival-{i:02d}": (label, plan) for i in range(1, 10)}
    plans = {}
    for i, ((label, size, fractions, storage), locations) in enumerate(
        zip(ARCHETYPES, TOPOLOGY[field], strict=True), 1
    ):
        buses = locations.split()
        assert len(set(buses)) == len(buses) and len(buses) * size == 1500
        if isinstance(fractions, (int, float)):
            fractions = [fractions] * len(buses)
        sites = tuple(
            SiteProposal(bus, size, round(size * fraction, 6), storage, 4 * storage)
            for bus, fraction in zip(buses, fractions, strict=True)
        )
        plans[f"rival-{i:02d}"] = (label, Plan(sites))
    return plans


@contextmanager
def peak_day_feasibility_check():
    """Use the instructor's daily LP to rule out a full class award early."""
    from ercot_game import batch_evaluation
    from tools.activsg2000 import allocation, dcopf

    original = batch_evaluation._dispatch_plans
    evidence = {}

    def dispatch(artifact_dir, plans, period_indices, **options):
        if not evidence:
            source = options.get("source_period_indices") or period_indices
            sites = batch_evaluation._allocation_sites(plans, period_indices)
            day = allocation._Day(str(artifact_dir), sites, source, tuple(range(96, 120)),
                                  1.0, "gurobi", 1, None)
            try:
                shed, _ = day.shed([1.0] * len(sites))
            finally:
                day.screened._model.dispose()
            evidence["peak_day_unavoidable_shed_mwh_at_full_award"] = shed
            if shed > allocation.SHED_TOLERANCE_MWH:
                raise dcopf.DCOPFInfeasible("full award infeasible by instructor peak-day LP")
        return original(artifact_dir, plans, period_indices, **options)

    batch_evaluation._dispatch_plans = dispatch
    try:
        yield evidence
    finally:
        batch_evaluation._dispatch_plans = original


def evaluate(job, rivals=None, locations=None, *, screened_hours=ALLOCATION_SCREENED_HOURS, our_plan=None):
    output, field, location, generation, power, feasibility_first = job
    generator_label = str(generation).removesuffix(".0")
    battery_label = str(power).removesuffix(".0")
    code = f"{field}__{location}__g{generator_label}_p{battery_label}"
    path = output / code
    path.mkdir(parents=True, exist_ok=True)
    result_path = path / "result.json"
    start = perf_counter()
    result = dict(field=field, location=location, generator_mw=generation, battery_power_mw=power)
    try:
        context = load_week2_context()
        scenarios = rival_plans(field) if rivals is None else rivals
        if our_plan is None:
            if locations is None:
                locations = PORTFOLIOS.get(location, (location,))
            count = len(locations)
            our_plan = Plan(tuple(
                SiteProposal(bus, 1500 / count, generation / count, power / count, 4 * power / count)
                for bus in locations
            ))
        inputs = path / "inputs"
        inputs.mkdir(exist_ok=True)
        files = []
        for owner, (_, plan) in {"our-team": ("candidate", our_plan), **scenarios}.items():
            file = inputs / (owner + ".csv")
            owner_context = replace(context, team_id=owner)
            if file.exists():
                if file.read_text() != plan_csv(plan, owner_context):
                    raise ValueError(f"Saved input differs for {owner}")
            else:
                export_plan(plan, owner_context, file)
            files.append(file)
        if result_path.exists():
            prior = json.loads(result_path.read_text())
            if (prior["status"] == "valid"
                    and prior["scenario_sha256"] == context.scenario_fingerprint
                    and prior["rules_sha256"] == context.rules_fingerprint
                    and prior["evaluator"] == EVALUATOR_VERSION):
                return prior
        rules = load_scoring_rules(context.rules_file, artifact_dir=context.scenario_dir, horizon=context.horizon)
        feasibility = peak_day_feasibility_check() if feasibility_first else nullcontext({})
        with feasibility as precheck:
            evaluated = evaluate_csv_batch(
                files, artifact_dir=context.scenario_dir, horizon=context.horizon, rules=rules,
                submission_number=1, energy_cost_enabled=False, dispatch_workers=1,
                storage_solver="monolithic", storage_parallel_workers=1, storage_solver_backend="gurobi",
                storage_wall_time_limit_seconds=300, allocation_screened_hours=screened_hours,
            )
        if (evaluated.rejected_submissions or len(evaluated.team_scores) != 10
                or not all(s.valid and s.feasible for s in evaluated.team_scores)
                or evaluated.competition_scope not in {"joint", "joint_projection"}
                or evaluated.dispatch is None or len(evaluated.dispatch.periods) != context.horizon):
            raise RuntimeError(f"Invalid joint result ({evaluated.competition_scope}); scores: "
                               f"{[(s.team_id, s.valid, s.feasible) for s in evaluated.team_scores]}")
        plan = next(p for p in evaluated.evaluated_plans if p.team_id == "our-team")
        score = next(s for s in evaluated.team_scores if s.team_id == "our-team")
        allocated = fsum(site.connection_capacity_mw for site in plan.sites)
        assert 0 <= allocated <= 1500 + 1e-5
        annual_hours = fsum(rules.weight_for(i) for i in range(context.horizon)) / rules.present_value_factor
        assert abs(score.served_load_mwh - allocated * annual_hours) <= 1
        hours = evaluated.dispatch.periods
        generator = [fsum(p.generator_dispatch_mw_by_team.get("our-team", {}).values()) for p in hours]
        charge = [fsum((p.storage_charge_mw_by_team or {}).get("our-team", {}).values()) for p in hours]
        discharge = [fsum((p.storage_discharge_mw_by_team or {}).get("our-team", {}).values()) for p in hours]
        result.update(status="valid", allocated_mw=allocated, service_fraction=allocated / 1500,
                      score_usd=score.score, score_rank=score.rank,
                      class_allocated_mw=fsum(site.connection_capacity_mw for p in evaluated.evaluated_plans
                                             for site in p.sites),
                      competition_scope=evaluated.competition_scope, evaluator=EVALUATOR_VERSION,
                      scenario_sha256=context.scenario_fingerprint, rules_sha256=context.rules_fingerprint,
                      allocation_screened_hours=screened_hours,
                      max_generator_dispatch_mw=max(generator), max_battery_charge_mw=max(charge),
                      max_battery_discharge_mw=max(discharge),
                      hours_with_battery_discharge=sum(v > 1e-5 for v in discharge),
                      feasibility_precheck=precheck,
                      our_sites=[asdict(s) for s in plan.sites], team_scores=[asdict(s) for s in evaluated.team_scores])
        if COLOCATED_RIVAL_BATTERY_POWER.get(field, 0):
            result["hourly_class_storage"] = [
                {
                    "period": period.period_index,
                    "grid_import_mw": fsum((period.grid_purchase_mw_by_team or {}).values()),
                    "charge_mw": fsum(
                        value for assets in (period.storage_charge_mw_by_team or {}).values()
                        for value in assets.values()
                    ),
                    "discharge_mw": fsum(
                        value for assets in (period.storage_discharge_mw_by_team or {}).values()
                        for value in assets.values()
                    ),
                }
                for period in hours
            ]
    except Exception as exc:
        import traceback

        result.update(status="failed", error=str(exc))
        (path / "error.log").write_text(traceback.format_exc())
    result["wall_time_s"] = perf_counter() - start
    save_json(result_path, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--field", choices=(*TOPOLOGY, *COLOCATED_RIVAL_BATTERY_POWER), action="append")
    parser.add_argument("--location", choices=(*BUS_CHOICES, *PORTFOLIOS), action="append")
    parser.add_argument("--equipment", metavar="G,P", action="append")
    parser.add_argument("--peak-day-feasibility-first", action="store_true")
    args = parser.parse_args()
    equipment = [tuple(map(float, spec.split(","))) for spec in (args.equipment or ["0,0"])]
    permutations = (
        (args.output, field, loc, gen, power, args.peak_day_feasibility_first)
        for field in (args.field or TOPOLOGY)
        for loc in (args.location or (*BUS_CHOICES, *PORTFOLIOS))
        for gen, power in equipment
    )
    with ProcessPoolExecutor(max_workers=args.jobs) as executor:
        for future in as_completed([executor.submit(evaluate, job) for job in permutations]):
            result = future.result()
            compact = {k: v for k, v in result.items() if k not in {"our_sites", "team_scores", "hourly_class_storage"}}
            print(json.dumps(compact), flush=True)


if __name__ == "__main__":
    main()
