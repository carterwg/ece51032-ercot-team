"""Process-isolated jobs, with reproducible on-disk records."""
import hashlib
import json
import os
from dataclasses import asdict
from pathlib import Path
from time import monotonic

import numpy as np

from .dispatch import FieldDispatch, FullAwardInfeasible, rules
from .inputs import ARTIFACT, HOURS, OUT, TEAM, layout_key, rival_files, write_bid


def save_json(path, object_):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(object_, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def save_npz(path, **arrays):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp.npz")
    np.savez_compressed(tmp, **arrays)
    tmp.replace(path)


def key(layout):
    return hashlib.sha256(repr(layout_key(layout)).encode()).hexdigest()[:14]


def vector(layout, buses):
    by_bus = dict(layout)
    return np.array([by_bus.get(b, 0) for b in buses], dtype=float)


def field_hash(path):
    return hashlib.sha256(b"".join(f.read_bytes() for f in rival_files(path))).hexdigest()


def screen(job):
    name, path, layout, buses = job
    trace = OUT / "screen" / f"{name}-{key(layout)}.json"
    signature = field_hash(path)
    if trace.exists():
        cached = json.loads(trace.read_text())
        if cached["field_sha256"] == signature:
            return cached
    start = monotonic()
    m = vector(layout, buses)
    try:
        with FieldDispatch(path, buses) as dispatch:
            lm = dispatch.solve(m)
        bill = float(np.asarray(rules().period_weight_hours) @ lm @ m)
        result = dict(status="full", bill_usd=bill)
        save_npz(trace.with_suffix(".npz"), buses=buses, raw_order_prices=lm)
    except FullAwardInfeasible as exc:
        result = dict(status="infeasible", proof=str(exc), day=exc.day + 1)
    result.update(field=name, field_sha256=signature, layout=layout, runtime_s=monotonic()-start)
    save_json(trace, result)
    return result


def sensitivities(job):
    name, path, layout, buses, columns = job
    cache = OUT / "sensitivities" / f"{name}-{key(layout)}.npz"
    if cache.exists():
        with np.load(cache) as array:
            if (tuple(array["buses"]) == tuple(buses) and tuple(array["columns"]) == tuple(columns)
                    and str(array["field_sha256"]) == field_hash(path)):
                return str(cache)
    start = monotonic()
    m = vector(layout, buses)
    gamma = np.zeros((HOURS, len(buses), len(columns)))
    steps = np.zeros(len(columns))
    with FieldDispatch(path, buses) as dispatch:
        prices = dispatch.solve(m)
        for j, i in enumerate(columns):
            for step in (100, 50, 25, 10):
                perturbed = m.copy()
                perturbed[i] += step
                try:
                    plus = dispatch.solve(perturbed)
                except FullAwardInfeasible:
                    continue
                gamma[:, :, j] = (plus - prices) / step
                steps[j] = step
                break
            if not steps[j]:
                print(f"missing derivative {name} {buses[i]}: all positive steps infeasible", flush=True)
    save_npz(cache, buses=buses, columns=columns, prices=prices, gamma=gamma, steps=steps,
             layout_mw=m, field_sha256=field_hash(path))
    print(f"sensitivities {name} {key(layout)} {len(columns)} columns in {monotonic()-start:.1f}s "
          f"(step min/max {steps.min() if len(steps) else 0:g}/{steps.max() if len(steps) else 0:g})", flush=True)
    return str(cache)


def official(job):
    name, path, layout, buses = job
    from ercot_game.batch_evaluation import evaluate_csv_batch
    trace = OUT / "exact" / key(layout) / f"{name}.json"
    signature = field_hash(path)
    if trace.exists():
        cached = json.loads(trace.read_text())
        if cached["field_sha256"] == signature:
            return cached
    bid = OUT / "bids" / key(layout) / "team07_week3_sub1.csv"
    # Parent prewrites this file before launching concurrent jobs.
    if not bid.exists():
        raise FileNotFoundError(bid)
    start = monotonic()
    batch = evaluate_csv_batch(
        [bid, *rival_files(path)], artifact_dir=ARTIFACT, horizon=HOURS, rules=rules(),
        submission_number=1, energy_cost_enabled=True, storage_solver_backend="gurobi",
        storage_solver_threads=1,
    )
    if (len(batch.team_scores) != 10 or batch.rejected_submissions or batch.dispatch is None
            or batch.competition_scope not in {"joint", "joint_projection"}
            or not all(s.feasible for s in batch.team_scores)):
        raise RuntimeError(f"{name} {layout}: {batch.competition_scope}, {batch.failure_reason}, "
                           f"rejected={batch.rejected_submissions}")
    our = next(s for s in batch.team_scores if s.team_id == TEAM)
    rival = max((s for s in batch.team_scores if s.team_id != TEAM), key=lambda s: s.score)
    top = batch.team_scores[0]
    proj = batch.projection_diagnostics
    fractions = proj.site_fraction_by_team if proj else {}
    our_alpha = min(fractions.get(TEAM, {}).values(), default=1.0)
    class_alpha = min((a for v in fractions.values() for a in v.values()), default=1.0)
    bought = our.served_load_mwh / 8760
    result = dict(field=name, field_sha256=signature, layout=layout, scope=batch.competition_scope,
                  bill_usd=our.energy_cost, score_usd=our.score, rank=our.rank,
                  class_award_mw=sum(s.served_load_mwh for s in batch.team_scores)/8760,
                  award_mw=bought, alpha=our_alpha, class_alpha=class_alpha,
                  top_rival=rival.team_id, top_rival_score_usd=rival.score,
                  margin_to_rival_usd=our.score-rival.score, gap_to_top_usd=max(0., top.score-our.score),
                  runtime_s=monotonic()-start, teams=[asdict(s) for s in batch.team_scores])
    if batch.competition_scope == "joint":
        periods = sorted(batch.dispatch.periods, key=lambda p: p.period_index)
        prices = np.array([[p.dcopf.balance_dual_by_bus[b] for b in buses] for p in periods])
        prices = np.clip(prices, 0, rules().energy_price_cap_per_mwh)
        bill = np.asarray(rules().period_weight_hours) @ prices @ vector(layout, buses)
        if abs(bill-our.energy_cost) > 10:
            raise RuntimeError(f"{name} {layout}: $10+ LMP bill mismatch {bill-our.energy_cost:,.0f}")
        save_npz(trace.with_suffix(".npz"), prices=prices, buses=buses)
    save_json(trace, result)
    return result
