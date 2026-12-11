"""Run a bounded, resumable subset of the nine-team Week 2 experiment."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
from time import perf_counter
from typing import Any

import run_strategy_experiments as core


OUT = Path(__file__).resolve().parent
REDUCED = OUT / "reduced"
SUBMISSION_1_IDS = (
    core.scenario_id(1, "single_grid_b3048", "clustered"),
    core.scenario_id(1, "single_grid_b3048", "mixed_assets"),
    core.scenario_id(1, "single_grid_b3048", "dispersed"),
    core.scenario_id(1, "single_grid_b5179", "clustered"),
    core.scenario_id(1, "split_ptdf_n3", "clustered"),
    core.scenario_id(1, "single_hybrid_g100_p50", "mixed_assets"),
)
SUBMISSION_2_IDS = (
    core.scenario_id(2, "single_grid_b3048", "clustered"),
    core.scenario_id(2, "single_grid_b5179", "clustered"),
    core.scenario_id(2, "split_ptdf_n3", "clustered"),
    core.scenario_id(2, "single_gen_g200", "clustered"),
    core.scenario_id(2, "single_battery_p50", "clustered"),
    core.scenario_id(2, "single_grid_b3048", "dispersed"),
)


def write_csv(path: Path, fields: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_s1(
    case: dict[str, Any],
    artifact: Path,
    rules: Path,
    *,
    existing: Path | None = None,
) -> tuple[Path, str, float, str]:
    if existing is not None:
        if not (existing / "leaderboard.csv").is_file():
            return existing, "interrupted", 0.0, "Prior pilot was stopped before evaluator output."
        command_path = existing / "command.json"
        wall = (
            json.loads(command_path.read_text(encoding="utf-8")).get("wall_time_s", 0.0)
            if command_path.is_file()
            else (
                139.036216
                if case["scenario_id"] == SUBMISSION_1_IDS[0]
                else 0.0
            )
        )
        return existing, "success", float(wall), ""
    output = REDUCED / "submission_1" / case["scenario_id"] / "results"
    if output.exists():
        if (output / "leaderboard.csv").is_file():
            command_path = output / "command.json"
            elapsed = (
                json.loads(command_path.read_text(encoding="utf-8")).get(
                    "wall_time_s", 0.0
                )
                if command_path.is_file()
                else 0.0
            )
            return output, "success", float(elapsed), ""
        return output, "interrupted", 0.0, "Existing output directory has no leaderboard."
    started = perf_counter()
    try:
        code, wall = core.run_batch(case, 1, artifact, rules, output)
    except Exception as exc:
        wall = perf_counter() - started
        output.mkdir(parents=True, exist_ok=True)
        (output / "runner_error.txt").write_text(str(exc) + "\n", encoding="utf-8")
        return output, "failed", wall, str(exc)
    return output, "success" if code == 0 else "failed", wall, "" if code == 0 else f"CLI exit code {code}"


def main() -> int:
    source, artifact, rules = core.source_paths()
    cases = core.build_cases(1) + core.build_cases(2)
    by_id = {case["scenario_id"]: case for case in cases}
    chosen_s1 = [by_id[identifier] for identifier in SUBMISSION_1_IDS]
    chosen_s2 = [by_id[identifier] for identifier in SUBMISSION_2_IDS]
    validations: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []
    run_records: list[dict[str, Any]] = []
    successful_s1: dict[str, Path] = {}

    for case in chosen_s1:
        validations.extend(core.validate_case(case, 1, artifact))
        existing = None
        if case["scenario_id"] == SUBMISSION_1_IDS[0]:
            existing = OUT / "pilot" / "submission_1" / "baseline_cluster" / "results"
        elif case["scenario_id"] == SUBMISSION_1_IDS[1]:
            existing = OUT / "pilot" / "submission_1" / case["scenario_id"] / "results"
        elif case["scenario_id"] == SUBMISSION_1_IDS[-1]:
            existing = OUT / "pilot" / "submission_1" / case["scenario_id"] / "results"
        if existing is None:
            output, status, wall, error = run_s1(case, artifact, rules)
        else:
            output, status, wall, error = run_s1(
                case, artifact, rules, existing=existing
            )
        if status == "success":
            successful_s1[case["scenario_id"]] = output
        rows = core.result_rows(case, 1, output, status, wall, error)
        if status == "interrupted":
            for row in rows:
                row["wall_time_s"] = ""
                row["error"] = error
        results.extend(rows)
        run_records.append(
            {
                "scenario_id": case["scenario_id"],
                "submission_type": case["submission_type"],
                "run_status": status,
                "wall_time_s": wall if status != "interrupted" else "",
                "output_directory": str(output),
                "error": error,
                "attempt": 2,
            }
        )
        print(f"S1 {case['scenario_id']} {status} {wall:.1f}s", flush=True)

    base_specs = {
        "clustered": core.s1_base_id("clustered"),
        "dispersed": core.s1_base_id("dispersed"),
        "clustered_5179": core.scenario_id(
            1, "single_grid_b5179", "clustered"
        ),
    }
    base_outputs: dict[str, Path] = {}
    base_s1_outputs: dict[str, Path] = {}
    for profile, identifier in base_specs.items():
        source_output = successful_s1.get(identifier)
        if source_output is None:
            run_records.append(
                {
                    "scenario_id": f"s2_base__{profile}",
                    "submission_type": "S2 base-load",
                    "run_status": "blocked",
                    "wall_time_s": 0.0,
                    "output_directory": "",
                    "error": f"Successful S1 base case unavailable: {identifier}",
                }
            )
            continue
        base_output = REDUCED / "submission_2_retry" / "base_load" / profile
        started = perf_counter()
        manifest_path = base_output / "manifest.json"
        if manifest_path.is_file():
            status, error = "success", ""
            command_path = base_output / "command.json"
            wall = (
                float(
                    json.loads(command_path.read_text(encoding="utf-8")).get(
                        "wall_time_s", 0.0
                    )
                )
                if command_path.is_file()
                else 0.0
            )
        else:
            try:
                code, wall = core.build_s2_base(source_output, artifact, base_output)
                status = "success" if code == 0 else "failed"
                error = "" if code == 0 else f"base-load CLI exit code {code}"
            except Exception as exc:
                wall = perf_counter() - started
                status, error = "failed", str(exc)
                base_output.mkdir(parents=True, exist_ok=True)
                (base_output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        if status == "success":
            base_outputs[profile] = base_output
            base_s1_outputs[profile] = source_output
        run_records.append(
            {
                "scenario_id": f"s2_base__{profile}",
                "submission_type": "S2 base-load",
                "run_status": status,
                "wall_time_s": wall,
                "output_directory": str(base_output),
                "error": error,
                "attempt": 2,
            }
        )
        print(f"S2 base {profile} {status} {wall:.1f}s", flush=True)

    for case in chosen_s2:
        base_profile = (
            "clustered_5179"
            if case["candidate_key"] == "single_grid_b5179"
            else case["rival_profile"]
        )
        case["base_s1_scenario_id"] = base_specs[base_profile]
        validations.extend(core.validate_case(case, 2, artifact))
        base_s1_output = base_s1_outputs.get(base_profile)
        output = REDUCED / "submission_2_retry" / case["scenario_id"] / "results"
        started = perf_counter()
        if base_s1_output is None:
            status, wall = "blocked", 0.0
            error = f"Validated S1 base-load output unavailable for profile {base_profile}."
            output.mkdir(parents=True, exist_ok=True)
            (output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        else:
            leaderboard_path = output / "leaderboard.csv"
            if leaderboard_path.is_file():
                command_path = output / "command.json"
                wall = (
                    float(
                        json.loads(command_path.read_text(encoding="utf-8")).get(
                            "wall_time_s", 0.0
                        )
                    )
                    if command_path.is_file()
                    else 0.0
                )
                status, error = "success", ""
            elif output.exists():
                status, wall = "interrupted", 0.0
                error = "Existing output directory has no leaderboard."
            else:
                try:
                    code, wall = core.run_batch(
                        case, 2, artifact, rules, output, base_load_from=base_s1_output
                    )
                    status = "success" if code == 0 else "failed"
                    error = "" if code == 0 else f"batch CLI exit code {code}"
                except Exception as exc:
                    wall = perf_counter() - started
                    status, error = "failed", str(exc)
                    output.mkdir(parents=True, exist_ok=True)
                    (output / "runner_error.txt").write_text(error + "\n", encoding="utf-8")
        results.extend(core.result_rows(case, 2, output, status, wall, error))
        run_records.append(
            {
                "scenario_id": case["scenario_id"],
                "submission_type": case["submission_type"],
                "run_status": status,
                "wall_time_s": wall,
                "output_directory": str(output),
                "error": error,
                "attempt": 2,
            }
        )
        print(f"S2 {case['scenario_id']} {status} {wall:.1f}s", flush=True)

    write_csv(REDUCED / "scenario_design.csv", core.SCENARIO_FIELDS, [
        {field: case[field] for field in core.SCENARIO_FIELDS}
        for case in chosen_s1 + chosen_s2
    ])
    validation_fields = tuple(validations[0]) if validations else ()
    write_csv(REDUCED / "validation.csv", validation_fields, validations)
    write_csv(REDUCED / "results_all_teams.csv", core.RESULT_FIELDS, results)
    write_csv(
        REDUCED / "team7_comparison.csv",
        core.RESULT_FIELDS,
        [row for row in results if row["team_id"] == core.TEAM7],
    )
    run_fields = (
        "scenario_id",
        "submission_type",
        "run_status",
        "wall_time_s",
        "output_directory",
        "error",
        "attempt",
    )
    attempt_1 = REDUCED / "attempt_1_run_status.csv"
    if attempt_1.is_file():
        with attempt_1.open(newline="", encoding="utf-8") as handle:
            run_records.extend(
                {
                    **row,
                    "attempt": 1,
                }
                for row in csv.DictReader(handle)
                if row.get("submission_type") in {"Submission 2", "S2 base-load"}
            )
    write_csv(REDUCED / "run_status.csv", run_fields, run_records)
    if len(results) != (len(chosen_s1) + len(chosen_s2)) * len(core.TEAMS):
        raise RuntimeError(f"Unexpected result row count: {len(results)}")
    keys = {(row["scenario_id"], row["team_id"]) for row in results}
    if len(keys) != len(results):
        raise RuntimeError("Duplicate scenario/team keys in reduced results.")
    if len(validations) != (len(chosen_s1) + len(chosen_s2)) * len(core.TEAMS):
        raise RuntimeError(f"Unexpected validation row count: {len(validations)}")
    if any(not row["valid"] or row["total_connection_capacity_mw"] != core.REQUEST_MW
           for row in validations):
        raise RuntimeError("A scenario plan failed validation or the 1,500 MW cap check.")
    for record in run_records:
        if record["run_status"] != "success" or record["submission_type"] == "S2 base-load":
            continue
        official_path = Path(record["output_directory"]) / "leaderboard.csv"
        with official_path.open(newline="", encoding="utf-8") as handle:
            official = list(csv.DictReader(handle))
        if len(official) != len(core.TEAMS):
            raise RuntimeError(f"Evaluator output missing teams: {official_path}")
        official_by_team = {row["team_id"]: row for row in official}
        result_by_team = {
            row["team_id"]: row
            for row in results
            if row["scenario_id"] == record["scenario_id"]
        }
        for team_id, row in result_by_team.items():
            for result_key, official_key in (
                ("score", "score"),
                ("score_rank", "rank"),
                ("service_fraction", "service_fraction"),
                ("valid", "valid"),
                ("feasible", "feasible"),
            ):
                if str(row[result_key]) != str(official_by_team[team_id][official_key]):
                    raise RuntimeError(
                        f"Result mismatch for {record['scenario_id']}/{team_id}/{result_key}"
                    )
    summary = {
        "source_revision": core.SOURCE_REVISION,
        "source_repository": str(source),
        "python": sys.executable,
        "team_count": 9,
        "s1_scenarios_selected": len(chosen_s1),
        "s2_scenarios_selected": len(chosen_s2),
        "validation_rows": len(validations),
        "result_rows": len(results),
        "successful_scenarios": sum(
            row["run_status"] == "success"
            for row in run_records
            if row.get("attempt") == 2
            and row["submission_type"] != "S2 base-load"
        ),
        "interrupted_or_failed_scenarios": sum(
            row["run_status"] != "success"
            for row in run_records
            if row.get("attempt") == 2
            and row["submission_type"] != "S2 base-load"
        ),
        "s1_base_load_profiles": sorted(base_outputs),
        "scope": "bounded subset; not the full 129 scenarios per submission",
    }
    timed_scenarios = [
        row
        for row in run_records
        if row.get("attempt") == 2
        and row["run_status"] == "success"
        and row["submission_type"] in {"Submission 1", "Submission 2"}
        and float(row["wall_time_s"] or 0) > 0
    ]
    s1_times = [
        float(row["wall_time_s"])
        for row in timed_scenarios
        if row["submission_type"] == "Submission 1"
    ]
    s2_times = [
        float(row["wall_time_s"])
        for row in timed_scenarios
        if row["submission_type"] == "Submission 2"
    ]
    if s1_times and s2_times:
        summary["mean_s1_evaluation_seconds"] = sum(s1_times) / len(s1_times)
        summary["mean_s2_evaluation_seconds"] = sum(s2_times) / len(s2_times)
        summary["rough_full_129_per_type_hours"] = (
            129
            * (
                summary["mean_s1_evaluation_seconds"]
                + summary["mean_s2_evaluation_seconds"]
            )
            / 3600
        )
    REDUCED.mkdir(parents=True, exist_ok=True)
    (REDUCED / "run_manifest.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
