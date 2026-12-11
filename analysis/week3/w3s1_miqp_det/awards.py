"""Frozen rival allocations, reconstructed with the evaluator's exact scaling."""
from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict, dataclass, replace
import hashlib
import inspect
import json
from pathlib import Path
from time import monotonic

import gurobipy as gp
import numpy as np

from ercot_game import batch_evaluation as batch
from tools.activsg2000 import dcopf
from tools.activsg2000.plan_adapter import _student_generators, normalize_plan_for_adapter

from ..w3s1_miqp import jobs
from ..w3s1_miqp.dispatch import FieldDispatch, rules
from ..w3s1_miqp.inputs import A, ARTIFACT, B, HOURS, OUT, TEAM, TOTAL, layout_key, read_csv, rival_files
from .fast_dispatch import warm_course

AWARDS = OUT / "rival_awards"
RIVALS = AWARDS / "fields_awarded"
DET = OUT / "deterministic"
SCALE = ("connection_capacity_mw", "generator_capacity_mw", "storage_power_mw", "storage_energy_mwh")


@dataclass(frozen=True)
class AwardedField:
    original: Path
    source: Path

    @property
    def name(self):
        return self.original.name


def audit(path):
    return json.loads((path.source / "awards.json").read_text())


def signature(path):
    if not isinstance(path, AwardedField):
        return jobs.field_hash(path)
    payload = json.dumps(audit(path)["fractions"], sort_keys=True).encode()
    return hashlib.sha256(b"course _scaled_plan v1\n" + jobs.field_hash(path.original).encode() + payload).hexdigest()


def load(path):
    return batch.collect_csv_submissions(
        path, horizon=HOURS, default_generator_cost_per_mwh=rules().default_generator_cost_per_mwh,
        max_generator_to_connection_ratio=rules().max_generator_to_connection_ratio,
        max_team_connection_capacity_mw=TOTAL,
    )


def settings(source):
    doc = audit(source)
    if doc.get("scope") not in ("joint","joint_projection") or set(doc["scores"]) != (
            {TEAM} | {f"rival-{k:02d}" for k in range(1,10)}):
        raise ValueError(f"{source.name}: extraction is not a complete joint course result")
    if abs(doc["scores"][TEAM]["served_mw"] - TOTAL) > .01:
        raise ValueError(f"{source.name}: extraction did not keep our full award")
    deltas, changed_sites = [], 0
    original = rival_files(source.original)
    awarded = rival_files(source.source)
    assert [x.name for x in original] == [x.name for x in awarded]
    for original_file, awarded_file in zip(original,awarded,strict=True):
        old = read_csv(original_file)
        new = {(r["team_id"],r["site_id"]):r for r in read_csv(awarded_file)}
        team_mw = 0.
        for row in old:
            team, site = row["team_id"], row["site_id"]
            provided = new.pop((team,site))
            alpha = float(doc["fractions"].get(team,{}).get(site,1.0))
            if not 0 <= alpha <= 1.00000001:
                raise ValueError(f"{source.name}: invalid award fraction {alpha} at {team}/{site}")
            if abs(alpha - float(provided["awarded_fraction"])) > 1e-10:
                raise ValueError(f"{source.name}: inconsistent award fraction at {team}/{site}")
            cap = alpha * float(row[SCALE[0]])
            if abs(cap - float(provided[SCALE[0]])) > 1.1e-6:
                raise ValueError(f"{source.name}: inconsistent awarded connection at {team}/{site}")
            team_mw += cap
            differences = [k for k in SCALE[1:] if abs(float(row[k])*alpha - float(provided[k])) > 1e-6]
            if differences:
                changed_sites += 1
                deltas.append(dict(team=team,site=site,equipment=differences))
        if new or abs(team_mw-doc["scores"][team]["served_mw"]) > .01:
            raise ValueError(f"{source.name}: awarded CSV does not reconcile with {team}'s course total")
    return dict(our_bid=doc["our_bid"], course_scope=doc["scope"],
                course_bill_usd=doc["scores"][TEAM]["energy_cost"],
                course_rank=doc["scores"][TEAM]["rank"], class_award_mw=sum(s["served_mw"] for s in doc["scores"].values()),
                equipment_reconciled_sites=changed_sites, equipment_details=deltas,
                source=str((source.source / "awards.json").relative_to(OUT)))


def plans(path):
    original = path.original if isinstance(path,AwardedField) else path
    rival_files(original)
    collection = load(original)
    if collection.rejected or len(collection.accepted) != 9:
        raise ValueError(f"{path.name}: invalid original rivals: {collection.rejected}")
    frac = audit(path)["fractions"] if isinstance(path,AwardedField) else {}
    return tuple(batch._scaled_plan(r.submission.plan, frac.get(r.team_id, {}))
                 for r in sorted(collection.accepted,key=lambda x:x.team_id))


class AwardedDispatch(FieldDispatch):
    """Same reusable solver, with rival RHS and equipment scaled by course alpha."""

    def __init__(self, path, buses):
        if "fractions" in inspect.signature(FieldDispatch.__init__).parameters:
            super().__init__(path.original,buses,fractions=audit(path)["fractions"])
            return
        self.buses = buses
        self.certificates = False
        self.phase1_first = False
        self.loads, self.assets, self.gen = {}, [], []
        for raw in plans(path):
            plan = normalize_plan_for_adapter(raw,horizon=HOURS)
            connections = {c.connection_id:c for c in plan.connections}
            load = Counter()
            for c in plan.connections:
                if c.profile and any(abs(v-1) > 1e-12 for v in c.profile):
                    raise ValueError("expected flat awarded site CSV loads")
                load[c.bus_id] += c.capacity_mw
            self.loads[plan.team_id] = load
            self.gen.extend(_student_generators(sorted(plan.generators,key=lambda g:g.generator_id),
                                                connections,load,id_prefix=(plan.team_id,)))
            for s in plan.storages:
                self.assets.append(dcopf.StorageDispatchAsset(
                    storage_id=f"{plan.team_id}:{s.storage_id}",team_id=plan.team_id,
                    bus_id=connections[s.connection_id].bus_id,power_mw=s.power_mw,energy_mwh=s.energy_mwh,
                    initial_soc_mwh=s.energy_mwh/2))
        self.demand = sum(self.loads.values(),Counter())
        self.days = {}
        self.env = gp.Env(empty=True)
        self.env.setParam("OutputFlag",0)
        self.env.start()


def frozen_exact(item, *, numerical=None, write_cache=True):
    name, path, layout, buses = item
    start = monotonic()
    address = DET / "exact" / jobs.key(layout) / f"{name}.json"
    own = load(DET / "bids" / jobs.key(layout))
    if own.rejected or len(own.accepted) != 1 or own.accepted[0].team_id != TEAM:
        raise ValueError(f"{name}: invalid Team 07 bid: {own.rejected}")
    expanded = batch._expand_plans_for_horizon((*plans(path),own.accepted[0].submission.plan),HOURS)
    periods = tuple(range(HOURS))
    field_sha = signature(path)
    if numerical is None:
        ref = A if audit(path)["our_bid"] == "A" else B
        numerical = "reference" if layout_key(layout) == layout_key(ref) else "warm"
    try:
        with warm_course(field_sha,buses) if numerical == "warm" else nullcontext():
            dispatch = batch._dispatch_plans(
                ARTIFACT,expanded,periods,source_period_indices=periods,time_step_hours=rules().time_step_hours,
                storage_boundary_mode="daily_exact_cycle",storage_solver="monolithic",storage_solver_backend="gurobi",
                storage_solver_threads=1,storage_wall_time_limit_seconds=180,
            )
    except batch.DCOPFInfeasible as exc:
        result = dict(scope="a1_infeasible",proof=str(exc))
    except batch.DCOPFUnresolved:
        if numerical == "reference":
            return frozen_exact(item,numerical="warm",write_cache=write_cache)
        raise
    else:
        scores = [batch._score_team(plan,dispatch,rules(),submission_number=1,energy_cost_enabled=True)
                  for plan in expanded]
        ordered = [replace(s,rank=i) for i,s in enumerate(sorted(scores,key=lambda s:(-s.score,s.team_id)),1)]
        own = next(s for s in ordered if s.team_id == TEAM)
        rival = next(s for s in ordered if s.team_id != TEAM)
        lmp = np.clip(np.array([[p.dcopf.balance_dual_by_bus[b] for b in buses]
                                for p in sorted(dispatch.periods,key=lambda p:p.period_index)]),0,
                      rules().energy_price_cap_per_mwh)
        expected = float(np.asarray(rules().period_weight_hours)@lmp@jobs.vector(layout,buses))
        if abs(expected-own.energy_cost) > 10:
            raise ValueError(f"{name}: scorer and LMP bill differ by ${expected-own.energy_cost:,.0f}")
        if write_cache:
            jobs.save_npz(address.with_suffix(".npz"),prices=lmp,buses=buses)
        result = dict(scope="frozen_joint",bill_usd=own.energy_cost,score_usd=own.score,rank=own.rank,
                      class_award_mw=sum(s.served_load_mwh for s in ordered)/8760,award_mw=own.served_load_mwh/8760,
                      alpha=1.0,top_rival=rival.team_id,top_rival_score_usd=rival.score,
                      margin_to_rival_usd=own.score-rival.score,gap_to_top_usd=ordered[0].score-own.score,
                      teams=[asdict(s) for s in ordered])
    result.update(field=name,field_sha256=field_sha,layout=layout,runtime_s=monotonic()-start,numerical=numerical)
    if write_cache:
        jobs.save_json(address,result)
    return result
