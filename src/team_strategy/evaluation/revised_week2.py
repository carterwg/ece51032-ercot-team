"""Week 2 Submission 2 classroom model with retained assets and must-run generation.

Private generators are constant behind-the-meter offsets. We can therefore
eliminate their dispatch variables and score their full fuel burn directly.
All batteries still participate in the same daily network-feasibility LP.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from math import fsum, isclose, isfinite
from pathlib import Path

from ercot_game.batch_evaluation import BatchScoringRules
from ercot_game.csv_submission import TEAM_GENERATOR_COST_CURVE
from tools.activsg2000 import allocation, dcopf

from team_strategy.contracts import NamedPlan, SiteProposal


@dataclass(frozen=True)
class CarriedSite:
    bus_id: str
    net_load_mw: float
    storage_mw: float
    storage_mwh: float


@dataclass(frozen=True)
class AllocationMapping:
    team_id: str
    project: SiteProposal
    key: tuple[str, str] | None


def read_carried_bus_csv(path: Path, *, source_load_is_gross: bool = False) -> tuple[CarriedSite, ...]:
    """Load the instructor's net-demand CSV or explicitly reconstruct it from gross totals."""
    with path.open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        columns = set(reader.fieldnames or ())
        load_column = 'load_mw' if source_load_is_gross else next(
            (name for name in ('grid_load_mw', 'net_load_mw', 'load_mw') if name in columns), 'grid_load_mw'
        )
        required = {'bus_id', load_column, 'storage_power_mw', 'storage_energy_mwh'}
        if source_load_is_gross:
            required.add('generator_mw')
        if missing := required - columns:
            raise ValueError(f'{path.name} is missing columns: {sorted(missing)}')
        sites = []
        seen = set()
        for row in reader:
            bus = row['bus_id'].strip()
            net = float(row[load_column])
            if source_load_is_gross:
                net -= float(row['generator_mw'])
            power, energy = float(row['storage_power_mw']), float(row['storage_energy_mwh'])
            if not bus or bus in seen:
                raise ValueError(f'Invalid or repeated carried bus: {bus!r}')
            if not all(isfinite(v) and v >= -1e-6 for v in (net, power, energy)):
                raise ValueError(f'Invalid carried demand or storage at bus {bus}.')
            if not isclose(4 * power, energy, abs_tol=0.01):
                raise ValueError(f'Expected four-hour batteries in the carried data at bus {bus}.')
            seen.add(bus)
            sites.append(CarriedSite(bus, max(0.0, net), power, energy))
    if not isclose(fsum(s.net_load_mw for s in sites), 12750.0, abs_tol=0.1):
        raise ValueError('The carried CSV must total 12,750 MW of net demand before battery dispatch.')
    return tuple(sites)


def retained_sites_from_reconstruction(
    directory: Path,
    carried_bus_totals: tuple[CarriedSite, ...],
) -> tuple[CarriedSite, ...]:
    """Keep batteries site-specific when the inferred asset layout matches public bus totals."""
    retained: list[CarriedSite] = []
    sums: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])
    for path in sorted(directory.glob('*.csv')):
        with path.open(newline='') as stream:
            for row in csv.DictReader(stream):
                bus = row['bus_id']
                net = float(row['connection_capacity_mw']) - float(row['generator_capacity_mw'])
                power = float(row['storage_power_mw'])
                energy = float(row['storage_energy_mwh'])
                retained.append(CarriedSite(bus, net, power, energy))
                for i, value in enumerate((net, power, energy)):
                    sums[bus][i] += value
    totals = {row.bus_id: (row.net_load_mw, row.storage_mw, row.storage_mwh) for row in carried_bus_totals}
    if sums.keys() != totals.keys() or any(
        not isclose(a, b, abs_tol=0.002) for bus, values in sums.items() for a, b in zip(values, totals[bus], strict=True)
    ):
        raise ValueError('The inferred site assets do not match the revised carried bus totals.')
    return tuple(retained)


def physics_sites(
    retained: tuple[CarriedSite, ...], bidders: tuple[NamedPlan, ...], horizon: int,
) -> tuple[tuple[allocation.AllocationSite, ...], tuple[AllocationMapping, ...]]:
    """Translate gross loads and must-run generators into grid-equivalent sites.

    Each physical site has its own owner key in the recourse LP. Hence a
    battery can discharge only against demand remaining at that site after
    its generator's output, including when other sites share its bus.
    """
    sites = []
    mappings = []
    for i, prior in enumerate(retained):
        if prior.net_load_mw == 0:
            # No export and a daily exact cycle together force this battery idle.
            continue
        sites.append(allocation.AllocationSite(
            f'carried-{i}', 's1', prior.bus_id, prior.net_load_mw, (prior.net_load_mw,) * horizon,
            storage_power_mw=prior.storage_mw, storage_energy_mwh=prior.storage_mwh, fixed_full=True,
        ))
    for bid in bidders:
        for i, project in enumerate(bid.plan.sites):
            net = project.connection_mw - project.generator_mw
            if net < 0:
                raise ValueError('Private generators cannot exceed the load at their site.')
            key = None
            if net > 0:
                key = (f'{bid.team_id}-project-{i}', 's2')
                sites.append(allocation.AllocationSite(
                    *key, project.bus_id, net, (net,) * horizon, storage_power_mw=project.storage_power_mw,
                    storage_energy_mwh=project.storage_energy_mwh,
                ))
            mappings.append(AllocationMapping(bid.team_id, project, key))
    return tuple(sites), tuple(mappings)


def score_awards(
    mappings: tuple[AllocationMapping, ...],
    alphas: dict[tuple[str, str], float],
    rules: BatchScoringRules,
    horizon: int,
) -> list[dict]:
    """Score only the new awards using full-hours generator fuel and Week 2 pricing."""
    it_value_per_mw = fsum(rules.weight_for(t) * rules.it_value_per_mwh[t] for t in range(horizon))
    full_output_fuel_rate = fsum(fraction * cost for fraction, cost in TEAM_GENERATOR_COST_CURVE)
    fuel_per_mw = full_output_fuel_rate * fsum(rules.weight_for(t) for t in range(horizon))
    rows: dict[str, dict] = {}
    for team, project, key in ((m.team_id, m.project, m.key) for m in mappings):
        fraction = 1.0 if key is None else alphas[key]
        row = rows.setdefault(team, dict(team_id=team, site_awards=[], awarded_mw=0.0, score_usd=0.0,
                                         generator_fuel_usd=0.0, battery_capital_usd=0.0))
        load, gen = project.connection_mw * fraction, project.generator_mw * fraction
        power, energy = project.storage_power_mw * fraction, project.storage_energy_mwh * fraction
        fuel = gen * fuel_per_mw
        battery_capital = power * rules.storage_capital_cost_per_mw + energy * rules.storage_capital_cost_per_mwh
        site_capital = (load * rules.site_cost_per_mw if rules.site_cost_per_mw else rules.site_cost_per_site)
        row['score_usd'] += load * it_value_per_mw - site_capital - gen * rules.generator_capital_cost_per_mw - fuel - battery_capital
        row['awarded_mw'] += load
        row['generator_fuel_usd'] += fuel
        row['battery_capital_usd'] += battery_capital
        row['site_awards'].append({'bus': project.bus_id, 'load_mw': load, 'generation_mw': gen,
                                   'battery_mw': power, 'battery_mwh': energy, 'fraction': fraction})
    ranked = sorted(rows.values(), key=lambda row: (-row['score_usd'], row['team_id']))
    for rank, row in enumerate(ranked, 1):
        row['rank'] = rank
    return ranked


def reserve_cuts(artifact_dir: Path, sites: tuple[allocation.AllocationSite, ...], horizon: int) -> list:
    """Valid cuts from generation reserve and the storage discharge energy of each interval."""
    artifact = dcopf.load_prepared_artifact(artifact_dir)
    reserves = []
    for period in range(horizon):
        buses, generators, _, fixed = dcopf.prepared_period_inputs(artifact_dir, artifact, period_index=period)
        reserves.append(fsum(g.p_max_mw for g in generators) + fsum(fixed.values()) - fsum(b.demand_mw for b in buses))
    cuts = []
    for day in range(0, horizon, 24):
        for start in range(day, day + 24):
            for stop in range(start + 1, day + 25):
                hours = stop - start
                energy_fraction = (0 if start == day and stop == day+24
                                   else .5 if start == day or stop == day+24 else 1)
                gradient = [max(0.0, site.capacity_mw - min(
                    site.storage_power_mw, site.storage_energy_mwh * energy_fraction / hours)) for site in sites]
                rhs = fsum(reserves[start:stop])/hours
                if fsum(gradient) > rhs:
                    cuts.append((gradient, rhs))
    return cuts
