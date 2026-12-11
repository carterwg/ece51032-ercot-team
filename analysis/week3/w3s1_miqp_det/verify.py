"""Reconcile study CSVs, exact dispatch records, and gate-target validation."""
import csv
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from ercot_game.csv_validator import validate_csv_submission

from ..w3s1_miqp.inputs import ARTIFACT, HOURS, RELEASE, TEAM_RELEASE, TEAM_RULES, TOTAL, layout_key, read_csv
from ..w3s1_miqp.jobs import key, save_json
from .report import full, labels, publish
from .workers import DET, OUT


def check_bid(instance, layout):
    bid = DET / "bids" / instance / "team07_week3_sub1.csv"
    rows = read_csv(bid)
    assert all(r["team_id"] == "team07" and all(float(r[col]) == 0 for col in
               ("generator_capacity_mw", "storage_power_mw", "storage_energy_mwh")) for r in rows)
    assert layout_key((r["bus_id"], int(r["connection_capacity_mw"])) for r in rows) == layout_key(layout)
    assert len({r["site_id"] for r in rows}) == len(rows)
    assert key(layout) == instance
    proc = subprocess.run([str(Path(sys.executable).with_name("ercot-game-check-csv")),
                           "--file", str(bid), "--artifact-dir", str(ARTIFACT), "--horizon", str(HOURS), "--json"],
                          text=True, capture_output=True, timeout=30, check=False)
    instructor = json.loads(proc.stdout)
    assert proc.returncode == 0 and instructor["valid"], (proc.stderr, instructor)
    cap = json.loads(TEAM_RELEASE.read_text())["max_team_connection_capacity_mw"]
    assert cap == json.loads(TEAM_RULES.read_text())["max_team_connection_capacity_mw"]
    assert TOTAL == json.loads(RELEASE.read_text())["max_team_connection_capacity_mw"]
    historical = validate_csv_submission(bid, artifact_dir=ARTIFACT, horizon=HOURS,
                                         max_team_connection_capacity_mw=cap).as_json()
    assert not historical["valid"]
    return dict(course_1500mw=instructor, finalized_500mw=historical,
                sha256=hashlib.sha256(bid.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--standby",action="store_true")
    args = parser.parse_args()
    progress = DET/"standby" if args.standby else DET
    location = progress / "campaign.json"
    state = json.loads(location.read_text())
    assert state["phase"] == "finished" or state["stopped"], "campaign is still active"
    cases = state["exact"]
    sources = labels(state)
    with (progress / "matrix.csv").open(newline="") as fp:
        matrix = {r["layout_id"]: r for r in csv.DictReader(fp)}
    assert set(matrix) == (set(cases) & set(sources))
    scenario_status = {}
    for scenario in state["weights"]:
        best = min((row["bill_usd"] for k,x in cases.items() if full(row := x["cases"].get(scenario))
                    and (len(x["layout"]) <= 6 or k in sources)), default=None)
        counts = dict(full=0, a1_infeasible=0, unresolved=0)
        for instance, r in matrix.items():
            exact = cases[instance]["cases"].get(scenario)
            if full(exact):
                assert r[f"{scenario}_status"] == "full"
                assert math.isclose(float(r[f"{scenario}_bill_usd"]), exact["bill_usd"], abs_tol=.01)
                assert int(r[f"{scenario}_rank"]) == exact["rank"]
                assert math.isclose(float(r[f"{scenario}_regret_usd"]), exact["bill_usd"]-best, abs_tol=.01)
                counts["full"] += 1
            else:
                assert all(not r[f"{scenario}_{k}"] for k in ("bill_usd","rank","regret_usd"))
                counts["a1_infeasible" if r[f"{scenario}_status"] == "a1_infeasible" else "unresolved"] += 1
        scenario_status[scenario] = counts
    checkers = {}
    for instance in dict.fromkeys(state["robust_gate_targets"].values()):
        checks = state["gates"].get(instance,{})
        for rec in checks.values():
            if rec["status"] in ("pass","cut"):
                evidence = json.loads((OUT / rec["audit"]).read_text())
                assert (evidence["award_mw"] == rec["award_mw"] and evidence["alpha"] == rec["alpha"]
                        and (rec["status"] == "pass") == (evidence["award_mw"] >= TOTAL-.01
                                                          and evidence["alpha"] >= 1-1e-6))
        checkers[instance] = check_bid(instance, cases[instance]["layout"])
    used = {DET/"coefficients"/instance/f"{s}.json"
            for r in state["trajectory"]
            for s,instance in (r.get("field_reference_keys") or
                               {s:r["reference_key"] for s in r["scenarios"]}).items()}
    coefficient_audits = []
    for p in sorted(used):
        if not p.is_file():
            continue
        coef = json.loads(p.read_text())
        coefficient_audits.append((p.relative_to(DET).as_posix(), coef))
    audit = dict(matrix_rows=len(matrix), matrix_scenarios=scenario_status, layout_checkers=checkers,
                 coefficient_sets=len(coefficient_audits),
                 sets_with_negative_eigenvalues=sum(r["negative_eigenvalues"] > 0 for _,r in coefficient_audits),
                 most_negative_eigenvalue=min((r["min_eigenvalue"] for _,r in coefficient_audits), default=None))
    save_json(progress / "verification.json", audit)
    state["verification"] = audit
    save_json(location, state)
    publish(state,progress)
    print(json.dumps({k:v for k,v in audit.items() if k != "layout_checkers"}, indent=2))


if __name__ == "__main__":
    main()
