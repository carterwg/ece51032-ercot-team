"""Test small and large batteries installed by rivals sharing our selected buses."""

import argparse
from dataclasses import replace
import json
from pathlib import Path

from ercot_game.csv_submission import STORAGE_DURATION_HOURS
from five_bus_followup import (
    check_bid,
    check_scenarios,
    report,
)
from five_bus_search import (
    ARCHIVE,
    Field,
    OUTPUT,
    load_saved_field,
    run_batch,
    save_library,
    write_results,
)

DEFAULT_OUTPUT = OUTPUT / "rival-storage-14"
PRIOR_ARCHIVE = ARCHIVE / "followup-15"


def add_storage(record, category, targets, power, our_buses):
    """Start with a grid-only field and equip one shared site per overlapping rival."""
    baseline = load_saved_field(record)
    rivals = {}
    equipped = set()
    for owner, (label, plan) in baseline.rivals.items():
        shared_buses = our_buses.intersection(site.bus_id for site in plan.sites)
        target = targets.get(owner)
        if bool(shared_buses) != (target is not None) or (target and target not in shared_buses):
            raise ValueError(f"{owner}: storage assignment must be on a shared bus")
        if any(site.generator_mw or site.storage_power_mw or site.storage_energy_mwh for site in plan.sites):
            raise ValueError(f"{owner}: expected an archived grid-only control")
        sites = []
        for site in plan.sites:
            if site.bus_id == target:
                site = replace(site, storage_power_mw=power,
                               storage_energy_mwh=power * STORAGE_DURATION_HOURS)
                equipped.add(owner)
            sites.append(site)
        rivals[owner] = (label, replace(plan, sites=tuple(sites)))
    if equipped != targets.keys():
        raise ValueError("Storage assignment included a missing rival")
    locations = " and ".join(targets.values())
    storage = f"{power} MW / {power * STORAGE_DURATION_HOURS:g} MWh per battery"
    description = f"{record['description']} Add {storage} at {locations}. Other sites stay grid-only."
    return Field(rivals, category, description)


def storage_fields(prior, buses):
    our_buses = set(buses)
    direct = {bus: (f"joint_{bus}_grid", {"rival-01": bus}) for bus in buses}
    dual = ("dual_2011_5358", {"rival-01": "2011", "rival-02": "5358"})
    imitators = ("two_distributed_imitators", {"rival-01": "5015", "rival-02": "8155"})
    fields = {}
    small_cases = [(f"direct_{bus}", direct[bus]) for bus in buses] + [("imitators", imitators)]
    for label, (baseline, targets) in small_cases:
        fields[f"{label}_battery5"] = add_storage(prior[baseline], "overlap_only", targets, 5, our_buses)
    # Include the tightest prior class field, a second direct bid, and two patterns
    # with multiple equipped rivals. Each 100/200 MW pair shares a grid-only control.
    large_cases = (("direct_5015", direct["5015"]), ("direct_5179", direct["5179"]),
                   ("dual_2011_5358", dual), ("imitators", imitators))
    for label, (baseline, targets) in large_cases:
        for power in (100, 200):
            fields[f"{label}_battery{power}"] = add_storage(prior[baseline], "large_battery", targets, power, our_buses)
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    buses, raw, context = check_bid()
    prior = json.loads((PRIOR_ARCHIVE / "scenario_library.json").read_text())
    fields = storage_fields(prior, buses)
    check_scenarios(fields, prior_runs=(PRIOR_ARCHIVE,))
    save_library(args.output, fields)
    run_batch(args.output, [(name, field, buses) for name, field in fields.items()],
              args.workers, use_gurobi=True)
    write_results(args.output)
    if report(args.output, fields, buses, raw, context):
        raise SystemExit("At least one rival storage scenario needs a valid joint result")


if __name__ == "__main__":
    main()
