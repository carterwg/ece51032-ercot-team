"""Prepare and run reproducible nine-team Week 2 strategy scenarios."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter
from typing import Any


ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
SOURCE_REVISION = "7a402e772a10d018755f866f45c4112f04b0ce3a"
TEAM7 = "7"
TEAMS = tuple(str(team_id) for team_id in range(1, 10))
RIVALS = tuple(team_id for team_id in TEAMS if team_id != TEAM7)
REQUEST_MW = 1500.0
HORIZON = 120
SEED = 20261202
CSV_HEADER = (
    "team_id",
    "site_id",
    "bus_id",
    "connection_capacity_mw",
    "generator_capacity_mw",
    "storage_power_mw",
    "storage_energy_mwh",
)
HOSTING_TOP20 = (
    "3048", "5045", "5179", "5033", "5049", "5236", "6107", "5260", "5015",
    "5018", "5358", "5047", "5083", "5350", "6292", "6003", "8082", "5384",
    "5295", "8043",
)
PTDF_PORTFOLIO = ("5033", "2011", "5360", "6003", "8155")
HOSTING_PORTFOLIO = ("3048", "5045", "5179", "5033", "5049")
PTDF_RIVAL_BUSES = ("5033", "2011", "5360", "6003", "8155", "5262", "5263", "5394")
RIVAL_ASSETS = {
    "1": (100.0, 0.0),
    "2": (200.0, 0.0),
    "3": (0.0, 50.0),
    "4": (0.0, 100.0),
    "5": (100.0, 50.0),
    "6": (0.0, 0.0),
    "8": (0.0, 0.0),
    "9": (0.0, 0.0),
}
SCENARIO_FIELDS = (
    "scenario_id",
    "submission_type",
    "candidate_key",
    "rival_profile",
    "base_s1_scenario_id",
    "team_count",
    "class_requested_connection_mw",
    "team7_site_count",
    "team7_site_split",
    "team7_generator_mw",
    "team7_battery_power_mw",
    "team7_battery_energy_mwh",
    "battery_duration_hours",
    "battery_round_trip_efficiency",
    "rival_assumptions",
    "seed",
    "input_directory",
)
RESULT_FIELDS = (
    "scenario_id",
    "submission_type",
    "candidate_key",
    "rival_profile",
    "base_s1_scenario_id",
    "team_id",
    "requested_connection_mw",
    "grid_request_mw",
    "allocated_connection_mw",
    "allocated_grid_mw",
    "allocation_fraction",
    "service_fraction",
    "curtailed_mw",
    "curtailed_grid_request_mw",
    "service_rank",
    "allocation_rank",
    "score",
    "score_rank",
    "served_load_mwh",
    "it_value",
    "energy_cost",
    "generator_operating_cost",
    "generator_capital_cost",
    "site_cost",
    "storage_capital_cost",
    "valid",
    "feasible",
    "plan_validation_status",
    "competition_scope",
    "run_status",
    "wall_time_s",
    "evaluation_period_count",
    "site_allocation_fractions_json",
    "team7_site_split",
    "team7_generator_mw",
    "team7_battery_power_mw",
    "team7_battery_energy_mwh",
    "error",
)


def source_paths() -> tuple[Path, Path, Path]:
    raw = os.environ.get("ERCOT_WEEK2_EVALUATOR")
    if not raw:
        raise RuntimeError("Set ERCOT_WEEK2_EVALUATOR to the instructor checkout.")
    source = Path(raw).resolve()
    expected_python = source / ".venv" / "Scripts" / "python.exe"
    if Path(sys.executable).resolve() != expected_python.resolve():
        raise RuntimeError(
            f"Wrong Python interpreter: {sys.executable}; activate {expected_python.parent} first."
        )
    artifact = source / "data" / "processed" / "activsg2000_representative_v1"
    rules = source / "data" / "teaching" / "dispatch_scoring_rules_representative_v1.json"
    release = source / "data" / "teaching" / "game_release_representative_v1.json"
    if not artifact.is_dir() or not rules.is_file() or not release.is_file():
        raise RuntimeError(f"Incomplete released source checkout: {source}")
    head = subprocess.run(
        ["git", "-C", str(source), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if head != SOURCE_REVISION:
        raise RuntimeError(f"Expected course revision {SOURCE_REVISION}, found {head}.")
    release_data = json.loads(release.read_text(encoding="utf-8"))
    if release_data.get("max_team_connection_capacity_mw") != REQUEST_MW:
        raise RuntimeError("Course release does not specify the 1,500 MW team cap.")
    if release_data.get("horizon") != HORIZON:
        raise RuntimeError("Course release does not specify the 120-period horizon.")
    return source, artifact, rules


def scenario_id(submission: int, key: str, profile: str) -> str:
    return f"s{submission}__{key}__rival_{profile}"


def s1_base_id(profile: str) -> str:
    return scenario_id(1, "single_grid_b3048", profile)


def rival_buses() -> dict[str, tuple[str, ...]]:
    chooser = random.Random(SEED)
    available = [bus for bus in HOSTING_TOP20 if bus != "3048"]
    dispersed = tuple(chooser.sample(available, len(RIVALS)))
    if len(set(dispersed)) != len(RIVALS):
        raise RuntimeError("Random rival placement unexpectedly contains duplicate buses.")
    return {
        "clustered": tuple("3048" for _ in RIVALS),
        "dispersed": dispersed,
        "mixed_assets": PTDF_RIVAL_BUSES,
    }


def add_case(
    cases: list[dict[str, Any]],
    submission: int,
    candidate_key: str,
    buses: tuple[str, ...],
    profile: str,
    generator_mw: float = 0.0,
    battery_power_mw: float = 0.0,
    *,
    base_profile: str | None = None,
) -> None:
    if len(buses) < 1 or len(set(buses)) != len(buses):
        raise ValueError(f"Invalid Team 7 site buses for {candidate_key}: {buses}")
    if not math.isclose(sum(REQUEST_MW / len(buses) for _ in buses), REQUEST_MW):
        raise ValueError(f"Team 7 request is not {REQUEST_MW:g} MW for {candidate_key}.")
    if generator_mw < 0 or generator_mw > REQUEST_MW:
        raise ValueError(f"Generator request outside allowed range for {candidate_key}.")
    if battery_power_mw < 0 or battery_power_mw > REQUEST_MW:
        raise ValueError(f"Battery power outside allowed range for {candidate_key}.")
    if generator_mw > REQUEST_MW or battery_power_mw > REQUEST_MW:
        raise ValueError(f"Equipment exceeds connection capacity for {candidate_key}.")
    selected_base = base_profile or profile
    phase = f"s{submission}"
    identifier = scenario_id(submission, candidate_key, profile)
    split = ";".join(
        f"{bus}:{REQUEST_MW / len(buses):.6f}" for bus in buses
    )
    cases.append(
        {
            "scenario_id": identifier,
            "submission_type": f"Submission {submission}",
            "candidate_key": candidate_key,
            "rival_profile": profile,
            "base_s1_scenario_id": s1_base_id(selected_base) if submission == 2 else "",
            "team_count": 9,
            "class_requested_connection_mw": 9 * REQUEST_MW,
            "team7_site_count": len(buses),
            "team7_site_split": split,
            "team7_generator_mw": generator_mw,
            "team7_battery_power_mw": battery_power_mw,
            "team7_battery_energy_mwh": 4 * battery_power_mw,
            "battery_duration_hours": 4.0 if battery_power_mw else 0.0,
            "battery_round_trip_efficiency": 1.0 if battery_power_mw else "",
            "rival_assumptions": profile,
            "seed": SEED if profile == "dispersed" else "",
            "input_directory": str(
                Path("inputs") / phase / identifier / "submissions"
            ),
            "team7_buses": buses,
        }
    )


def build_cases(submission: int) -> list[dict[str, Any]]:
    profiles = ("clustered", "dispersed", "mixed_assets")
    cases: list[dict[str, Any]] = []
    for profile in profiles:
        for bus in HOSTING_TOP20:
            add_case(cases, submission, f"single_grid_b{bus}", (bus,), profile)
        for portfolio_name, portfolio in (
            ("hosting", HOSTING_PORTFOLIO),
            ("ptdf", PTDF_PORTFOLIO),
        ):
            for count in (2, 3, 4, 5):
                add_case(
                    cases,
                    submission,
                    f"split_{portfolio_name}_n{count}",
                    portfolio[:count],
                    profile,
                )
        for generator in (50, 100, 200, 500, 1000):
            add_case(
                cases,
                submission,
                f"single_gen_g{generator}",
                ("3048",),
                profile,
                generator_mw=float(generator),
            )
        for power in (50, 100, 200, 500):
            add_case(
                cases,
                submission,
                f"single_battery_p{power}",
                ("3048",),
                profile,
                battery_power_mw=float(power),
            )
        for generator, power in ((100, 50), (200, 100), (500, 100), (1000, 200)):
            add_case(
                cases,
                submission,
                f"single_hybrid_g{generator}_p{power}",
                ("3048",),
                profile,
                generator_mw=float(generator),
                battery_power_mw=float(power),
            )
        for portfolio_name, portfolio in (
            ("hosting", HOSTING_PORTFOLIO),
            ("ptdf", PTDF_PORTFOLIO),
        ):
            add_case(
                cases,
                submission,
                f"split_hybrid_{portfolio_name}_n3_g500_p100",
                portfolio[:3],
                profile,
                generator_mw=500.0,
                battery_power_mw=100.0,
            )
    return cases


def plan_for_team(case: dict[str, Any], team_id: str, submission: int) -> list[dict[str, Any]]:
    site_rows: list[dict[str, Any]] = []
    if team_id == TEAM7:
        buses = case["team7_buses"]
        total_generator = float(case["team7_generator_mw"])
        total_power = float(case["team7_battery_power_mw"])
    else:
        buses = rival_buses()[case["rival_profile"]]
        total_generator, total_power = (
            RIVAL_ASSETS.get(team_id, (0.0, 0.0))
            if case["rival_profile"] == "mixed_assets"
            else (0.0, 0.0)
        )
    connection = REQUEST_MW / len(buses)
    generator = total_generator / len(buses)
    power = total_power / len(buses)
    for index, bus in enumerate(buses, start=1):
        if generator > connection + 1e-8 or power > connection + 1e-8:
            raise ValueError(f"Equipment exceeds site connection at {bus} in {case['scenario_id']}.")
        site_rows.append(
            {
                "team_id": team_id,
                "site_id": f"w2s{submission}_{case['scenario_id']}_{team_id}_{index:02d}",
                "bus_id": bus,
                "connection_capacity_mw": connection,
                "generator_capacity_mw": generator,
                "storage_power_mw": power,
                "storage_energy_mwh": 4 * power,
            }
        )
    return site_rows


def csv_text(rows: list[dict[str, Any]]) -> str:
    from io import StringIO

    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=CSV_HEADER, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                name: (
                    f"{row[name]:.6f}"
                    if name.endswith("_mw") or name.endswith("_mwh")
                    else row[name]
                )
                for name in CSV_HEADER
            }
        )
    return buffer.getvalue()


def write_exact(path: Path, text: str) -> None:
    if path.exists():
        if path.read_text(encoding="utf-8") != text:
            raise FileExistsError(f"Refusing to overwrite differing file: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def prepare_cases() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    s1_cases = build_cases(1)
    s2_cases = build_cases(2)
    scenarios = s1_cases + s2_cases
    if len(s1_cases) < 100 or len(s2_cases) < 100:
        raise RuntimeError("Each submission design must include at least 100 class scenarios.")
    ids = [(case["submission_type"], case["scenario_id"]) for case in scenarios]
    if len(ids) != len(set(ids)):
        raise RuntimeError("Scenario identifiers are not unique.")
    design_path = OUT / "scenario_design.csv"
    design_rows = [{field: case[field] for field in SCENARIO_FIELDS} for case in scenarios]
    write_csv_exact(design_path, SCENARIO_FIELDS, design_rows)
    for submission, cases in ((1, s1_cases), (2, s2_cases)):
        for case in cases:
            for team_id in TEAMS:
                rows = plan_for_team(case, team_id, submission)
                path = OUT / case["input_directory"] / f"team_{team_id}.csv"
                write_exact(path, csv_text(rows))
    return s1_cases, s2_cases


def write_csv_exact(path: Path, fields: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    from io import StringIO

    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write_exact(path, buffer.getvalue())


def validate_case(case: dict[str, Any], submission: int, artifact: Path) -> list[dict[str, Any]]:
    from ercot_game.csv_validator import validate_csv_submission

    folder = OUT / case["input_directory"]
    rows = []
    prior_site_ids: dict[str, set[str]] = {}
    if submission == 2:
        s1 = next(
            item
            for item in build_cases(1)
            if item["scenario_id"] == case["base_s1_scenario_id"]
        )
        for team_id in TEAMS:
            prior = plan_for_team(s1, team_id, 1)
            prior_site_ids[team_id] = {row["site_id"] for row in prior}
    for team_id in TEAMS:
        path = folder / f"team_{team_id}.csv"
        report = validate_csv_submission(
            path,
            artifact_dir=artifact,
            max_generator_to_connection_ratio=1.0,
            max_team_connection_capacity_mw=REQUEST_MW,
        )
        if submission == 2:
            current_ids = {row["site_id"] for row in plan_for_team(case, team_id, 2)}
            duplicates = current_ids & prior_site_ids[team_id]
            if duplicates:
                raise ValueError(f"Submission 2 reuses site IDs for Team {team_id}: {duplicates}")
        rows.append(
            {
                "scenario_id": case["scenario_id"],
                "submission_type": case["submission_type"],
                "team_id": team_id,
                "csv_path": str(path),
                "valid": report.valid,
                "site_count": report.site_count,
                "row_count": report.row_count,
                "total_connection_capacity_mw": sum(
                    float(row["connection_capacity_mw"])
                    for row in plan_for_team(case, team_id, submission)
                ),
                "issues": json.dumps([issue.message for issue in report.issues]),
            }
        )
        if not report.valid:
            raise ValueError(f"Official CSV validator rejected {path}: {rows[-1]['issues']}")
    return rows


def invoke(command: list[str], output_dir: Path, *, timeout: int = 1800) -> tuple[int, float]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Refusing to overwrite non-empty run directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    completed = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
        env=os.environ.copy(),
    )
    wall = perf_counter() - started
    (output_dir / "command.json").write_text(
        json.dumps({"command": command, "wall_time_s": wall, "return_code": completed.returncode}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    (output_dir / "stdout.txt").write_text(completed.stdout, encoding="utf-8")
    (output_dir / "stderr.txt").write_text(completed.stderr, encoding="utf-8")
    return completed.returncode, wall


def evaluator_command(args: list[str]) -> list[str]:
    return [sys.executable, "-m", "ercot_game.batch_cli", *args]


def run_batch(
    case: dict[str, Any],
    submission: int,
    artifact: Path,
    rules: Path,
    output_dir: Path,
    *,
    base_load_from: Path | None = None,
) -> tuple[int, float]:
    command = evaluator_command(
        [
            "run",
            "--submissions-dir",
            str(OUT / case["input_directory"]),
            "--artifact-dir",
            str(artifact),
            "--rules",
            str(rules),
            "--week",
            "2",
            "--submission-number",
            str(submission),
            "--workers",
            "1",
            "--solver-threads",
            "1",
            "--solver-backend",
            "highs",
            "--output-mode",
            "full" if case.get("pilot_full", False) or case.get("dispatch_sample", False) else "compact",
            "--output-dir",
            str(output_dir),
        ]
    )
    if base_load_from is not None:
        command.extend(["--base-load-from", str(base_load_from)])
    return invoke(command, output_dir)


def build_s2_base(source_s1: Path, artifact: Path, output_dir: Path) -> tuple[int, float]:
    command = evaluator_command(
        [
            "base-load",
            "--base-load-from",
            str(source_s1),
            "--artifact-dir",
            str(artifact),
            "--workers",
            "1",
            "--output-dir",
            str(output_dir),
        ]
    )
    return invoke(command, output_dir)


def run_pilot(
    s1_cases: list[dict[str, Any]],
    s2_cases: list[dict[str, Any]],
    artifact: Path,
    rules: Path,
) -> None:
    pilot_root = OUT / "pilot"
    if pilot_root.exists() and any(pilot_root.iterdir()):
        raise FileExistsError(f"Pilot already exists; refusing to overwrite: {pilot_root}")
    by_id = {case["scenario_id"]: case for case in s1_cases + s2_cases}
    pilot_s1_ids = (
        s1_base_id("mixed_assets"),
        scenario_id(1, "single_hybrid_g100_p50", "mixed_assets"),
    )
    started = perf_counter()
    s1_outputs: dict[str, Path] = {}
    pilot_validation: list[dict[str, Any]] = []
    for identifier in pilot_s1_ids:
        case = by_id[identifier]
        case["pilot_full"] = True
        pilot_validation.extend(validate_case(case, 1, artifact))
        output = pilot_root / "submission_1" / identifier / "results"
        code, wall = run_batch(case, 1, artifact, rules, output)
        s1_outputs[identifier] = output
        if code != 0:
            raise RuntimeError(f"Pilot Submission 1 failed ({identifier}); see {output}")
        print(f"pilot S1 {identifier}: {wall:.1f} seconds", flush=True)
    base_id = s1_base_id("mixed_assets")
    base_output = pilot_root / "submission_2" / "base_load" / "mixed_assets"
    code, wall = build_s2_base(s1_outputs[base_id], artifact, base_output)
    if code != 0:
        raise RuntimeError(f"Pilot base-load validation failed; see {base_output}")
    print(f"pilot S2 base-load validation: {wall:.1f} seconds", flush=True)
    s2_case = next(
        case
        for case in s2_cases
        if case["candidate_key"] == "split_hybrid_ptdf_n3_g500_p100"
        and case["rival_profile"] == "mixed_assets"
    )
    pilot_validation.extend(validate_case(s2_case, 2, artifact))
    s2_case["pilot_full"] = True
    s2_output = pilot_root / "submission_2" / s2_case["scenario_id"] / "results"
    code, wall = run_batch(s2_case, 2, base_output, rules, s2_output)
    if code != 0:
        raise RuntimeError(f"Pilot Submission 2 failed ({s2_case['scenario_id']}); see {s2_output}")
    write_csv_exact(pilot_root / "validation.csv", tuple(pilot_validation[0]), pilot_validation)
    total_wall = perf_counter() - started
    pilot = {
        "status": "passed",
        "team_count": 9,
        "s1_scenarios": list(pilot_s1_ids),
        "s2_scenario": s2_case["scenario_id"],
        "base_validation_periods": HORIZON,
        "total_wall_time_s": total_wall,
        "s1_mean_seconds_per_case": total_wall / 3,
        "estimated_129_per_submission_seconds": total_wall / 3 * 129,
        "estimated_129_per_submission_hours": total_wall / 3 * 129 / 3600,
        "note": "The estimate is a rough wall-clock projection from two S1 batches, one base-load validation, and one S2 batch.",
    }
    (pilot_root / "pilot_summary.json").write_text(
        json.dumps(pilot, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(pilot, indent=2), flush=True)


def run_full(
    s1_cases: list[dict[str, Any]],
    s2_cases: list[dict[str, Any]],
    artifact: Path,
    rules: Path,
) -> None:
    all_validation: list[dict[str, Any]] = []
    outcomes: list[dict[str, Any]] = []
    s1_outputs: dict[str, Path] = {}
    profiles = ("clustered", "dispersed", "mixed_assets")
    dispatch_keys = {
        "single_gen_g500",
        "single_battery_p100",
        "single_hybrid_g500_p100",
        "split_hybrid_ptdf_n3_g500_p100",
    }
    for cases, submission in ((s1_cases, 1), (s2_cases, 2)):
        for case in cases:
            all_validation.extend(validate_case(case, submission, artifact))
    validation_path = OUT / "validation.csv"
    write_csv_exact(validation_path, tuple(all_validation[0]), all_validation)
    for case in s1_cases:
        case["dispatch_sample"] = (
            case["candidate_key"] in dispatch_keys
            and case["rival_profile"] == "dispersed"
        )
        output = OUT / "runs" / "submission_1" / case["scenario_id"] / "results"
        started = perf_counter()
        try:
            code, wall = run_batch(case, 1, artifact, rules, output)
            status = "success" if code == 0 else "failed"
            error = "" if code == 0 else f"batch CLI exit code {code}"
        except Exception as exc:
            wall = perf_counter() - started
            status = "failed"
            error = str(exc)
            output.mkdir(parents=True, exist_ok=True)
            (output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        if case["scenario_id"] in {
            s1_base_id(profile) for profile in profiles
        } and status == "success":
            s1_outputs[case["scenario_id"]] = output
        outcomes.extend(result_rows(case, 1, output, status, wall, error))
        print(f"S1 {case['scenario_id']} {status} {wall:.1f}s", flush=True)
    base_outputs: dict[str, Path] = {}
    for profile in profiles:
        identifier = s1_base_id(profile)
        if identifier not in s1_outputs:
            base_outputs[profile] = Path()
            continue
        output = OUT / "runs" / "submission_2" / "base_load" / profile
        started = perf_counter()
        try:
            code, wall = build_s2_base(s1_outputs[identifier], artifact, output)
            status = "success" if code == 0 else "failed"
            error = "" if code == 0 else f"base-load CLI exit code {code}"
        except Exception as exc:
            wall = perf_counter() - started
            status = "failed"
            error = str(exc)
            output.mkdir(parents=True, exist_ok=True)
            (output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        if status == "success":
            base_outputs[profile] = output
        else:
            base_outputs[profile] = Path()
        print(f"S2 base {profile} {status} {wall:.1f}s", flush=True)
    for case in s2_cases:
        profile = case["rival_profile"]
        base_artifact = base_outputs.get(profile, Path())
        base_s1_output = s1_outputs.get(s1_base_id(profile), Path())
        output = OUT / "runs" / "submission_2" / case["scenario_id"] / "results"
        started = perf_counter()
        if not base_artifact.is_dir() or not base_s1_output.is_dir():
            status = "failed"
            error = f"missing validated S1 carryover for profile {profile}"
            wall = 0.0
            output.mkdir(parents=True, exist_ok=True)
            (output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        else:
            case["dispatch_sample"] = (
                case["candidate_key"] in dispatch_keys
                and case["rival_profile"] == "dispersed"
            )
            try:
                code, wall = run_batch(
                    case,
                    2,
                    artifact,
                    rules,
                    output,
                    base_load_from=base_s1_output,
                )
                status = "success" if code == 0 else "failed"
                error = "" if code == 0 else f"batch CLI exit code {code}"
            except Exception as exc:
                wall = perf_counter() - started
                status = "failed"
                error = str(exc)
                output.mkdir(parents=True, exist_ok=True)
                (output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        outcomes.extend(result_rows(case, 2, output, status, wall, error))
        print(f"S2 {case['scenario_id']} {status} {wall:.1f}s", flush=True)
    write_csv_exact(OUT / "results_all_teams.csv", RESULT_FIELDS, outcomes)
    team7_rows = [row for row in outcomes if row["team_id"] == TEAM7]
    write_csv_exact(OUT / "team7_comparison.csv", RESULT_FIELDS, team7_rows)
    verify_results(outcomes, s1_cases, s2_cases)


def result_rows(
    case: dict[str, Any],
    submission: int,
    output: Path,
    status: str,
    wall: float,
    error: str,
) -> list[dict[str, Any]]:
    leaderboard_path = output / "leaderboard.csv"
    leaderboard: list[dict[str, str]] = []
    eval_periods: Any = ""
    if status == "success" and leaderboard_path.is_file():
        with leaderboard_path.open(newline="", encoding="utf-8") as handle:
            leaderboard = list(csv.DictReader(handle))
        evaluation_path = output / "evaluation.json"
        if evaluation_path.is_file():
            evaluation = json.loads(evaluation_path.read_text(encoding="utf-8"))
            eval_periods = evaluation.get("period_indices", HORIZON)
            if isinstance(eval_periods, list):
                eval_periods = len(eval_periods)
            elif isinstance(eval_periods, int):
                eval_periods = HORIZON if eval_periods == HORIZON else eval_periods
    by_team = {row.get("team_id", ""): row for row in leaderboard}
    interim: list[dict[str, Any]] = []
    for team_id in TEAMS:
        score = by_team.get(team_id, {})
        valid = score.get("valid", "")
        feasible = score.get("feasible", "")
        fraction_raw = score.get("service_fraction", "")
        fraction = float(fraction_raw) if fraction_raw not in {"", None} else None
        plan_path = OUT / case["input_directory"] / f"team_{team_id}.csv"
        with plan_path.open(newline="", encoding="utf-8") as handle:
            plan = list(csv.DictReader(handle))
        connection_request = sum(float(site["connection_capacity_mw"]) for site in plan)
        grid_request = sum(
            float(site["connection_capacity_mw"])
            - float(site["generator_capacity_mw"])
            for site in plan
        )
        diagnostic = output / "diagnostics" / f"{team_id}.json"
        fractions = ""
        allocated_connection = None
        allocated_grid = None
        allocation_fraction = None
        if diagnostic.is_file():
            payload = json.loads(diagnostic.read_text(encoding="utf-8"))
            projection = payload.get("projection")
            if isinstance(projection, dict):
                site_fractions = projection.get("site_fraction", {})
                fractions = json.dumps(site_fractions, sort_keys=True)
                allocated_connection = sum(
                    float(site["connection_capacity_mw"])
                    * float(site_fractions.get(site["site_id"], 0.0))
                    for site in plan
                )
                allocated_grid = sum(
                    (
                        float(site["connection_capacity_mw"])
                        - float(site["generator_capacity_mw"])
                    )
                    * float(site_fractions.get(site["site_id"], 0.0))
                    for site in plan
                )
                allocation_fraction = (
                    allocated_connection / connection_request
                    if connection_request
                    else None
                )
        interim.append(
            {
                "scenario_id": case["scenario_id"],
                "submission_type": case["submission_type"],
                "candidate_key": case["candidate_key"],
                "rival_profile": case["rival_profile"],
                "base_s1_scenario_id": case["base_s1_scenario_id"],
                "team_id": team_id,
                "requested_connection_mw": connection_request,
                "grid_request_mw": grid_request,
                "allocated_connection_mw": allocated_connection,
                "allocated_grid_mw": allocated_grid,
                "allocation_fraction": allocation_fraction,
                "service_fraction": fraction,
                "curtailed_mw": (
                    connection_request - allocated_connection
                    if allocated_connection is not None
                    else ""
                ),
                "curtailed_grid_request_mw": (
                    grid_request - allocated_grid
                    if allocated_grid is not None
                    else ""
                ),
                "service_rank": "",
                "allocation_rank": "",
                "score": score.get("score", ""),
                "score_rank": score.get("rank", ""),
                "served_load_mwh": score.get("served_load_mwh", ""),
                "it_value": score.get("it_value", ""),
                "energy_cost": score.get("energy_cost", ""),
                "generator_operating_cost": score.get("generator_operating_cost", ""),
                "generator_capital_cost": score.get("generator_capital_cost", ""),
                "site_cost": score.get("site_cost", ""),
                "storage_capital_cost": score.get("storage_capital_cost", ""),
                "valid": valid,
                "feasible": feasible,
                "plan_validation_status": "passed",
                "competition_scope": score.get("competition_scope", ""),
                "run_status": (
                    status if status != "success" else ("success" if score else "missing_result")
                ),
                "wall_time_s": f"{wall:.6f}",
                "evaluation_period_count": eval_periods,
                "site_allocation_fractions_json": fractions,
                "team7_site_split": case["team7_site_split"],
                "team7_generator_mw": case["team7_generator_mw"],
                "team7_battery_power_mw": case["team7_battery_power_mw"],
                "team7_battery_energy_mwh": case["team7_battery_energy_mwh"],
                "error": error if status != "success" or not score else "",
            }
        )
    rankable_service = [
        row for row in interim if row["service_fraction"] not in ("", None)
    ]
    rankable_allocation = [
        row for row in interim if row["allocated_connection_mw"] not in ("", None)
    ]
    for row in interim:
        if row["service_fraction"] not in ("", None):
            value = float(row["service_fraction"])
            row["service_rank"] = 1 + sum(
                float(other["service_fraction"]) > value + 1e-8
                for other in rankable_service
            )
        if row["allocated_connection_mw"] not in ("", None):
            value = float(row["allocated_connection_mw"])
            row["allocation_rank"] = 1 + sum(
                float(other["allocated_connection_mw"]) > value + 1e-8
                for other in rankable_allocation
            )
    return interim


def verify_results(
    outcomes: list[dict[str, Any]],
    s1_cases: list[dict[str, Any]],
    s2_cases: list[dict[str, Any]],
) -> None:
    expected = len(s1_cases) + len(s2_cases)
    keys = {(row["scenario_id"], row["team_id"]) for row in outcomes}
    if len(keys) != expected * 9:
        raise RuntimeError(f"Expected {expected * 9} scenario/team rows, got {len(keys)}.")
    if len(outcomes) != len(keys):
        raise RuntimeError("Duplicate scenario/team result rows detected.")
    for case in s1_cases + s2_cases:
        expected_teams = set(TEAMS)
        rows = [row for row in outcomes if row["scenario_id"] == case["scenario_id"]]
        if {row["team_id"] for row in rows} != expected_teams:
            raise RuntimeError(f"Missing team result rows for {case['scenario_id']}.")
        success = next((row for row in rows if row["run_status"] == "success"), None)
        if success is None:
            continue
        submission = 1 if case["submission_type"] == "Submission 1" else 2
        output = OUT / "runs" / f"submission_{submission}" / case["scenario_id"] / "results"
        with (output / "leaderboard.csv").open(newline="", encoding="utf-8") as handle:
            leaderboard = list(csv.DictReader(handle))
        if len(leaderboard) != 9:
            raise RuntimeError(f"Evaluator output does not contain nine teams: {case['scenario_id']}")
        for result in rows:
            official = next(row for row in leaderboard if row["team_id"] == result["team_id"])
            for output_field, evaluator_field in (
                ("score", "score"),
                ("score_rank", "rank"),
                ("service_fraction", "service_fraction"),
                ("valid", "valid"),
                ("feasible", "feasible"),
            ):
                if str(result[output_field]) != str(official[evaluator_field]):
                    raise RuntimeError(
                        f"Result mismatch for {case['scenario_id']}/{result['team_id']} "
                        f"field {output_field}."
                    )


def write_plan_for_case(case: dict[str, Any], submission: int, team_id: str, path: Path) -> None:
    rows = plan_for_team(case, team_id, submission)
    write_exact(path, csv_text(rows))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "full", "prepare"))
    args = parser.parse_args()
    source, artifact, rules = source_paths()
    os.environ["PYTHONPATH"] = str(source)
    s1_cases, s2_cases = prepare_cases()
    if args.mode == "prepare":
        print(f"Prepared {len(s1_cases)} Submission 1 and {len(s2_cases)} Submission 2 scenarios.")
        return 0
    if args.mode == "pilot":
        run_pilot(s1_cases, s2_cases, artifact, rules)
        return 0
    run_full(s1_cases, s2_cases, artifact, rules)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
