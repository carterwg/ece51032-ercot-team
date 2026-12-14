"""Cross-check a saved simulation with the updated instructor allocation solver.

Use --course to point to a checkout of MhaoMou/ercot-connection-game at dcc595d.
Launch from the team repository with .venv/bin/python. The course allocator
is used as released, including the 120-hour feasibility check after screening.
For example, pass runs/w3s2/r1/cross_1655__dev_000.json as the positional case.
Only the reduced search's nominal pooled-battery cases are comparable here.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

for var in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"


def check(case_path, course, screened_hours):
    # Imports must resolve to the new release, not the older editable package.
    checkout = course.resolve()
    sys.path[:0] = [str(checkout), str(checkout / "src")]
    from ercot_game.base_load import materialize_base_load_artifact
    from ercot_game.batch_evaluation import _ALLOCATION_MARGIN
    from tools.activsg2000 import allocation

    if __package__:
        from .w3s2_validate import _carryover
    else:
        from w3s2_validate import _carryover
    if not Path(allocation.__file__).is_relative_to(checkout):
        raise RuntimeError("Unexpected allocation module")
    course_sha = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True).strip()
    case = json.loads(case_path.read_text())
    if case["options"]["strict"] or case["hours"] != 120:
        raise ValueError("Choose a full-horizon case with the dcc595d pooled battery rules")
    fields = json.loads((case_path.parent / "fields.json").read_text())
    field = next(f for f in fields if f["id"] == case["field"])
    if hashlib.sha256(json.dumps(field, sort_keys=True).encode()).hexdigest() != case["field_sha"]:
        raise ValueError("The saved field does not match the case")
    teams = [case["team"], *field["teams"]]
    team_ids = [f"team{i:02d}" for i in range(10)]
    sites = []
    for team_id, rows in zip(team_ids, teams, strict=True):
        for j, (bus, c, g, p) in enumerate(rows):
            sites.append(
                allocation.AllocationSite(
                    team_id,
                    f"s{j:04d}",
                    str(bus),
                    c,
                    (c,) * 120,
                    generator_mw=g,
                    storage_power_mw=p,
                    storage_energy_mwh=4 * p,
                )
            )
    prior, _ = _carryover()
    storage = []
    owner = defaultdict(float)
    base = defaultdict(float)
    for name, rows in zip(team_ids, prior, strict=True):
        for j, (bus, c, g, p) in enumerate(rows):
            base[bus] += c - g
            owner[name, bus] += c - g
            if p:
                storage.append((f"s1:{name}:{j:04d}", name, bus, p, 4 * p))
    start = monotonic()
    with TemporaryDirectory(prefix="w3s2-check-") as tmp:
        materialize_base_load_artifact(
            checkout / "data/processed/activsg2000_representative_v1",
            {bus: [mw] * 120 for bus, mw in base.items()},
            tmp,
            validate=False,
            carried_storages=storage,
            carried_owner_loads=[(t, name, bus, mw) for (name, bus), mw in owner.items() for t in range(120)],
        )
        print("Starting course allocation for", case_path.name, len(sites), "sites", flush=True)
        result = allocation.allocate_sites(
            tmp,
            sites,
            period_indices=range(120),
            workers=1,
            solver_backend="gurobi",
            solver_threads=1,
            screened_hours=screened_hours,
        )
    if result is None:
        raise RuntimeError("No valid allocation returned")
    raw = [
        [result.alpha_by_site[name, f"s{j:04d}"] for j in range(len(rows))]
        for name, rows in zip(team_ids, teams)
    ]
    # First fixed margin from the instructor's _utilitarian_allocation.
    # The subsequent dispatch check must establish whether backoff is needed.
    corrected = [[1.0 if x >= 1.0 - 1e-5 else x * _ALLOCATION_MARGIN for x in a] for a in raw]
    awards = [sum(s[1] * a for s, a in zip(team, row)) for team, row in zip(teams, corrected)]
    return dict(
        case=case_path.name,
        field_sha=case["field_sha"],
        course_sha=course_sha,
        seconds=monotonic() - start,
        iterations=result.iterations,
        cuts=result.cuts,
        screened_hours=screened_hours,
        sites=len(sites),
        workers=1,
        solver_threads=1,
        max_shed_mwh=result.max_shed_mwh,
        full_checks=result.full_checks,
        active_hours=result.active_hours,
        course_grid=result.max_grid_capacity_mw,
        comparison_grid=case["class_grid"],
        course_awards=awards,
        comparison_awards=case["awards"],
        course_alpha=corrected,
        delta_awards=[a - b for a, b in zip(awards, case["awards"])],
        max_delta_site_mw=max(
            abs(a - b) * s[1]
            for team, left, right in zip(teams, corrected, case["alphas"])
            for s, a, b in zip(team, left, right)
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--course", type=Path, required=True)
    parser.add_argument("--screened-hours", type=int, default=6)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = check(args.case, args.course, args.screened_hours)
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "course_alpha"}, indent=2))
