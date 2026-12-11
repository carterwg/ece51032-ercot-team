"""Prioritize five-site swaps with the native allocator on the peak day."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import chain
import json
from pathlib import Path

from five_bus_search import OUTPUT, adaptive_fields, layout_key, load_saved_field, sort_buses
from joint_competition import RELEASE, load_context
from team_strategy.contracts import RoundKey, SiteProposal
from tools.activsg2000.allocation import AllocationSite, _allocate, _Day, allocate_sites

PERIODS = tuple(range(96, 120))


def allocation_sites(layout, field):
    rival_plans = ((owner, plan.sites) for owner, (_, plan) in sorted(field.rivals.items()))
    own = tuple(SiteProposal(bus, 300, 0, 0, 0) for bus in sort_buses(layout))
    sites = []
    for owner, proposals in chain((("our-team", own),), rival_plans):
        for index, site in enumerate(proposals, 1):
            sites.append(AllocationSite(owner, f"w2-s1-{index:04d}", site.bus_id, site.connection_mw,
                                        (site.connection_mw,) * len(PERIODS), site.generator_mw,
                                        site.storage_power_mw, site.storage_energy_mwh))
    return sites


def preview(sites, allocation):
    if allocation is None:
        raise RuntimeError("The peak-day allocator returned no result")
    by_bus = {site.bus_id: site.capacity_mw * allocation.alpha_by_site[site.key]
              for site in sites if site.team_id == "our-team"}
    return {"award_by_bus_mw": by_bus, "peak_day_mw": sum(by_bus.values()),
            "max_class_mw": allocation.max_total_capacity_mw, "periods": list(PERIODS)}


def triage(layout, field):
    """Return a peak-day preview, which never certifies the 120-hour target."""
    context = load_context(release_file=RELEASE, round=RoundKey(2, 1), team_id="our-team")
    sites = allocation_sites(layout, field)
    allocation = allocate_sites(context.scenario_dir, sites, period_indices=PERIODS, solver_backend="gurobi",
                                screened_hours=4)
    return preview(sites, allocation)


class CandidateDay:
    """Give the native allocator a view of only the five selected sites."""

    def __init__(self, day, active, size):
        self.day = day
        self.active = active
        self.size = size

    def expand(self, alphas):
        # Inactive bids inject, consume, and contribute exactly zero.
        full = [0.0] * self.size
        for index, alpha in zip(self.active, alphas, strict=True):
            full[index] = alpha
        return full

    def shed(self, alphas):
        shed, gradient = self.day.shed(self.expand(alphas))
        return [(shed, [gradient[i] for i in self.active])]

    def full(self, alphas):
        shed, gradient, hours = self.day.full(self.expand(alphas))
        return [(shed, [gradient[i] for i in self.active], hours)]

    def activate(self, hours_by_day):
        (hours,) = hours_by_day
        return [self.day.activate(hours)]


def triage_fixed_field(name, field, layouts, destination):
    """Reuse the peak-day LP for a fixed rival field across multiple layouts."""
    context = load_context(release_file=RELEASE, round=RoundKey(2, 1), team_id="our-team")
    buses = sort_buses({bus for layout in layouts for bus in layout})
    sites = allocation_sites(buses, field)
    day = _Day(str(context.scenario_dir), sites, PERIODS, range(len(PERIODS)), 1.0, "gurobi", 1, 4)
    rivals = tuple(range(len(buses), len(sites)))
    for layout in layouts:
        active = tuple(buses.index(bus) for bus in sort_buses(layout)) + rivals
        active_sites = [sites[i] for i in active]
        try:
            result = preview(active_sites, _allocate(active_sites, sum(site.capacity_mw for site in active_sites),
                                                     CandidateDay(day, active, len(sites))))
        except Exception as exc:
            result = {"error": str(exc)}
        write_preview(destination, name, layout_key(layout), result)


def write_preview(destination, name, layout, result):
    key = "peak_day_mw" if "peak_day_mw" in result else "error"
    print(name, layout, key, result[key], flush=True)
    path = destination / f"{name}__{layout}.json"
    path.write_text(json.dumps(result, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", type=Path, default=OUTPUT)
    parser.add_argument("--name", required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--layout", action="append", required=True)
    parser.add_argument("--fields", nargs="+", default=[])
    parser.add_argument("--own-direct-battery", action="store_true",
                        help="Preview single-bus rival battery challenges for every site in each layout.")
    parser.add_argument("--reuse-day", action="store_true",
                        help="Reuse the native peak-day network model for each fixed field.")
    args = parser.parse_args()
    layouts = [tuple(raw.split(",")) for raw in args.layout]
    if any(len(layout) != 5 or len(set(layout)) != 5 for layout in layouts):
        parser.error("Each layout must have five distinct buses")
    if not args.fields and not args.own_direct_battery:
        parser.error("Specify saved fields or direct battery challenges")
    if args.reuse_day and args.own_direct_battery:
        parser.error("Day reuse requires a common rival field for all layouts")
    stored = json.loads((args.campaign / "scenario_library.json").read_text())
    fields = {name: load_saved_field(stored[name]) for name in args.fields}
    destination = args.campaign / "triage" / args.name
    destination.mkdir(parents=True, exist_ok=True)
    if args.reuse_day:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            tasks = [pool.submit(triage_fixed_field, name, field, layouts, destination)
                     for name, field in fields.items()]
            for task in as_completed(tasks):
                task.result()
        return
    work = [(buses, name, field) for buses in layouts for name, field in fields.items()]
    if args.own_direct_battery:
        for buses in layouts:
            work.extend((buses, name, field) for name, field in adaptive_fields(buses).items()
                        if "_single_" in name and name.endswith("_battery5"))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = {pool.submit(triage, buses, field): (name, layout_key(buses))
                for buses, name, field in work}
        for job in as_completed(jobs):
            name, layout = jobs[job]
            try:
                result = job.result()
            except Exception as exc:
                result = {"error": str(exc)}
            write_preview(destination, name, layout, result)


if __name__ == "__main__":
    main()
