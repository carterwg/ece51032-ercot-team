"""W3S2 screening for candidate locations. No joint allocation in these probes.

Run this script from the team repo to regenerate runs/w3s2-siting. The importable
layouts() function returns MW of load with zero equipment; size batteries later.
"""

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/w3s2-siting"
ART = ROOT / "ercot-connection-game/data/processed/activsg2000_representative_v1"
W3 = ROOT / "analysis/week3/w3s2_carryover/official_bus_totals.csv"
W2 = ROOT / "submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv"


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def write(p, rows):
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def loads():
    return Counter({r["bus_id"]: float(r["grid_load_mw"]) for r in read(W3)})


def rivals(mw):
    x = {r["bus_id"]: float(r["grid_load_mw"]) for r in read(W2) if r["bus_id"] != "6161"}
    den = sum(x.values())
    return Counter({k: v * mw / den for k, v in x.items()})


def peak():
    import gurobipy as gp
    from tools.activsg2000 import dcopf

    buses, gens, branches, fixed = dcopf.prepared_period_inputs(
        ART, dcopf.load_prepared_artifact(ART), period_index=109
    )
    data = loads()
    net = dcopf.GurobiReusableDCOPFModel(
        buses=buses, generators=gens, branches=branches, base_mva=100, enable_candidate_demand_probes=True
    )
    model = net._model
    model.Params.Method = 1
    model.Params.DualReductions = 0
    model.setAttr(
        "RHS",
        list(net._balance_rows.values()),
        [b.demand_mw + data[b.bus_id] - fixed.get(b.bus_id, 0) for b in buses],
    )
    model.setObjective(gp.quicksum(net._candidate_demand_columns.values()), gp.GRB.MAXIMIZE)
    results = []
    for bus, x in net._candidate_demand_columns.items():
        x.UB = 4000
        model.optimize()
        assert model.Status == 2
        results.append({"bus": bus, "headroom_mw": round(x.X, 5)})
        x.UB = 0
    write(OUT / "peak.csv", results)
    print("Peak standalone max", max(results, key=lambda r: r["headroom_mw"]))


def pockets():
    """Cost in background MW lost per extra MW at a bus, in the LP that
    maximizes one fixed mix of class demand. Low values give room to grow."""
    import gurobipy as gp

    if __package__:
        from .w3s1_bus_screen import PeriodScreen
    else:
        from w3s1_bus_screen import PeriodScreen
    import numpy as np

    h = {r["bus"]: float(r["headroom_mw"]) for r in read(OUT / "peak.csv")}
    rows = {bus: dict(bus=bus, headroom_mw=v) for bus, v in h.items()}
    signatures = set()
    mixes = dict(w2=rivals(1), w3=loads(), high=Counter({b: 1 for b, c in h.items() if c > 1350}))
    for t in (109, 105, 101, 97):
        for label, mix in mixes.items():
            sc = PeriodScreen(t, loads())
            m = sc.model
            rhs = sum(mix.values())
            col = gp.Column([-v / rhs for v in mix.values()], [sc.rows[k] for k in mix])
            x = m.addVar(lb=0, ub=20000, column=col)
            m.setObjective(x, gp.GRB.MAXIMIZE)
            sc.network._optimize()
            tag = f"{label}_{t}"
            print(tag, round(x.X, 1), flush=True)
            signatures.update(":".join(parts) for parts in sc.binding_signatures())
            for bus in rows:
                rows[bus][tag] = round(-sc.rows[bus].Pi, 5)
    for row in rows.values():
        row["impact"] = round(
            float(np.mean([v for k, v in row.items() if "_" in k and k != "headroom_mw"])), 5
        )
    write(OUT / "pockets.csv", list(rows.values()))
    (OUT / "signatures.json").write_text(json.dumps(sorted(signatures)))


def price_screen():
    import numpy as np

    if __package__:
        from .w3s1_bus_screen import RULES, PeriodScreen
    else:
        from w3s1_bus_screen import RULES, PeriodScreen
    data = read(OUT / "pockets.csv")
    pool = {str(b) for d in layouts().values() for b, c, g, p in d} | set(
        "1048 1047 7076 7080 8057 8060 8061 5049 2021 2113 6161 6197 5358 6102 6067 6292 5033 2011 5015 5179 8155".split()
    )
    saved = read(ROOT / "runs/w3s1-bruteforce/bus_metrics_final.csv")
    for area in "12345678":
        temp = [r for r in data if r["bus"][0] == area]
        pool.update(r["bus"] for r in sorted(temp, key=lambda r: float(r["headroom_mw"]), reverse=True)[:8])
        pool.update(r["bus"] for r in sorted(temp, key=lambda r: float(r["impact"]))[:8])
        for key in ("lmp_100", "lmp_500"):
            choices = [r for r in saved if r["bus_id"][0] == area and r[key]]
            pool.update(r["bus_id"] for r in sorted(choices, key=lambda r: float(r[key]))[:6])
    sizes = (50, 100, 150, 250, 375, 500, 750)
    pps = [(b, s) for b in sorted(pool) for s in sizes]
    weights = json.loads(RULES.read_text())["period_weight_hours"]
    hours = [d + h for d in range(0, 120, 24) for h in (1, 6, 13, 20)]
    coefs = [weights[t] for t in hours]
    signatures = set(json.loads((OUT / "signatures.json").read_text()))
    prices = []
    for t in hours:
        mw = 0 if t >= 96 else 3500
        sc = PeriodScreen(t, loads() + rivals(mw))
        signatures.update(":".join(parts) for parts in sc.binding_signatures())
        print("prices", t, len(pps), flush=True)
        prices.append([(sc.price({b: s}, [b]) or [np.nan])[0] for b, s in pps])
    prices = np.array(prices)
    result = []
    for i, (b, s) in enumerate(pps):
        ok = np.isfinite(prices[:, i])
        normal = ok & (np.array(hours) < 96)
        row = dict(
            bus=b,
            load=s,
            feasible=int(ok.sum()),
            normal_lmp=round(float(np.average(prices[normal, i], weights=np.array(coefs)[normal])), 4)
            if normal.sum() == 16
            else "",
            peak_lmp=round(float(prices[-2, i]), 4) if ok[-2] else "",
        )
        result.append(row)
    write(OUT / "price.csv", result)
    (OUT / "signatures.json").write_text(json.dumps(sorted(signatures)))


def shift():
    """Test the local LP sensitivity with practical block sizes."""
    import gurobipy as gp

    if __package__:
        from .w3s1_bus_screen import PeriodScreen
    else:
        from w3s1_bus_screen import PeriodScreen
    data = read(OUT / "pockets.csv")
    h = {r["bus"]: float(r["headroom_mw"]) for r in data}
    pool = sorted(
        {
            r["bus"]
            for r in data
            if float(r["impact"]) < 0.65 or float(r["headroom_mw"]) > 1450 or float(r["w2_109"]) < 0.25
        }
        | set(
            "1048 1047 7076 7080 8057 8060 8061 5049 2021 2113 6161 6197 5358 6102 6067 6292 5033 2011 5015 5179 8155".split()
        )
    )
    mixes = dict(w2=rivals(1), w3=loads(), high=Counter({b: 1 for b, c in h.items() if c > 1350}))
    rows = []
    for t in (109, 105, 101):
        for label, mix in mixes.items():
            sc = PeriodScreen(t, loads())
            m = sc.model
            rhs = sum(mix.values())
            col = gp.Column([-v / rhs for v in mix.values()], [sc.rows[k] for k in mix])
            x = m.addVar(lb=0, ub=20000, column=col)
            m.setObjective(x, gp.GRB.MAXIMIZE)
            sc.network._optimize()
            cap = x.X
            print("shift", t, label, round(cap, 1), len(pool), flush=True)
            for b in pool:
                for s in (25, 50, 100, 150, 250, 375, 500, 750):
                    if t == 109 and h[b] < s:
                        break
                    sc.rows[b].RHS = sc.rhs[b] + s
                    m.optimize()
                    if m.Status == 3:
                        break
                    assert m.Status == 2
                    rows.append(
                        dict(
                            bus=b,
                            time=t,
                            mix=label,
                            load=s,
                            background_max=round(cap, 4),
                            delta_background=round(x.X - cap, 4),
                            delta_class=round(x.X - cap + s, 4),
                        )
                    )
                sc.rows[b].RHS = sc.rhs[b]
    write(OUT / "shift.csv", rows)


def layouts():
    """Distinct 1,500 MW layouts, including deliberate common-pocket controls."""
    specs = {
        "single_east": {8057: 1500},
        "single_north": {2021: 1500},
        "single_old": {6161: 1500},
        "same_path": {8057: 500, 8060: 500, 8061: 500},
        "three_core": {8057: 500, 2021: 500, 5049: 500},
        "placement_east": {8057: 750, 1048: 375, 7080: 375},
        "placement_north": {2021: 750, 1048: 375, 7080: 375},
        "historical_a": {5358: 850, 6292: 450, 6197: 200},
        "historical_f": {5358: 400, 6102: 300, 1048: 250, 6067: 225, 7080: 225, 6292: 100},
        "historical_w2": {2011: 300, 5015: 300, 5179: 300, 5358: 300, 8155: 300},
        "wc": {1048: 450, 7080: 750, 1066: 150, 1041: 150},
        "wc_small": {1047: 250, 7076: 500, 1066: 150, 1041: 150, 7150: 150, 6076: 100, 8057: 200},
        "three_hidden": {7079: 500, 1047: 500, 7150: 500},
        "five_hidden": {7079: 300, 1047: 300, 7150: 300, 6076: 300, 8074: 300},
        "hybrid": {7080: 750, 1048: 150, 1065: 150, 7150: 150, 1025: 150, 8074: 150},
        "spread": {
            b: 100
            for b in (
                7077,
                7150,
                7126,
                6076,
                6230,
                1025,
                1041,
                1065,
                7080,
                1048,
                8057,
                2021,
                3045,
                5049,
                8074,
            )
        },
        "relief": {
            7077: 50,
            7150: 100,
            6076: 100,
            1048: 250,
            7080: 600,
            1041: 100,
            1065: 100,
            1056: 100,
            6102: 100,
        },
        "relief_coast": {
            7077: 50,
            7150: 100,
            7390: 100,
            1048: 250,
            7080: 750,
            1041: 100,
            1065: 100,
            1061: 50,
        },
        "price_small": {
            1041: 100,
            1065: 100,
            1061: 50,
            1056: 100,
            1025: 50,
            1027: 75,
            7077: 50,
            7150: 100,
            1048: 125,
            7080: 150,
            6076: 100,
            2048: 100,
            7208: 200,
            8031: 150,
            3129: 50,
        },
        "relief_five": {7077: 75, 7150: 125, 1048: 400, 7080: 800, 1041: 100},
        "relief_six": {7077: 75, 7150: 125, 1048: 325, 7080: 775, 1041: 100, 1065: 100},
        "lp_support": {
            1025: 45,
            1042: 15,
            1048: 195,
            3043: 55,
            3045: 20,
            6076: 125,
            6230: 50,
            6293: 45,
            7077: 120,
            7081: 525,
            7126: 25,
            7150: 85,
            7187: 70,
            8159: 125,
        },
        "lp_short": {
            1048: 200,
            6076: 125,
            7077: 100,
            7081: 550,
            7150: 100,
            7187: 75,
            8159: 125,
            1041: 100,
            1065: 100,
            1025: 25,
        },
        "lp_recharge": {
            1025: 45,
            1041: 10,
            1048: 190,
            3044: 35,
            6076: 20,
            6230: 60,
            7077: 70,
            7080: 445,
            7150: 325,
            7390: 300,
        },
        "lp_trim": {1047: 200, 6076: 100, 7077: 75, 7080: 675, 7150: 150, 7187: 75, 8159: 125, 1041: 100},
        "relief_three": {7077: 90, 1047: 550, 7080: 860},
    }
    # This is one inferred portfolio matching the public totals. Its ownership
    # and original submissions were not published. Keep the exact archived
    # ordering and numeric types for repeatability when the run is unavailable.
    specs["historical_spread"] = dict(
        zip(
            "1033 1047 3018 3050 4014 4146 6004 6056 6066 6161 6197 6239 7076 7341 8043".split(),
            map(float, [75, 125, 50, 225, 75, 225, 50, 75, 50, 75, 75, 75, 75, 200, 50]),
            strict=True,
        )
    )
    for k, d in specs.items():
        assert abs(sum(d.values()) - 1500) < 1e-6, k
    return {k: [[str(b), mw, 0, 0] for b, mw in d.items()] for k, d in specs.items()}


def mix_lp():
    """Support 1500 flat MW and maximize additional fixed rival mixes.
    This is a sizing screen; the fixed time weights are not an allocation.
    No battery, no dispatch costs, independent background size per probe.
    """
    import gurobipy as gp
    import numpy as np
    from scipy.sparse import coo_matrix, diags
    from tools.activsg2000 import dcopf

    h = {r["bus"]: float(r["headroom_mw"]) for r in read(OUT / "peak.csv")}
    mixes = dict(w2=rivals(1), w3=loads(), high=Counter({b: 1 for b, c in h.items() if c > 1350}))
    art = dcopf.load_prepared_artifact(ART)
    buses, gens, branches, fixed = dcopf.prepared_period_inputs(ART, art, period_index=109)
    idx = {b.bus_id: i for i, b in enumerate(buses)}
    n = len(idx)
    k = len(branches)
    incidence = coo_matrix(
        (
            [1.0, -1.0] * k,
            (
                np.repeat(np.arange(k), 2),
                [idx[z] for line in branches for z in (line.from_bus_id, line.to_bus_id)],
            ),
        ),
        shape=(k, n),
    ).tocsr()
    f = diags([line.susceptance_pu / 10 for line in branches]) @ incidence
    lap = incidence.T @ f
    lim = np.array([line.thermal_limit_mw for line in branches])
    supply = np.zeros(n)
    for gen in gens:
        supply[idx[gen.bus_id]] += gen.p_max_mw
    model = gp.Model()
    model.Params.Threads = 1
    model.Params.OutputFlag = 0
    model.Params.Method = 1
    x = model.addMVar(n, lb=0, ub=750)
    model.addConstr(x.sum() == 1500)
    w3 = loads()
    objective = {}
    for t in (109, 105, 101):
        bus_t, _, _, fixed = dcopf.prepared_period_inputs(ART, art, period_index=t)
        demand = np.array([b.demand_mw + w3[b.bus_id] - fixed.get(b.bus_id, 0) for b in bus_t])
        for name, mix in mixes.items():
            dist = np.array([mix[b] for b in idx]) / sum(mix.values())
            theta = model.addMVar(n, lb=-gp.GRB.INFINITY)
            theta[0].LB = 0
            theta[0].UB = 0
            gen = model.addMVar(n, lb=0, ub=supply)
            y = model.addMVar(1, lb=0, ub=15000)
            model.addConstr(gen - lap @ theta - x - dist.reshape(-1, 1) @ y == demand)
            model.addConstr(f @ theta <= lim)
            model.addConstr(f @ theta >= -lim)
            objective[(t, name)] = y
    for cap, wt in [
        (750, (1, 1, 1)),
        (300, (1, 1, 1)),
        (150, (1, 1, 1)),
        (500, (1, 4, 2)),
        (250, (1, 4, 2)),
        (300, (0.05, 1, 8)),
    ]:
        x.UB = cap
        model.setObjective(sum(wt[(109 - t) // 4] * y for (t, name), y in objective.items()), gp.GRB.MAXIMIZE)
        model.optimize()
        if model.Status != 2:
            raise RuntimeError(f"LP status {model.Status}, size {cap}, weights {wt}")
        X = x.X
        print(
            "LP", cap, wt, model.ObjVal, {b: round(X[i], 2) for b, i in idx.items() if X[i] > 0.1}, flush=True
        )
        write(
            OUT / f"lp_{cap}_{wt[2]}.csv",
            [dict(bus=b, load=round(X[i], 6)) for b, i in idx.items() if X[i] > 1e-5],
        )


def signed_flows():
    """Shift factors at binding lines for a +100 MW load balanced by
    supply distributed in proportion to MW ratings."""
    import numpy as np
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.linalg import splu

    idx = {r["bus_id"]: i for i, r in enumerate(read(ART / "bus.csv"))}
    lines = [r for r in read(ART / "branch_limits.csv") if int(r["status"])]
    n = len(idx)
    k = len(lines)
    lookup = {r["branch_id"]: i for i, r in enumerate(lines)}
    inc = coo_matrix(
        (
            [1.0, -1.0] * k,
            (np.repeat(np.arange(k), 2), [idx[r[z]] for r in lines for z in ("from_bus_id", "to_bus_id")]),
        ),
        shape=(k, n),
    ).tocsr()
    f = diags([1 / float(r["reactance_pu"]) for r in lines]) @ inc
    lap = (inc.T @ f)[1:, 1:].tocsc()
    cap = np.zeros(n)
    for g in read(ART / "generator_limits.csv"):
        cap[idx[g["bus_id"]]] += float(g["p_max_mw"]) * int(g["status"])
    signatures = json.loads((OUT / "signatures.json").read_text())
    rows = [lookup[s.split(":")[0]] for s in signatures]
    orientation = np.array([1 if s.endswith("upper") else -1 for s in signatures])
    h = np.zeros((len(rows), n))
    h[:, 1:] = splu(lap).solve(f[rows, 1:].toarray().T).T
    signed = 100 * (h @ (cap / cap.sum())[:, None] - h) * orientation[:, None]
    write(
        OUT / "signed.csv",
        [{"bus": b, **dict(zip(signatures, np.round(signed[:, i], 4)))} for b, i in idx.items()],
    )
    for b in "1048 1065 1041 7080 7077 7150 8057 6076 7126 7390 6161 5033".split():
        print(b, [(s, round(float(val), 2)) for s, val in zip(signatures, signed[:, idx[b]]) if abs(val) > 4])


def report():
    """Write the screening evidence and validate all layouts against the grid."""
    headroom = {r["bus"]: float(r["headroom_mw"]) for r in read(OUT / "peak.csv")}
    shifts = {
        (r["bus"], r["load"]): r for r in read(OUT / "shift.csv") if r["time"] == "109" and r["mix"] == "w2"
    }
    signed = {r["bus"]: r for r in read(OUT / "signed.csv")}
    prices = {(r["bus"], r["load"]): r for r in read(OUT / "price.csv")}
    plans = layouts()
    reference = ROOT / "analysis/week3/w3s2_carryover/inputs/team-009.csv"
    if reference.exists():
        assert plans["historical_spread"] == [
            [row["bus_id"], float(row["connection_capacity_mw"]), 0, 0] for row in read(reference)
        ]
    assert len(headroom) == 2000
    assert len(prices) == len({b for b, _ in prices}) * 7
    assert all(b in headroom and c > 0 and p == g == 0 for team in plans.values() for b, c, g, p in team)
    assert all(len({site[0] for site in team}) == len(team) for team in plans.values())
    assert len({tuple(sorted(tuple(site) for site in team)) for team in plans.values()}) == len(plans)
    assert abs(headroom["8057"] - 1577.495) < 0.01
    assert abs(headroom["5358"] - 1068.08) < 0.01
    assert float(shifts["7077", "100"]["delta_background"]) > 750
    (OUT / "layouts.json").write_text(json.dumps(plans, indent=2) + "\n")
    examples = "1041 1065 1056 1048 7080 7077 7150 6076 8057 2021 5358 6161".split()
    table = []
    for b in examples:
        p = [prices[b, s]["normal_lmp"] or "—" for s in ("50", "100", "150", "250")]
        table.append(
            "| "
            + " | ".join(
                [
                    b,
                    f"{headroom[b]:,.1f}",
                    *p,
                    shifts[b, "100"]["delta_background"],
                    signed[b]["b02355:lower"],
                ]
            )
            + " |"
        )
    note = f"""# W3S2 siting evidence

The screen covers all 2,000 buses at peak and {len(prices) // 7} buses at seven load sizes across 20 hours. It proposes {len(plans)} layouts for joint scoring. These are screening results. They cannot establish an award, annual bill or rank.

| Bus | Peak MW | 50 MW LMP | 100 MW LMP | 150 MW LMP | 250 MW LMP | Other MW gained at 100 MW | Signed flow change at 100 MW |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

## How to interpret the probes

- **Peak MW** is the maximum extra demand at one bus at period 109 with the W3S1 published grid load carried, all storage idle and no new rivals. The single-site limit at 8057 matches the limits at 8060 and 8061 to 0.01 MW. These three share a corridor.
- **LMP** is the weighted mean settlement price in dollars per MWh for an isolated additional load in 16 ordinary-day probes. Each uses 3,500 MW of additional background load spread like W2S2 awarded grid demand excluding 6161. A dash means at least one infeasible probe. Four additional peak-day probes use no new rivals. All probes fix W3S1 batteries idle. [All prices and feasibility counts](price.csv)
- **Other MW gained** compares maximum feasible background MW with and without a new 100 MW load at period 109. The W2S2-inspired background shape is fixed, and its magnitude may change. The baseline is {float(shifts["7077", "100"]["background_max"]):,.1f} MW. A positive number means the added withdrawal relieves congestion enough to increase other service under these assumptions. Each step is tested separately. [Changes by size, hour and rival mix](shift.csv)
- **Signed flow change** is the linear response on b02355 toward its lower flow limit, in MW, for 100 MW of additional demand. The balancing supply is distributed in proportion to generator capacity. Positive values consume margin and negative values relieve the limit. Actual dispatch can use a different balancing pattern. [All active directions](signed.csv)

## What to test in the joint model

1. Compare 1041 and 1065 at 50–100 MW against larger sites. Their isolated bills rise sharply above 100 MW. They have similar impacts on b00074 so the combined price could differ.
2. Combine Far West and Coast withdrawals that oppose each other on b02355. Keep 7077 small since its price rises between 50 and 100 MW. Check neighboring congestion and charging as well as the peak.
3. Compare the handcrafted relief portfolios with the four lp_ layouts. The latter use rounded blocks from a network LP that maximizes additional feasible rival demand while connecting 1,500 MW of flat load. It uses period 109, 105 and 101 with three fixed spatial shapes. These are W2S2 excluding 6161, W3S1, and equal shares among buses with over 1,350 MW of peak hosting. The LP files contain continuous site MW before rounding; the layouts include deliberate changes to investigate location, cost and size. No LP assumptions are used as final scores.

To regenerate the tables, run `.venv/bin/python analysis/week3/w3s2_layouts.py` from the repository root. The raw W3S1 reconstruction and W3S1 screen must be available in the runs folder. [Candidate sites](layouts.json)
"""
    (OUT / "report.md").write_text(note)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    peak()
    pockets()
    shift()
    price_screen()
    signed_flows()
    mix_lp()
    report()
