from math import fsum

import pytest

from ercot_game.batch_evaluation import BatchScoringRules
from team_strategy.contracts import NamedPlan, Plan, SiteProposal
from team_strategy.evaluation.revised_week2 import CarriedSite, physics_sites, score_awards, read_carried_bus_csv
from tools.activsg2000 import allocation, dcopf


def test_retained_storage_changes_new_award_without_cutting_prior_load():
    horizon = 24
    periods = tuple(
        ((dcopf.Bus('1', 0, True), dcopf.Bus('2', 40 if t == 12 else 0)),
         (dcopf.Generator('grid', '1', 0, 1000, 20),),
         (dcopf.Branch('line', '1', '2', 10, 100),), {})
        for t in range(horizon)
    )
    new = (NamedPlan('team07', Plan((SiteProposal('2', 100),))),)

    def solve(storage_mw):
        sites, _ = physics_sites((CarriedSite('2', 40, storage_mw, 4*storage_mw),), new, horizon)
        model = allocation._DayModel(periods, tuple(sites), range(horizon), base_mva=100, time_step_hours=1)
        class Recourse:
            def shed(self, alpha): return [model.shed(alpha)]
            def full(self, alpha):
                shed, grad = model.shed(alpha)
                return [(shed, grad, ())]
            def activate(self, _): return [horizon]
        result = allocation._allocate(sites, fsum(s.capacity_mw for s in sites), Recourse())
        assert result is not None
        assert result.alpha_by_site[sites[0].key] == 1.0
        return 100*result.alpha_by_site[sites[1].key]

    assert solve(0) == pytest.approx(20, abs=1e-4)
    assert solve(20) == pytest.approx(40, abs=1e-4)


def test_must_run_output_is_deducted_once_and_charged_each_hour():
    new = (NamedPlan('team07', Plan((SiteProposal('2', 100, 30, 20, 80), SiteProposal('2', 40, 40)))),)
    sites, mapping = physics_sites((), new, 24)
    assert len(sites) == 1 and sites[0].capacity_mw == 70
    assert sites[0].generator_mw == 0 and sites[0].storage_power_mw == 20
    rules = BatchScoringRules(rules_version='new', it_value_per_mwh=(1000,) * 24, generator_capital_cost_per_mw=2_000_000)
    result = score_awards(mapping, {sites[0].key: .5}, rules, 24)[0]
    assert result['awarded_mw'] == 90
    assert result['generator_fuel_usd'] == pytest.approx(55*24*157.5)
    assert result['site_awards'][1]['fraction'] == 1


def test_updated_net_csv_is_not_subtracted_again(tmp_path):
    path = tmp_path/'updated.csv'
    path.write_text('bus_id,load_mw,generator_mw,storage_power_mw,storage_energy_mwh,grid_load_mw\n2,15000,2250,20,80,12750\n')
    assert read_carried_bus_csv(path)[0].net_load_mw == 12750
    assert read_carried_bus_csv(path, source_load_is_gross=True)[0].net_load_mw == 12750
    path.write_text('bus_id,load_mw,generator_mw,storage_power_mw,storage_energy_mwh\n2,12750,2250,20,80\n')
    with pytest.raises(ValueError, match='12,750'):
        read_carried_bus_csv(path, source_load_is_gross=True)
