"""Screen first binding transmission limits and verify grid-only Week 2 bids."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import csv
import json
import sys
from itertools import combinations
from pathlib import Path
import random
from types import SimpleNamespace

import joint_competition as joint
from team_strategy.clustering.groups import ptdf_features
from team_strategy.context import load_context
from team_strategy.contracts import Plan, RoundKey, SiteProposal
from tools.activsg2000 import dcopf

ROOT = joint.ROOT
OUT = ROOT / "runs/week2-line-siting"

# Nine 1,500 MW bids per field. Single sites and two- to four-site splits.
SHAPES = (
    ("8087",), ("6062", "5049"), ("2002",), ("5049", "5204", "6003"),
    ("5204", "3053"), ("6003",), ("6197", "8057"), ("8057", "8112"),
    ("8112", "3053", "2002", "6197"),
)
TOPOLOGIES = {
    "regional_mix": SHAPES,
    "shifted_mix": tuple(
        tuple({"6062": "7209", "5204": "5295", "8057": "8043"}.get(bus, bus) for bus in team)
        for team in SHAPES
    ),
    "hub_mix": tuple(
        tuple({"6062": "5033", "5204": "5179", "8057": "5260", "8112": "8155"}.get(bus, bus)
              for bus in team)
        for team in SHAPES
    ),
}
CANDIDATES = tuple(
    "8087 7209 3048 5179 5262 5263 8155 6003 2011 5360 5033 5394 3046 6292 "
    "8082 5049 5358 6062 6197 6254 8043 8057 8126 6141 1079 3053 2002 5295 "
    "5204 8112 1081 6350".split()
)
CONTROL_FOUR = ("8087", "3048", "7209", "5262")
SCREEN_HOURS = (25, 109)


def rival_plans(field):
    return {
        f"rival-{i:02d}": ("grid-only", Plan(tuple(
            SiteProposal(bus, 1500 / len(buses), 0, 0, 0) for bus in buses
        )))
        for i, buses in enumerate(TOPOLOGIES[field], 1)
    }


def background(field):
    load = Counter()
    for _, plan in rival_plans(field).values():
        for site in plan.sites:
            load[site.bus_id] += site.connection_mw
    return load


class Ramp:
    """Maximize total own load at fixed site shares and full rival service."""

    def __init__(self, inputs, field):
        buses, generators, branches, injections = inputs
        network = dcopf.GurobiReusableDCOPFModel(
            buses=buses, generators=generators, branches=branches, base_mva=100
        )
        rival = background(field)
        demand = {bus.bus_id: bus.demand_mw + rival[bus.bus_id] for bus in buses}
        self.initial = network.solve(None, injections, demand_mw_by_bus=demand)
        self.network = network
        self.model = network._model
        self.model.Params.Method = 1
        self.model.Params.FeasibilityTol = 1e-8
        self.lines = {line.branch_id: line for line in branches}
        self.rows = {
            f"{branch_id}:{direction}": self.model.getConstrByName(f"line-{direction}:{branch_id}")
            for branch_id in self.lines for direction in ("upper", "lower")
        }
        self.total = self.model.addVar(lb=0, ub=20_000, name="our_load")
        self.model.setObjective(self.total, network._gp.GRB.MAXIMIZE)
        self.previous = ()

    def evaluate(self, layout, *, diagnose=False):
        for bus in self.previous:
            self.model.chgCoeff(self.network._balance_rows[bus], self.total, 0)
        for bus in layout:
            self.model.chgCoeff(self.network._balance_rows[bus], self.total, -1 / len(layout))
        self.previous = layout
        self.network._optimize()
        cap = self.total.X
        if not diagnose:
            return cap
        active = sorted(
            ((abs(row.Pi), signature) for signature, row in self.rows.items() if abs(row.Pi) > 1e-6),
            reverse=True,
        )
        evidence = []
        for sensitivity, signature in active:
            row = self.rows[signature]
            line = self.lines[signature.split(":")[0]]
            direction = signature.split(":")[1]
            flow = self.initial.flow_mw_by_branch[line.branch_id] * (1 if direction == "upper" else -1)
            original = row.RHS
            row.RHS = original + (1 if direction == "upper" else -1)
            self.network._optimize()
            evidence.append({
                "branch": line.branch_id, "from_bus": line.from_bus_id, "to_bus": line.to_bus_id,
                "direction": direction, "rating_mw": line.thermal_limit_mw,
                "rival_only_signed_headroom_mw": round(line.thermal_limit_mw - flow, 6),
                "dual_mw_per_mw": round(sensitivity, 6),
                "gain_from_1mw_rating_increase_mw": round(self.total.X - cap, 6),
            })
            row.RHS = original
        return cap, evidence


def setup():
    context = load_context(release_file=joint.RELEASE, round=RoundKey(2, 1), team_id="our-team")
    artifact = dcopf.load_prepared_artifact(context.scenario_dir)
    inputs = [
        dcopf.prepared_period_inputs(context.scenario_dir, artifact, period_index=i)
        for i in range(context.horizon)
    ]
    return context, inputs


def screen(context, inputs):
    ramps = {}
    for field in TOPOLOGIES:
        for hour in SCREEN_HOURS:
            try:
                ramps[field, hour] = Ramp(inputs[hour], field)
            except dcopf.DCOPFInfeasible:
                print("rival-only infeasible", field, hour, flush=True)
    if not ramps:
        raise RuntimeError("Every rival background was infeasible in the screening hours")

    seed = random.Random(1500)
    layouts = [(bus,) for bus in CANDIDATES]
    four = sorted(set((CONTROL_FOUR, *seed.sample(list(combinations(CANDIDATES, 4)), 120))))
    screen_rows = []
    for layout in (*layouts, *four):
        outcomes = [(ramp.evaluate(layout), field, hour) for (field, hour), ramp in ramps.items()]
        for capacity, field, hour in outcomes:
            screen_rows.append({"field": field, "hour": hour, "buses": " ".join(layout),
                                "sites": len(layout), "ramp_capacity_mw": round(capacity, 6)})
    write_csv(OUT / "screen.csv", screen_rows)
    scores = {layout: min(row["ramp_capacity_mw"] for row in screen_rows
                          if row["buses"] == " ".join(layout)) for layout in (*layouts, *four)}
    robust = sorted(four, key=lambda layout: (-scores[layout], layout))[:3]

    # Count line recurrence on the worst screened condition per layout. A
    # second solve confirms whether a 1 MW relaxation raises the optimum.
    line_rows = []
    for layout in (*layouts, *four):
        impacts = [row for row in screen_rows if row["buses"] == " ".join(layout)]
        worst = min(impacts, key=lambda row: row["ramp_capacity_mw"])
        field, hour = worst["field"], worst["hour"]
        capacity, lines = ramps[field, hour].evaluate(layout, diagnose=True)
        for line in lines:
            line_rows.append(dict(worst, **line))
    write_csv(OUT / "limiting_lines.csv", line_rows)

    reference = write_ptdfs(inputs, line_rows)
    bids = {"single_8087": ("8087",), "single_5179": ("5179",), "previous_four": CONTROL_FOUR}
    bids.update({f"screened_four_{i}": layout for i, layout in enumerate(robust, 1)})
    bids["regional_four"] = max(
        four, key=lambda layout: min(row["ramp_capacity_mw"] for row in screen_rows
                                    if row["field"] == "regional_mix" and row["buses"] == " ".join(layout))
    )
    print("screen", len(four), [(label, layout, scores[layout]) for label, layout in bids.items()], flush=True)
    joint.save_json(OUT / "screened_bids.json", {"bids": bids, "rival_full_screen_models": list(ramps),
                    "scenario_sha256": context.scenario_fingerprint, "ptdf_reference_bus": reference})
    return bids


def write_ptdfs(inputs, line_rows):
    signatures = {f"{row['branch']}:{row['direction']}" for row in line_rows}
    period = SimpleNamespace(buses=inputs[109][0], branches=inputs[109][2])
    ptdf = ptdf_features(period, CANDIDATES, signatures)
    branch_by_id = {line.branch_id: line for line in inputs[109][2]}
    ptdf_rows = []
    for i, bus in enumerate(CANDIDATES):
        for j, signature in enumerate(ptdf["signatures"]):
            rating = branch_by_id[signature.split(":")[0]].thermal_limit_mw
            ptdf_rows.append({"bus": bus, "line_direction": signature,
                              "signed_flow_change_mw_per_mw": round(
                                  ptdf["rating_normalized_load_ptdf"][i][j] * rating, 8
                              )})
    write_csv(OUT / "signed_ptdf.csv", ptdf_rows)
    return ptdf["reference_bus"]


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify(bids):
    with ProcessPoolExecutor(max_workers=5) as executor:
        futures = {
            executor.submit(joint.evaluate, (OUT, field, label, 0, 0, False), rival_plans(field), layout):
            (field, label, layout)
            for field in TOPOLOGIES for label, layout in bids.items()
        }
        rows, hashes = [], {}
        for future in as_completed(futures):
            field, label, layout = futures[future]
            result = future.result()
            if result["status"] != "valid":
                raise RuntimeError(f"{field}/{label}: {result['error']}")
            inputs = OUT / f"{field}__{label}__g0_p0/inputs"
            hashes_here = [sha256(path.read_bytes()).hexdigest() for path in sorted(inputs.glob("rival*.csv"))]
            if len(hashes_here) != 9 or hashes_here != hashes.setdefault(field, hashes_here):
                raise RuntimeError(f"Unmatched rivals in {field}")
            rows.append({
                "field": field, "bid": label, "buses": " ".join(layout),
                "awarded_mw": result["allocated_mw"], "class_awarded_mw": result["class_allocated_mw"],
                "scenario_sha256": result["scenario_sha256"], "rules_sha256": result["rules_sha256"],
            })
            print(*rows[-1].values(), flush=True)
    write_csv(OUT / "verified_bids.csv", sorted(rows, key=lambda row: (row["field"], row["bid"])))
    joint.save_json(OUT / "matched_rivals.json", hashes)


def verify_ramp_horizon(bids, inputs):
    """Verify how far each finalist can ramp with every rival fully served."""
    rows = []
    for field in TOPOLOGIES:
        ramp = Ramp(inputs[0], field)
        rival = background(field)
        unavailable_hours = []
        for hour, (buses, generators, branches, injections) in enumerate(inputs):
            if (generators, branches) != (inputs[0][1], inputs[0][2]):
                raise ValueError("The ramp requires fixed generator limits and branch topology")
            demand = {bus.bus_id: bus.demand_mw + rival[bus.bus_id] for bus in buses}
            ramp.network._set_rhs(None, injections, demand)
            ramp.total.UB = 0
            try:
                ramp.network._optimize()
            except dcopf.DCOPFInfeasible:
                unavailable_hours.append(hour)
                continue
            finally:
                ramp.total.UB = 20_000
            for label, layout in bids.items():
                rows.append({"field": field, "hour": hour, "bid": label, "buses": " ".join(layout),
                             "ramp_capacity_mw": round(ramp.evaluate(layout), 6)})
        ramp.model.dispose()
        print("ramp", field, "rival-only infeasible hours", unavailable_hours, flush=True)
    write_csv(OUT / "finalist_hourly_ramp.csv", rows)



def diagnose_fields(inputs):
    """Capture which lines limit each layout in each field's tighter screen hour."""
    with (OUT / "screen.csv").open() as stream:
        data = list(csv.DictReader(stream))
    worst = {}
    for row in data:
        key = (row["field"], row["buses"])
        if key not in worst or float(row["ramp_capacity_mw"]) < float(worst[key]["ramp_capacity_mw"]):
            worst[key] = row
    ramps = {
        (field, hour): Ramp(inputs[hour], field)
        for field, hour in sorted({(row["field"], int(row["hour"])) for row in worst.values()})
    }
    lines = []
    for (field, buses), row in worst.items():
        _, findings = ramps[field, int(row["hour"])].evaluate(buses.split(), diagnose=True)
        for order, finding in enumerate(
            sorted(findings, key=lambda line: -line["gain_from_1mw_rating_increase_mw"]), 1
        ):
            lines.append(dict(row, relaxation_rank=order, **finding))
    write_csv(OUT / "lines_by_field.csv", lines)
    write_ptdfs(inputs, lines)
    primary = [row for row in lines if row["relaxation_rank"] == 1]
    counts = Counter((row["field"], row["sites"], row["branch"], row["direction"])
                     for row in primary if row["gain_from_1mw_rating_increase_mw"] > 1e-4)
    write_csv(OUT / "primary_line_counts.csv", [
        {"field": field, "sites": sites, "branch": branch, "direction": direction, "layouts": count}
        for (field, sites, branch, direction), count in sorted(counts.items())
    ])



if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    context, inputs = setup()
    if "--ramp-only" in sys.argv or "--verify-only" in sys.argv:
        bids = json.loads((OUT / "screened_bids.json").read_text())["bids"]
        if "--ramp-only" in sys.argv:
            verify_ramp_horizon(bids, inputs)
        else:
            verify(bids)
    elif "--lines-only" in sys.argv:
        diagnose_fields(inputs)
    else:
        verify(screen(context, inputs))
