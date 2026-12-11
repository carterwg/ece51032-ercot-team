"""Extract per-site rival awards from the full course evaluator (Option 1: rivals held at awarded MW).

For each head-to-head field, run the exact W3S1 evaluator (economic generation, 120 h) with our bid
= finalist B (or A where B never resolved), and write:
  fields_awarded/<field>/team-00k.csv  rival CSVs with connection_capacity_mw scaled to awarded MW
  fields_awarded/<field>/awards.json   per-team per-site award fractions + class totals + our bid used
Usage: python extract.py [--workers 8] [--timeout 1800] [fields...]
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

MAIN = Path("/Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team")
H2H = MAIN / "runs/w3s1-headtohead"
OUT = Path(__file__).resolve().parent / "fields_awarded"
B_BID = H2H / "bids/anchor-5358-750__E0/team07_week3_sub1.csv"
A_BID = H2H / "bids/hedge-5358-0__E0/team07_week3_sub1.csv"
USE_A = {"L1-301", "L1-305", "C1-305-nbr-5279"}  # B never resolved these within 3600 s; A did


def evaluate(field, bid):
    sys.path.insert(0, str(MAIN / "analysis/week3"))
    from w3s1_bus_screen import ARTIFACT, RULES
    from ercot_game.batch_evaluation import evaluate_csv_batch, load_scoring_rules
    rules = load_scoring_rules(RULES, artifact_dir=ARTIFACT, horizon=120)
    paths = [Path(bid), *sorted(Path(field).glob("team-*.csv"))]
    batch = evaluate_csv_batch(paths, artifact_dir=ARTIFACT, horizon=120, rules=rules, submission_number=1,
                               energy_cost_enabled=True, storage_solver_backend="gurobi",
                               storage_solver_threads=1, storage_solver="benders")
    if batch.rejected_submissions or batch.dispatch is None:
        raise RuntimeError(f"{batch.failure_reason}; {batch.rejected_submissions}")
    fractions = (batch.projection_diagnostics.site_fraction_by_team if batch.projection_diagnostics else {})
    scores = {s.team_id: dict(rank=s.rank, served_mw=s.served_load_mwh / 8760, energy_cost=s.energy_cost)
              for s in batch.team_scores}
    print(json.dumps(dict(scope=batch.competition_scope,
                          fractions={t: dict(v) for t, v in fractions.items()}, scores=scores)))


def job(field, timeout):
    bid = A_BID if field in USE_A else B_BID
    start = monotonic()
    env = os.environ | {"OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    try:
        proc = subprocess.run([sys.executable, __file__, "--evaluate", str(H2H / "fields" / field), str(bid)],
                              capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return field, "timeout", round(monotonic() - start)
    if proc.returncode:
        return field, "fail: " + (proc.stderr or proc.stdout)[-400:], round(monotonic() - start)
    result = json.loads(proc.stdout.splitlines()[-1])
    target = OUT / field
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted((H2H / "fields" / field).glob("team-*.csv")):
        rows = list(csv.DictReader(path.open()))
        team = rows[0]["team_id"]
        frac = result["fractions"].get(team, {})
        for row in rows:
            f = float(frac.get(row["site_id"], 1.0))
            c = float(row["connection_capacity_mw"])
            row["awarded_fraction"] = f
            row["connection_capacity_mw"] = round(c * f, 6)
            for key in ("generator_capacity_mw", "storage_power_mw"):
                row[key] = min(float(row[key]), row["connection_capacity_mw"])
        with (target / path.name).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    result.update(field=field, our_bid="A" if field in USE_A else "B", runtime_s=round(monotonic() - start))
    (target / "awards.json").write_text(json.dumps(result, indent=1))
    return field, "ok", result["runtime_s"]


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--evaluate":
        evaluate(sys.argv[2], sys.argv[3])
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("fields", nargs="*")
    args = parser.parse_args()
    fields = args.fields or [r["field_id"] for r in csv.DictReader((H2H / "field_manifest.csv").open())]
    fields = [f for f in fields if not (OUT / f / "awards.json").exists()]
    print("extracting", len(fields), "fields", flush=True)
    with ThreadPoolExecutor(args.workers) as pool:
        for fut in as_completed([pool.submit(job, f, args.timeout) for f in fields]):
            print(*fut.result(), flush=True)


if __name__ == "__main__":
    main()
