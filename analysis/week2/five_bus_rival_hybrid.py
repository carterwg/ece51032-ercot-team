"""Add on-site generation to matched rival battery bids at shared buses."""

import argparse
from dataclasses import replace
import json
from pathlib import Path

from five_bus_followup import DEFAULT_OUTPUT as FOLLOWUP_OUTPUT, check_bid, check_scenarios, report
from five_bus_rival_storage import DEFAULT_OUTPUT as BATTERY_OUTPUT
from five_bus_search import Field, OUTPUT, load_saved_field, run_batch, save_library, write_results

DEFAULT_OUTPUT = OUTPUT / "rival-hybrid-12"


def add_generation(record, category, generation, battery, our_buses):
    """Add generation at each battery site and retain all other rival bid parameters."""
    control = load_saved_field(record)
    rivals = {}
    equipped = []
    for owner, (label, plan) in control.rivals.items():
        sites = []
        for site in plan.sites:
            if site.generator_mw:
                raise ValueError(f"{owner}: expected a battery-only control")
            if site.storage_power_mw:
                if (site.bus_id not in our_buses or site.storage_power_mw != battery
                        or not 0 < generation <= site.connection_mw):
                    raise ValueError(f"{owner}: wrong site or size for hybrid equipment")
                equipped.append(site.bus_id)
                site = replace(site, generator_mw=generation)
            sites.append(site)
        rivals[owner] = (label, replace(plan, sites=tuple(sites)))
    if not equipped:
        raise ValueError("Expected at least one battery at a shared site")
    description = f"{record['description']} Add {generation} MW of generation at each battery site."
    return Field(rivals, category, description)


def hybrid_fields(prior, buses):
    our_buses = set(buses)
    variants = (
        ("direct_5015", 150, "hybrid"),
        ("direct_5179", 150, "hybrid"),
        ("dual_2011_5358", 150, "hybrid"),
        ("imitators", 60, "hybrid"),
        ("direct_5015", 300, "higher_generation"),
        ("dual_2011_5358", 300, "higher_generation"),
    )
    fields = {}
    for family, generation, category in variants:
        for battery in (100, 200):
            control = f"{family}_battery{battery}"
            fields[f"{control}_gen{generation}"] = add_generation(
                prior[control], category, generation, battery, our_buses,
            )
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    buses, raw, context = check_bid()
    prior = json.loads((BATTERY_OUTPUT / "scenario_library.json").read_text())
    fields = hybrid_fields(prior, buses)
    check_scenarios(fields, prior_runs=(FOLLOWUP_OUTPUT, BATTERY_OUTPUT))
    save_library(args.output, fields)
    run_batch(args.output, [(name, field, buses) for name, field in fields.items()],
              args.workers, use_gurobi=True)
    write_results(args.output)
    if report(args.output, fields, buses, raw, context):
        raise SystemExit("At least one rival hybrid scenario needs a valid joint result")


if __name__ == "__main__":
    main()
