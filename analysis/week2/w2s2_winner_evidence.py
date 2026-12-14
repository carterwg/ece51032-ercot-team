"""Inspect public Week 2 bus patterns. Run with PYTHONPATH=ercot-connection-game.

The standalone network screen is a period-109 sensitivity. It does not assign
equipment to teams or simulate the award process.
"""

import csv
import json
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[2]
NET = ROOT / "ercot-connection-game/data/processed/activsg2000_representative_v1"
W2 = ROOT / "analysis/week2"
OUT = W2 / "results/submission2/winner_study"
S1 = W2 / "public_results/new_installations_by_bus_w2s1.csv"
S2 = ROOT / "submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv"


def rows(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def tab(path):
    return {r["bus_id"]: r for r in rows(path)}


def write(name, data):
    with (OUT / name).open("w", newline="") as f:
        c = csv.DictWriter(f, fieldnames=list(data[0]))
        c.writeheader()
        c.writerows(data)


def screen():
    from tools.activsg2000 import dcopf

    scenario = dcopf.load_prepared_artifact(NET)
    s1 = tab(S1)
    prior = {b: float(r["grid_load_mw"]) for b, r in s1.items()}
    assert abs(sum(prior.values()) - 12750) < 0.01
    t = 109
    buses, gens, branches, fixed = dcopf.prepared_period_inputs(
        NET, scenario, period_index=t
    )
    grid = dcopf.GurobiReusableDCOPFModel(
        buses=buses, generators=gens, branches=branches, base_mva=100
    )
    m = grid._model
    m.Params.Method = 1
    m.Params.FeasibilityTol = 1e-7
    base = {r.bus_id: r.demand_mw + prior.get(r.bus_id, 0) for r in buses}
    dispatch = grid.solve(None, fixed, demand_mw_by_bus=base)
    extra = m.addVar(lb=0, name="additional_load")
    m.setObjective(extra, grid._gp.GRB.MAXIMIZE)
    prev = None
    result = []
    try:
        for bus in sorted(base, key=int):
            if prev is not None:
                m.chgCoeff(grid._balance_rows[prev], extra, 0)
            m.chgCoeff(grid._balance_rows[bus], extra, -1)
            grid._optimize()
            result.append(
                dict(
                    bus_id=bus,
                    peak_MW=round(extra.X, 6),
                    peak_lmp=dispatch.balance_dual_by_bus[bus],
                )
            )
            prev = bus
    finally:
        m.dispose()
    assert len(result) == 2000
    write("s1_peak.csv", sorted(result, key=lambda r: -r["peak_MW"]))
    print(
        "Peak screening complete",
        len(result),
        max(r["peak_MW"] for r in result),
        sum(r["peak_MW"] >= 150 for r in result),
    )


def independent_check():
    from dataclasses import replace

    from tools.activsg2000 import dcopf

    s1 = tab(S1)
    prior = {b: float(r["grid_load_mw"]) for b, r in s1.items()}
    scenario = dcopf.load_prepared_artifact(NET)
    buses, gens, branches, fixed = dcopf.prepared_period_inputs(
        NET, scenario, period_index=109
    )
    buses = tuple(
        replace(r, demand_mw=r.demand_mw + prior.get(r.bus_id, 0)) for r in buses
    )
    grid = dcopf.ReusableDCOPFModel(
        buses=buses,
        generators=gens,
        branches=branches,
        base_mva=100,
        enable_candidate_demand_probes=True,
    )
    ranks = rows(OUT / "s1_peak.csv")
    verified = []
    for k, r in enumerate(ranks[:55], 1):
        bus = r["bus_id"]
        headroom, status = grid.max_additional_demand(
            buses, bus, fixed_injection_mw_by_bus=fixed
        )
        assert status == "optimal", (bus, status)
        error = abs(float(r["peak_MW"]) - headroom)
        assert error < 0.01, (bus, error)
        verified.append(
            dict(
                rank=k,
                bus_id=bus,
                gurobi_MW=r["peak_MW"],
                highs_MW=round(headroom, 6),
                difference_MW=round(error, 8),
            )
        )
    assert all(a["highs_MW"] > b["highs_MW"] for a, b in zip(verified, verified[1:]))
    write("solver_check.csv", verified)
    print("Largest solver difference", max(x["difference_MW"] for x in verified))


def all_hours(picks):
    """Check the selected sites in all periods, all other sites are bounded above by their peak value."""
    from tools.activsg2000 import dcopf

    s1 = tab(S1)
    prior = {b: float(r["grid_load_mw"]) for b, r in s1.items()}
    scenario = dcopf.load_prepared_artifact(NET)
    hours = [
        dcopf.prepared_period_inputs(NET, scenario, period_index=t) for t in range(120)
    ]
    buses, gens, branches, fixed = hours[109]
    busids = [x.bus_id for x in buses]
    values = {}
    for t, (b, g, edges, f) in enumerate(hours):
        assert g == gens and edges == branches and [r.bus_id for r in b] == busids
        values[t] = [
            r.demand_mw + prior.get(r.bus_id, 0) - (f or {}).get(r.bus_id, 0) for r in b
        ]
    grid = dcopf.GurobiReusableDCOPFModel(
        buses=buses, generators=gens, branches=branches, base_mva=100
    )
    m = grid._model
    m.Params.Method = 1
    m.Params.FeasibilityTol = 1e-7
    rhs = [grid._balance_rows[i] for i in busids]
    extra = m.addVar(lb=0, name="additional_load")
    m.setObjective(extra, grid._gp.GRB.MAXIMIZE)
    prev = None
    summary = [dict(period=t) for t in range(120)]
    try:
        for i in picks:
            if prev is not None:
                m.chgCoeff(grid._balance_rows[prev], extra, 0)
            m.chgCoeff(grid._balance_rows[i], extra, -1)
            prev = i
            for t in sorted(values, key=lambda t: sum(values[t]), reverse=True):
                m.setAttr("RHS", rhs, values[t])
                grid._optimize()
                summary[t][i] = round(extra.X, 6)
            print(i, min((r[i], r["period"]) for r in summary), flush=True)
    finally:
        m.dispose()
    write("selected_hours.csv", summary)


AREAS = dict(
    zip(
        "12345678",
        [
            "Far West",
            "North",
            "West",
            "South",
            "North Central",
            "South Central",
            "Coast",
            "East",
        ],
        strict=True,
    )
)


def choose(order, cap):
    selected = []
    for bus in order:
        if sum(x[0] == bus[0] for x in selected) < cap:
            selected.append(bus)
            if len(selected) == 10:
                return selected
    raise ValueError("insufficient buses")


def reconstruct():
    s2 = tab(S2)
    visible = [
        b
        for b, r in s2.items()
        if float(r["grid_load_mw"]) == 150 and float(r["storage_power_mw"]) == 112.5
    ]
    hidden = [
        b
        for b, r in s2.items()
        if float(r["grid_load_mw"]) > 150
        and float(r["grid_load_mw"]) - float(r["storage_power_mw"]) == 37.5
    ]
    assert len(visible) == 9 and hidden == ["5131"]
    return set(visible + hidden)


def joint_fit(expected):
    """One accounting partition of the public awards. No inference about actual team IDs."""
    table = tab(S2)
    pieces = []

    def record(b, label, c, g, p):
        pieces.append(
            dict(bus_id=b, group=label, load_mw=c, generator_mw=g, storage_power_mw=p)
        )

    for b, r in table.items():
        c, g, p = (float(r[k]) for k in ("load_mw", "generator_mw", "storage_power_mw"))
        if b in expected:
            record(b, "Inferred winner", 150, 0, 112.5)
            c -= 150
            p -= 112.5
        if b == "6161":
            record(b, "Team 07", c, g, p)
        elif g > 0:
            assert c == g and p == 0
            record(
                b,
                {500: "Self-powered A", 150: "Self-powered B", 20: "Mixed small sites"}[
                    g
                ],
                c,
                g,
                p,
            )
        elif b in ("1047", "7076"):
            record(b, "120 percent", 100, 0, 120)
            record(b, "Tied A", 100, 0, 100)
            record(b, "50 percent", 250, 0, 125)
        elif b == "6197":
            record(b, "Tied A", 100, 0, 100)
            record(b, "50 percent", 250, 0, 125)
        elif b == "7081":
            record(b, "Mixed small sites", 5, 0, 0)
            record(b, "50 percent", 250, 0, 125)
        elif b == "4195":
            record(b, "120 percent", 100, 0, 120)
            record(b, "50 percent", 18.046, 0, 9.023)
        elif c == p == 300:
            record(b, "Tied A", c, 0, p)
        elif c == p and c in (100, 400):
            record(b, "Tied B", c, 0, p)
        elif c == 100 and p == 120:
            record(b, "120 percent", c, 0, p)
        elif b in ("5015", "5033", "5049"):
            record(b, "Small partial awards", c, 0, p)
        elif 0 < c <= 5 and p == 0:
            record(b, "Mixed small sites", c, 0, p)
        else:
            assert c == g == p == 0, (b, c, g, p)
    cols = ["load_mw", "generator_mw", "storage_power_mw"]
    assert len(table) == 136 and set(table) == {x["bus_id"] for x in pieces}
    for b, r in table.items():
        for k in cols:
            assert (
                abs(sum(t[k] for t in pieces if t["bus_id"] == b) - float(r[k])) < 1e-6
            ), (b, k)
        assert (
            abs(
                float(r["load_mw"])
                - float(r["generator_mw"])
                - float(r["grid_load_mw"])
            )
            < 1e-6
        )
        assert (
            abs(float(r["storage_energy_mwh"]) - 4 * float(r["storage_power_mw"]))
            < 0.0021
        )
    rules = json.loads(
        (
            ROOT
            / "ercot-connection-game/data/teaching/dispatch_scoring_rules_representative_v1.json"
        ).read_text()
    )
    weights = rules["period_weight_hours"]
    site = (
        sum(w * t for w, t in zip(weights, rules["it_value_per_mwh"], strict=True))
        - rules["site_cost_per_mw"]
    )
    battery = (
        rules["storage_capital_cost_per_mw"] + 4 * rules["storage_capital_cost_per_mwh"]
    )
    fuel = sum(
        r["capacity_fraction"] * r["marginal_cost_per_mwh"]
        for r in rules["team_generator_cost_curve"]
    )
    gen = rules["generator_capital_cost_per_mw"] + sum(weights) * fuel
    models = []
    for label in sorted({x["group"] for x in pieces}):
        sample = [x for x in pieces if x["group"] == label]
        c, g, p = [round(sum(x[k] for x in sample), 3) for k in cols]
        assert c <= 1500
        models.append(
            dict(
                group=label,
                awarded_load_mw=c,
                generator_mw=g,
                storage_mw=p,
                score_billions=(site * c - battery * p - gen * g) / 1e9,
            )
        )
    models.sort(key=lambda r: -r["score_billions"])
    v = [r["score_billions"] for r in models]
    assert (
        len(v) == 10
        and round(v[0], 3) == 53.215
        and round(median(v), 3) == 44.762
        and round(v[-1], 3) == 7.467
    )
    assert sum(round(k, 3) == 52.690 for k in v) == 3
    write("possible_class_groups.csv", models)
    write("possible_bus_splits.csv", pieces)
    return models


def compare():
    s1, s2 = tab(S1), tab(S2)
    assert all(AREAS[i[0]] == r["area"] for data in [s1, s2] for i, r in data.items())
    assert len(set(s1) | set(s2)) > 136
    peak = tab(OUT / "s1_peak.csv")
    order = sorted(peak, key=lambda i: -float(peak[i]["peak_MW"]))
    assert len(peak) == 2000
    picks = choose(order, 3)
    inferred = reconstruct()
    assert set(picks) == inferred
    models = joint_fit(inferred)
    hour_data = rows(OUT / "selected_hours.csv")
    selected = []
    for b in picks:
        r = s2[b]
        vals = [float(t[b]) for t in hour_data]
        assert len(vals) == 120 and vals.index(min(vals)) == 109
        assert abs(min(vals) - float(peak[b]["peak_MW"])) < 0.001
        proof = (
            "shared 400 + 150 inferred"
            if b == "5131"
            else (
                "150 net after local generation"
                if float(r["generator_mw"])
                else "direct 150 load"
            )
        )
        selected.append(
            dict(
                bus_id=b,
                area=r["area"],
                bus_name=r["bus_name"],
                grid_rank=order.index(b) + 1,
                area_rank=[i for i in order if i[0] == b[0]].index(b) + 1,
                peak_MW=peak[b]["peak_MW"],
                minimum_MW=min(vals),
                binding_period=109,
                previous_grid_MW=s1.get(b, {}).get("grid_load_mw", 0),
                public_award_mw=r["load_mw"],
                public_generation_mw=r["generator_mw"],
                public_storage_mw=r["storage_power_mw"],
                inferred_load_mw=150,
                inferred_battery_mw=112.5,
                inferred_mwh=450,
                evidence=proof,
            )
        )
    write("likely_sites.csv", selected)
    native = tab(W2 / "bus_screening_metrics_all_2000.csv")
    methods = []
    orders = [
        ("W2 with S1 grid load, peak period", order),
        (
            "W2 before S1, minimum over 120 periods",
            sorted(
                native, key=lambda i: -float(native[i]["minimum_hosting_capacity_mw"])
            ),
        ),
        (
            "Highest sum of incident ratings",
            sorted(
                native,
                key=lambda i: -float(native[i]["connected_branch_thermal_limit_mva"]),
            ),
        ),
        (
            "Lowest pre-bid peak price",
            sorted(order, key=lambda i: float(peak[i]["peak_lmp"])),
        ),
    ]
    for name, ranking in orders:
        for cap in range(2, 11):
            sites = choose(ranking, cap)
            methods.append(
                dict(
                    screen=name,
                    sites_per_area=cap,
                    overlap=len(inferred.intersection(sites)),
                    buses=" ".join(sites),
                )
            )
    write("rule_comparison.csv", methods)
    print(
        "Portfolio",
        picks,
        "score",
        models[0]["score_billions"],
        "cap overlap",
        [r["overlap"] for r in methods[:9]],
    )
    print(
        "Mean capacity of first 10 vs selected",
        *[mean(float(peak[i]["peak_MW"]) for i in v) for v in [order[:10], picks]],
    )
    return selected


def joint_hosting():
    """Compare equal siting plans before new competitors. Idle storage, one peak hour."""
    from tools.activsg2000 import dcopf

    scenario = dcopf.load_prepared_artifact(NET)
    prior = {b: float(r["grid_load_mw"]) for b, r in tab(S1).items()}
    buses, gens, branches, fixed = dcopf.prepared_period_inputs(
        NET, scenario, period_index=109
    )
    grid = dcopf.GurobiReusableDCOPFModel(
        buses=buses, generators=gens, branches=branches, base_mva=100
    )
    m = grid._model
    m.Params.Method = 1
    m.Params.FeasibilityTol = 1e-7
    base = {r.bus_id: r.demand_mw + prior.get(r.bus_id, 0) for r in buses}
    grid._set_rhs(None, fixed, base)
    extra = m.addVar(lb=0, name="added_load_across_ten_buses")
    m.setObjective(extra, grid._gp.GRB.MAXIMIZE)
    prev = []
    plans = []
    peak = tab(OUT / "s1_peak.csv")
    try:
        for cap in range(2, 11):
            ids = choose(list(peak), cap)
            for i in prev:
                m.chgCoeff(grid._balance_rows[i], extra, 0)
            for i in ids:
                m.chgCoeff(grid._balance_rows[i], extra, -0.1)
            grid._optimize()
            plans.append(
                dict(
                    sites_per_area=cap,
                    peak_combined_mw=round(extra.X, 4),
                    mean_single_mw=round(
                        mean(float(peak[i]["peak_MW"]) for i in ids), 4
                    ),
                    largest_area_at_1500_mw=150
                    * max(sum(j[0] == i[0] for j in ids) for i in ids),
                    buses=" ".join(ids),
                )
            )
            prev = ids
    finally:
        m.dispose()
    write("area_comparison.csv", plans)


def render():
    peak = tab(OUT / "s1_peak.csv")
    prior = tab(S1)
    labels = {**prior, **tab(S2)}
    plans = rows(OUT / "area_comparison.csv")
    used = {i for p in plans for i in p["buses"].split()}
    matched = tab(OUT / "likely_sites.csv")
    data = {}
    for bus in used:
        r = matched.get(bus)
        evidence = None
        if r:
            evidence = (
                "Inferred shared block"
                if bus == "5131"
                else "After generation"
                if float(r["public_generation_mw"])
                else "Direct match"
            )
        name = labels.get(bus, {}).get("bus_name", "")
        data[bus] = dict(
            rank=list(peak).index(bus) + 1,
            area=AREAS[bus[0]],
            peak=peak[bus]["peak_MW"],
            previous=prior.get(bus, {}).get("grid_load_mw", 0),
            name=name.title(),
            match=evidence,
        )
    t = (W2 / "w2s2_winner_view.html").read_text()
    (OUT / "compare.html").write_text(
        t.replace(
            "/*DATA*/{}", json.dumps(dict(plans=plans, buses=data), allow_nan=False)
        )
    )


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rerun", action="store_true")
    args = cli.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    if args.rerun:
        screen()
        independent_check()
        all_hours(choose(list(tab(OUT / "s1_peak.csv")), 3))
        joint_hosting()
    compare()
    render()
