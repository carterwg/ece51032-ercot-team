"""Quantify when branch b02389 becomes unavoidable in the Week 2 DC model."""

from collections import Counter
from math import fsum

import line_siting as study
from tools.activsg2000 import dcopf

BRANCH = "b02389"
RATING = 198
OUR_BUSES = ("2011", "6254", "6141", "1081")
OUR_FULL = Counter({bus: 375 for bus in OUR_BUSES})
PERIOD = 109


class FlowProbe:
    def __init__(self, inputs):
        buses, generators, branches, injections = inputs
        self.network = dcopf.GurobiReusableDCOPFModel(
            buses=buses, generators=generators, branches=branches, base_mva=100
        )
        self.model = self.network._model
        self.injections = injections
        self.buses = buses
        self.row = self.model.getConstrByName(f"line-lower:{BRANCH}")
        self.forward_flow = -self.model.getRow(self.row)
        self.model.Params.Method = 1
        self.model.Params.FeasibilityTol = 1e-7

    def min_flow(self, loads, *, inputs=None):
        buses, injections = (self.buses, self.injections) if inputs is None else (inputs[0], inputs[3])
        demands = {bus.bus_id: bus.demand_mw + loads[bus.bus_id] for bus in buses}
        self.row.RHS = -100_000
        self.network._set_rhs(None, injections, demands)
        self.model.setObjective(self.forward_flow, self.network._gp.GRB.MINIMIZE)
        try:
            self.network._optimize()
            return self.model.ObjVal
        except dcopf.DCOPFInfeasible:
            return None
        finally:
            self.row.RHS = -RATING

    def dispatch_flow(self, loads, inputs):
        buses, _, _, injections = inputs
        demands = {bus.bus_id: bus.demand_mw + loads[bus.bus_id] for bus in buses}
        return -self.network.solve(None, injections, demand_mw_by_bus=demands).flow_mw_by_branch[BRANCH]


def interpolate(start, end, share):
    return Counter({bus: start[bus] + (end[bus] - start[bus]) * share
                    for bus in start.keys() | end.keys()})


def feasible(flow):
    return flow is not None and flow <= RATING + 1e-7


def transition(model, start, end):
    """Return the largest feasible share of the endpoint load pattern."""
    if not feasible(model.min_flow(start)):
        raise ValueError("Transition requires a feasible starting pattern")
    if feasible(model.min_flow(end)):
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(32):
        middle = (low + high) / 2
        if feasible(model.min_flow(interpolate(start, end, middle))):
            low = middle
        else:
            high = middle
    return low


def main():
    _, inputs = study.setup()
    model = FlowProbe(inputs[PERIOD])
    models = {"native_only": Counter()}
    models.update({field: study.background(field) for field in study.TOPOLOGIES})
    evidence = {}
    for field, rival in models.items():
        flow_by_hour = [model.dispatch_flow(rival, hour) for hour in inputs]
        flows_with_full = [model.min_flow(rival + OUR_FULL, inputs=hour) for hour in inputs]
        threshold = 3000 * transition(model, rival, rival + Counter({bus: 750 for bus in OUR_BUSES}))
        local = {}
        for bus in ("7077", "7078"):
            cap = 4000 * transition(model, rival, rival + Counter({bus: 4000}))
            local[bus] = {"added_mw_at_feasibility_limit": cap,
                          "minimum_forward_flow_with_one_extra_mw": model.min_flow(rival + Counter({bus: cap + 1}))}
        evidence[field] = {
            "rival_load_mw": fsum(rival.values()),
            "economic_flow_rival_only_at_peak_mw": flow_by_hour[PERIOD],
            "economic_dispatch_hours_at_forward_rating": sum(flow >= RATING - .0001 for flow in flow_by_hour),
            "min_flow_peak_rival_only_mw": model.min_flow(rival),
            "min_flow_peak_full_our_bid_mw": flows_with_full[PERIOD],
            "hours_full_bid_requires_flow_above_rating": sum(
                flow is not None and flow > RATING + .0001 for flow in flows_with_full
            ),
            "hours_full_bid_infeasible_with_branch_relaxed": sum(flow is None for flow in flows_with_full),
            "our_peak_threshold_mw": threshold,
            "single_bus_addition_at_peak": local,
            "rival_load_by_bus_mw": dict(sorted(rival.items())),
        }
        print(field, evidence[field], flush=True)

    start = models["regional_mix"] + OUR_FULL
    transitions = []
    for field in ("shifted_mix", "hub_mix"):
        end = models[field] + OUR_FULL
        moved = 0.5 * fsum(abs(end[bus] - start[bus]) for bus in start.keys() | end.keys())
        share = transition(model, start, end)
        transitions.append({
            "toward_field": field,
            "share_at_limit": share,
            "total_reallocation_at_limit_mw": moved * share,
            "total_endpoint_reallocation_mw": moved,
            "rival_changes_mw_at_limit": {bus: round((end[bus] - start[bus]) * share, 4)
                    for bus in sorted(end.keys() | start.keys()) if end[bus] != start[bus]},
        })
    mitigation = []
    for field in ("shifted_mix", "hub_mix"):
        end = models[field] + OUR_FULL
        source = models[field]
        for from_bus in sorted(source):
            for to_bus in ("2011", "7209", "5204", "6062", "8057", "8112"):
                if to_bus == from_bus:
                    continue
                shifted = end.copy()
                shifted[from_bus] -= source[from_bus]
                shifted[to_bus] += source[from_bus]
                if feasible(model.min_flow(shifted)):
                    share = transition(model, shifted, end)
                    amount = source[from_bus] * (1 - share)
                    mitigation.append({"field": field, "from_bus": from_bus, "to_bus": to_bus,
                                       "rival_mw_to_move": round(amount, 6)})
    for row in transitions:
        print("transition", row, flush=True)
    mitigation.sort(key=lambda row: (row["field"], row["rival_mw_to_move"]))
    for row in mitigation[:20]:
        print("mitigation", row, flush=True)
    own_mitigations = {}
    for field in ("shifted_mix", "hub_mix"):
        full = models[field] + OUR_FULL
        relief = full.copy()
        relief["6254"] -= 375
        relief["2011"] += 375
        possible = feasible(model.min_flow(relief))
        if field == "shifted_mix" and possible:
            threshold = 375 * (1 - transition(model, relief, full))
            test = full.copy()
            test["6254"] -= 50
            test["2011"] += 50
            test_flows = [model.min_flow(test, inputs=hour) for hour in inputs]
            own_mitigations[field] = {
                "minimum_mw_to_shift_from_6254_to_2011_at_peak": threshold,
                "tested_mw_shift": 50,
                "tested_bids_mw": {"2011": 425, "6254": 325, "6141": 375, "1081": 375},
                "feasible_hours_at_full_class_request": sum(feasible(flow) for flow in test_flows),
                "maximum_hourly_minimum_forward_flow_mw": max(flow for flow in test_flows if flow is not None),
            }
        else:
            own_mitigations[field] = {"moving_all_375_mw_from_6254_to_2011_restores_feasibility": possible}
    output = study.OUT / "b02389_thresholds.json"
    study.joint.save_json(output, {
        "branch": BRANCH, "from_bus_in_congested_direction": "7077", "to_bus": "7078",
        "rating_mw": RATING, "peak_period": PERIOD,
        "our_sites_mw": OUR_FULL, "fields": evidence, "rival_transitions_at_full_class": transitions,
        "single_rival_load_transfers_at_full_class": mitigation,
        "own_mitigations": own_mitigations,
    })


if __name__ == "__main__":
    main()
