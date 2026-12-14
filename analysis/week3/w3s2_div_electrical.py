"""Electrical screen for W3S2. Run from the team root with the course package on PYTHONPATH.

Each of nine DCOPFs serves our entire flat 1,500 MW first and maximizes extra
load following a fixed spatial pattern. Demand from W3S1 is fixed and batteries
stay idle. These screens measure grid flexibility, never a team award or a bill.
"""

import json
import sys
from collections import Counter
from pathlib import Path

import gurobipy as gp
import numpy as np
from w3s1_bus_screen import PeriodScreen
from w3s2_layouts import OUT as SITING
from w3s2_layouts import ROOT, loads, read, rivals, write

OUT = ROOT / "runs/w3s2/diversity/electrical"
SIZE = 150
DIST = 3.0  # Require a 2% difference in the flow response to a 150 MW block.
TOL = 0.001
# Freeze the first greedy selection across numerical ties. Recheck every step below.
INITIAL = [
    "7077",
    "6076",
    "7079",
    "7150",
    "1047",
    "1041",
    "7190",
    "7429",
    "6293",
    "7261",
]
# Keep a runner-up for each of ten positions plus five other good substitutions.
ALTERNATES = [
    "7076",
    "7080",
    "1048",
    "7186",
    "1042",
    "6277",
    "6229",
    "1065",
    "6230",
    "7312",
    "6296",
    "1056",
    "7390",
    "6102",
    "6188",
]
HEAD = {r["bus"]: float(r["headroom_mw"]) for r in read(SITING / "peak.csv")}
IDS = [b for b in HEAD if HEAD[b] >= SIZE]
FLOWS = read(SITING / "signed.csv")
LINES = [k for k in FLOWS[0] if k != "bus"]
IMPACT = {r["bus"]: SIZE / 100 * np.array([float(r[k]) for k in LINES]) for r in FLOWS}
SIGS = np.stack([IMPACT[b] for b in IDS])
MIXES = {
    "w2": rivals(1),
    "w3": loads(),
    "high": Counter({b: 1 for b, c in HEAD.items() if c > 1350}),
}


class Probe:
    """Maximize the absolute amount of background load for a spatial distribution."""

    def __init__(self, t, label, mix):
        sc = PeriodScreen(t, loads())
        self.sc = sc
        m = self.m = sc.model
        m.Params.Threads = 1
        den = sum(mix.values())
        col = gp.Column([-v / den for v in mix.values()], [sc.rows[k] for k in mix])
        self.x = m.addVar(lb=0, ub=20000, column=col)
        m.setObjective(self.x, gp.GRB.MAXIMIZE)
        self.used = set()
        self.rows = [sc.rows[b] for b in IDS]
        self.label = f"{label}_{t}"

    def run(self, layout):
        for b in layout ^ self.used:
            self.sc.rows[b].RHS = self.sc.rhs[b] + SIZE * (b in layout)
        self.used = layout
        self.m.optimize()
        if self.m.Status == gp.GRB.INFEASIBLE:
            return -np.inf
        assert self.m.Status == gp.GRB.OPTIMAL
        return self.x.X

    def bound(self, layout):
        # Concavity in demand makes the current LP dual an upper bound at each candidate.
        v = self.run(layout)
        assert np.isfinite(v)
        return v + SIZE * np.array(self.m.getAttr("Pi", self.rows))


def score(probes, layout):
    return float(np.mean([p.run(layout) for p in probes]))


def minimum_gap(layout):
    if len(layout) < 2:
        return np.inf
    return min(
        float(np.max(abs(IMPACT[b] - IMPACT[k])))
        for b in layout
        for k in layout
        if b < k
    )


def best_addition(probes, chosen, omit=None):
    upper = np.mean([p.bound(chosen) for p in probes], axis=0)
    for b in chosen:
        upper[np.max(abs(SIGS - IMPACT[b]), axis=1) < DIST] = -np.inf
    best = -np.inf
    pick = None
    for i in sorted(range(len(IDS)), key=lambda i: (-upper[i], -HEAD[IDS[i]], IDS[i])):
        if not np.isfinite(upper[i]) or upper[i] < best - TOL:
            break
        b = IDS[i]
        if b == omit:
            continue
        avg = score(probes, chosen | {b})
        assert avg < upper[i] + TOL
        if avg > best:
            best, pick = avg, b
    assert pick
    return best, pick


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    probes = [Probe(t, label, m) for t in (109, 105, 101) for label, m in MIXES.items()]
    chosen = set()
    steps = []
    for b in INITIAL:
        best, pick = best_addition(probes, chosen)
        chosen.add(b)
        avg = score(probes, chosen)
        assert b in IDS and minimum_gap(chosen) >= DIST and avg >= best - TOL, (
            b,
            avg,
            best,
            pick,
        )
        steps.append(
            {
                "bus": b,
                "step": len(chosen),
                "mean_background_mw": avg,
                "best_possible_step_mw": best,
            }
        )
        print(steps[-1], flush=True)
    assert len(chosen) == 10
    write(OUT / "steps.csv", steps)
    full = score(probes, chosen)
    records = []
    tests = []
    for b in INITIAL:
        reduced = chosen - {b}
        best, pick = best_addition(probes, reduced, omit=b)
        assert best <= full + TOL, (b, best, full)
        # How much grid flexibility would disappear if this bus could not be used?
        records.append(
            {
                "bus": b,
                "role": "pick",
                "compared_with": pick,
                "loss_if_swapped_mw": max(0.0, round(full - best, 3)),
            }
        )
    for b in ALTERNATES:
        scores = []
        for removed in INITIAL:
            layout = (chosen - {removed}) | {b}
            if minimum_gap(layout) < DIST:
                continue
            avg = score(probes, layout)
            tests.append(
                {
                    "new_bus": b,
                    "removed": removed,
                    "feasible": int(np.isfinite(avg)),
                    "mean_background_mw": avg if np.isfinite(avg) else "",
                }
            )
            scores.append((avg, removed))
        best, removed = max(scores)
        assert np.isfinite(best) and best <= full + TOL
        records.append(
            {
                "bus": b,
                "role": "alternate",
                "compared_with": removed,
                "loss_if_swapped_mw": max(0.0, round(full - best, 3)),
            }
        )
    for rec in records:
        b = rec["bus"]
        rec.update(
            peak_mw=HEAD[b],
            b02355_lower_mw=round(float(IMPACT[b][LINES.index("b02355:lower")]), 4),
        )
    write(OUT / "shortlist.csv", records)
    write(OUT / "swaps.csv", tests)
    write(
        OUT / "background.csv",
        [
            {
                "test": p.label,
                "original_background_mw": p.run(set()),
                "remaining_background_mw": p.run(chosen),
            }
            for p in probes
        ],
    )
    signed = np.stack([IMPACT[b] for b in INITIAL])
    write(
        OUT / "flows.csv",
        [
            {
                "line": k,
                "pressure_mw": max(0.0, signed[:, i].clip(min=0).sum()),
                "relief_mw": -signed[:, i].clip(max=0).sum(),
                "net_mw": signed[:, i].sum(),
            }
            for i, k in enumerate(LINES)
        ],
    )
    print(
        len(IDS),
        "eligible buses, minimum gap",
        minimum_gap(chosen),
        "mean background",
        full,
    )
    for p in probes:
        p.m.dispose()


def compare(specs):
    """Score additional JSON portfolios for the same flat no-storage network check."""
    plans = {}
    for path in specs:
        plans.update(json.loads(Path(path).read_text()))
    output = {}
    for name, rows in plans.items():
        assert all(gen == 0 for _, _, gen, _ in rows)
        buses = [b for b, *_ in rows]
        assert abs(sum(c for _, c, *_ in rows) - 1500) < 0.001
        response = sum(IMPACT[b] * c / SIZE for b, c, *_ in rows)
        output[name] = {
            "layout": name,
            "min_150mw_pair_gap": round(minimum_gap(buses), 4),
            "b02355_lower_mw": round(response[LINES.index("b02355:lower")], 4),
        }
    for t in (109, 105, 101):
        for label, mix in MIXES.items():
            p = Probe(t, label, mix)
            for name, rows in plans.items():
                for b, c, *_ in rows:
                    p.sc.rows[b].RHS = p.sc.rhs[b] + c
                p.m.optimize()
                assert p.m.Status in {gp.GRB.OPTIMAL, gp.GRB.INFEASIBLE}
                output[name][p.label] = (
                    round(p.x.X, 3) if p.m.Status == gp.GRB.OPTIMAL else ""
                )
                for b, *_ in rows:
                    p.sc.rows[b].RHS = p.sc.rhs[b]
            p.m.dispose()
    for entry in output.values():
        vals = [entry[f"{label}_{t}"] for t in (109, 105, 101) for label in MIXES]
        entry["feasible_cases"] = sum(v != "" for v in vals)
        entry["mean_background_mw"] = round(np.mean(vals), 3) if "" not in vals else ""
    write(OUT / "comparison.csv", list(output.values()))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        compare(sys.argv[1:])
    else:
        main()
