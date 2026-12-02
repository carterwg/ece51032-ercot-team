"""Binary five-bus selection with hourly DC feasibility cuts."""
import argparse
from collections import Counter
import csv
from itertools import chain
import json
from math import fsum
from pathlib import Path

import gurobipy as gp

from five_bus_search import APPROVED, OUTPUT, PRESCREEN, build_library, load_saved_field, sort_buses
from line_siting import setup
from tools.activsg2000 import dcopf

TOLERANCE = 1e-5


class HourlyScreen:
    """Find a supporting inequality by minimizing load shedding at a fixed bid."""

    def __init__(self, periods, buses):
        base_buses, generators, branches, _ = periods[0]
        if any(units != generators or lines != branches for _, units, lines, _ in periods):
            raise ValueError("The hourly check requires a shared topology and generator bounds")
        self.periods = periods
        self.buses = buses
        self.network = dcopf.GurobiReusableDCOPFModel(
            buses=base_buses, generators=generators, branches=branches, base_mva=100
        )
        self.model = self.network._model
        self.model.Params.Method = 1
        self.model.Params.FeasibilityTol = 1e-8
        shed = self.model.addVars([bus.bus_id for bus in base_buses], lb=0, name="shed")
        for bus, column in shed.items():
            self.model.chgCoeff(self.network._balance_rows[bus], column, 1)
        self.model.setObjective(shed.sum(), gp.GRB.MINIMIZE)
        self.native = [{bus.bus_id: bus.demand_mw for bus in inputs[0]} for inputs in periods]

    def check(self, hour, background, quantities):
        demand = self.native[hour].copy()
        for bus, amount in chain(background.items(), zip(self.buses, quantities, strict=True)):
            demand[bus] += amount
        self.network._set_rhs(None, self.periods[hour][3], demand)
        self.network._optimize()
        return float(self.model.ObjVal), [self.network._balance_rows[bus].Pi for bus in self.buses]

    def hours(self):
        return tuple(dict.fromkeys((109, 25, *range(len(self.periods)))))

    def background(self, field):
        raw = Counter()
        for _, plan in field.rivals.values():
            for site in plan.sites:
                if site.generator_mw or site.storage_power_mw:
                    raise ValueError("Use grid-only seed fields in the physical model")
                raw[site.bus_id] += site.connection_mw
        # The exact evaluator uses the original bids. This physical screen
        # requires one fixed, individually dispatchable withdrawal background.
        for percent in range(100, -1, -5):
            factor = percent / 100
            background = {bus: amount * factor for bus, amount in raw.items()}
            if all(self.check(hour, background, [0] * len(self.buses))[0] <= TOLERANCE
                   for hour in self.hours()):
                return factor, background
        raise RuntimeError("Native base network cannot be served")


def select(output, fields, number, excluded=(), scenario_cache=None):
    context, periods = setup()
    buses = sort_buses(APPROVED)
    library = build_library()
    if scenario_cache is not None:
        saved = json.loads(scenario_cache.read_text())
        for name in set(fields) - library.keys():
            library[name] = load_saved_field(saved[name])
    screen = HourlyScreen(periods, buses)
    model = gp.Model("five_site_master")
    model.Params.OutputFlag = 0
    model.Params.Threads = 1
    model.Params.MIPGap = 0
    model.Params.FeasibilityTol = 1e-8
    try:
        backgrounds = {name: screen.background(library[name]) for name in fields}
        y = model.addVars(buses, vtype=gp.GRB.BINARY, name="site")
        q = model.addVars(fields, buses, lb=0, ub=300, name="award")
        z = model.addVar(lb=0, ub=1500, name="minimum_award")
        model.addConstr(y.sum() == 5)
        for name in fields:
            model.addConstr(q.sum(name, "*") >= z)
            for bus in buses:
                model.addConstr(q[name, bus] <= 300 * y[bus])
        for layout in excluded:
            if set(layout) <= set(buses):
                model.addConstr(gp.quicksum(y[bus] for bus in layout) <= 4)
        # Prefer well-tested representatives among ties in physical service.
        with (PRESCREEN / "corridor_shortlist.csv").open() as stream:
            margins = {row["representative"]: float(row["worst_probe_mw"]) for row in csv.DictReader(stream)}
        model.ModelSense = gp.GRB.MAXIMIZE
        model.setObjectiveN(z, index=0, priority=2, abstol=0, reltol=0)
        model.setObjectiveN(gp.quicksum(margins[bus] * y[bus] for bus in buses), index=1, priority=1)

        proposals = []
        cuts = 0
        for iteration in range(100):
            model.optimize()
            if model.Status != gp.GRB.OPTIMAL:
                raise RuntimeError(f"Five-site selection solver status {model.Status}")
            best = tuple(bus for bus in buses if y[bus].X > .5)
            proposals_mw = {name: [float(q[name, bus].X) for bus in buses] for name in fields}
            violations = 0
            for name, vector in proposals_mw.items():
                background = backgrounds[name][1]
                rejected_hours = []
                for hour in screen.hours():
                    shed, gradient = screen.check(hour, background, vector)
                    if shed > TOLERANCE:
                        rejected_hours.append((shed, gradient))
                # Add the most violated hours together. These LP dual cuts
                # constrain all future layouts, including those with other buses.
                for shed, gradient in sorted(rejected_hours, key=lambda pair: -pair[0])[:8]:
                    terms = gp.quicksum(value * q[name, bus] for value, bus in zip(gradient, buses, strict=True)
                                        if abs(value) > 1e-10)
                    model.addConstr(terms <= fsum(a * b for a, b in zip(gradient, vector, strict=True)) - shed)
                    cuts += 1
                    violations += 1
            if violations:
                print("Cuts", iteration, best, round(z.X, 5), violations, flush=True)
                continue
            outcome = {"buses": best, "physical_minimum_mw": z.X, "constraints_added": cuts,
                       "physical_awards_mw": {name: dict(zip(buses, vector, strict=True))
                                              for name, vector in proposals_mw.items()}}
            print("Validated across every hour:", best, round(z.X, 5), flush=True)
            proposals.append(outcome)
            output.mkdir(parents=True, exist_ok=True)
            report = {"scenario_sha256": context.scenario_fingerprint, "hours_checked_per_field": len(periods),
                      "background_scale": {name: item[0] for name, item in backgrounds.items()},
                      "proposals": proposals}
            (output / "selector.json").write_text(json.dumps(report, indent=2) + "\n")
            if len(proposals) == number:
                return
            model.addConstr(gp.quicksum(y[bus] for bus in best) <= 4)
        raise RuntimeError("The selector reached the hourly cut iteration limit")
    finally:
        screen.model.dispose()
        model.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--fields", nargs="+", default=("regional_mix", "shifted_mix", "hub_mix"))
    parser.add_argument("--number", type=int, default=3)
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--scenario-cache", type=Path)
    args = parser.parse_args()
    select(args.output, args.fields, args.number, [item.split(",") for item in args.exclude], args.scenario_cache)


if __name__ == "__main__":
    main()
