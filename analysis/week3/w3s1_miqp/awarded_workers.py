"""Fixed-rival-award dispatch, finite differences, and course scoring."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from shutil import copyfile
from time import monotonic

import numpy as np

from ercot_game.batch_evaluation import (
    _dispatch_plans, _score_team, _scaled_plan, collect_csv_submissions,
)
from tools.activsg2000.dcopf import DCOPFInfeasible, DCOPFUnresolved

from .dispatch import FieldDispatch, FullAwardInfeasible, rules
from .inputs import A, ARTIFACT, B, BRUTE, HEADER, HEAD, HOURS, OUT, TEAM, TOTAL, read_csv, rival_files
from .jobs import field_hash, key, save_json, save_npz, vector

STUDY = OUT / "awarded_study"
EXTRACT = OUT / "rival_awards"
REPLAY_COPIER = ("L3-1014", "L3-1015", "L3-1107")
VALIDATION_TOL = .01


def snapshot(name, original):
    """Return exact frozen fractions and the appropriate observed control bill."""
    original = Path(original)
    if name.startswith(REPLAY_COPIER):
        sources = ((HEAD/"results.csv", "anchor-5358-750", "B"),
                   (BRUTE/"results.csv", "anchor-5358-750", "B"))
        for path, candidate, bid in sources:
            for row in read_csv(path):
                if (row["field_id"] == name and row["candidate_id"] == candidate and row["status"] == "ok"
                        and row["modifier"] == "E0" and float(row["class_award_mw"]) >= 14999.99):
                    return dict(fractions={}, original=original, source=path, control=bid,
                                bill=float(row["our_energy_cost"]), team_capacities={}, original_full=True)
        # The previous study independently course-scored B on these untouched fields.
        path = OUT/"exact"/key(B)/f"{name}.json"
        row = json.loads(path.read_text())
        if row["scope"] != "joint" or row["field_sha256"] != field_hash(original):
            raise ValueError("copier control does not match the original fixed field")
        return dict(fractions={}, original=original, source=path, control="B",
                    bill=row["bill_usd"], team_capacities={}, original_full=True)
    folder = EXTRACT / "fields_awarded" / name
    path = folder / "awards.json"
    result = json.loads(path.read_text())
    if result["field"] != name or result["scope"] not in {"joint", "joint_projection"}:
        raise ValueError(f"{name}: extraction did not produce a valid field-wide dispatch")
    if not 1499.99 <= result["scores"][TEAM]["served_mw"] <= 1500.01:
        raise ValueError(f"{name}: extraction reference was not fully served for Team 07")
    rivals = {team: fractions for team, fractions in result["fractions"].items() if team != TEAM}
    capacities = {}
    for raw in rival_files(original):
        rows = read_csv(raw)
        awards = read_csv(folder / raw.name)
        if len(rows) != len(awards):
            raise ValueError(f"{name}: inconsistent extracted file {raw.name}")
        team = rows[0]["team_id"]
        alpha = rivals.get(team, {})
        total = 0.
        for req, awd in zip(rows, awards, strict=True):
            f = alpha.get(req["site_id"], 1.)
            # The evaluator can emit a very small floating-point excursion.
            if f < -1e-8 or f > 1+1e-8:
                raise ValueError(f"{name}: invalid extracted fraction {f}")
            if f < 0 or f > 1:
                f = alpha[req["site_id"]] = float(np.clip(f, 0, 1))
            mw = float(req["connection_capacity_mw"])*f
            if (any(req[k] != awd[k] for k in HEADER[:3])
                    or abs(float(awd["connection_capacity_mw"])-mw) > 2e-6
                    or abs(float(awd["awarded_fraction"])-f) > 1e-8):
                raise ValueError(f"{name}: extracted capacity mismatch {req['site_id']}")
            total += mw
        if abs(total - result["scores"][team]["served_mw"]) > .01:
            raise ValueError(f"{name}: per-site fractions do not reproduce {team}'s award")
        capacities[team] = total
    return dict(fractions=rivals, original=original, source=path, control=result["our_bid"],
                bill=result["scores"][TEAM]["energy_cost"], team_capacities=capacities,
                original_full=result["scope"] == "joint")


def signature(frozen):
    return hashlib.sha256(
        (field_hash(frozen["original"]) + json.dumps(frozen["fractions"], sort_keys=True)).encode()
    ).hexdigest()


def full_award_cut(exc):
    if exc.coefficients is None:
        return None
    return dict(coefficients=exc.coefficients.tolist(), lower=exc.lower, day=exc.day+1)


def probe(job):
    """Per-field reused LP, including a validation/feasibility-only mode."""
    name, original, layout, buses, columns = job
    frozen = snapshot(name, original)
    sig = signature(frozen)
    ref = vector(layout, buses)
    stem = STUDY/"probes"/f"{name}-{key(layout)}"
    initial = len(columns)==len(buses)
    tag = "all" if initial else hashlib.sha256(repr(columns).encode()).hexdigest()[:8]
    trace = stem.with_name(f"{stem.name}-{tag}.json")
    if trace.exists():
        cached = json.loads(trace.read_text())
        if cached["signature"] == sig:
            return cached
    started = monotonic()
    weights = np.asarray(rules().period_weight_hours)
    result = dict(signature=sig, field=name, layout=layout, column_count=len(columns))
    try:
        with FieldDispatch(Path(original), buses, fractions=frozen["fractions"], certificates=True,
                           phase1_first=frozen["control"]=="A") as dc:
            lm = dc.solve(ref)
            if columns:
                gamma = np.zeros((HOURS, len(buses), len(columns)))
                steps = np.zeros(len(columns))
                unresolved = []
                cuts = []
                for j, bus_idx in enumerate(columns):
                    direction = -ref / TOTAL
                    direction[bus_idx] += 1
                    for step in (100, 50, 25, 10):
                        try:
                            diff = dc.solve(ref + step*direction)
                        except FullAwardInfeasible as exc:
                            cut = full_award_cut(exc)
                            if cut:
                                a = np.asarray(cut["coefficients"])
                                # If the separating plane already rules out the
                                # smallest probe on this ray, larger probes
                                # cannot work either.
                                if a @ direction < 0 and a @ (ref + 10*direction) < cut["lower"]-.01:
                                    cuts.append(cut)
                                    break
                                if step in (25, 10):
                                    cuts.append(cut)
                            continue
                        except RuntimeError as exc:
                            unresolved.append({"bus": buses[bus_idx], "step": step, "detail": str(exc)})
                            # A stalled solve is not a physical cut.
                            break
                        gamma[:, :, j] = (diff-lm)/step
                        steps[j] = step
                        break
                save_npz(trace.with_suffix(".npz"), prices=lm, gamma=gamma, steps=steps, columns=columns,
                         buses=buses, layout_mw=ref, signature=sig)
                result.update(coefficients_path=str(trace.with_suffix(".npz")),
                              steps=steps.tolist(), cuts=cuts, unresolved=unresolved)
            result.update(status="full", bill_usd=float(weights@lm@ref))
    except FullAwardInfeasible as exc:
        result.update(status="infeasible", day=exc.day+1, cut=full_award_cut(exc))
    result["runtime_s"] = monotonic()-started
    save_json(trace, result)
    return result


def awarded_validation(job):
    name, original, _, buses = job
    frozen = snapshot(name, original)
    sig = signature(frozen)
    layout = B if frozen["control"] == "B" else A
    path = STUDY/"validation"/f"{name}.json"
    if path.exists():
        cached = json.loads(path.read_text())
        if cached["signature"] == sig and cached["control"] == frozen["control"] and cached["expected_usd"] == frozen["bill"]:
            return cached
    check = probe((name, original, layout, buses, ()))
    if frozen["control"] == "B":
        b = check
    else:
        try:
            b = probe((name, original, B, buses, ()))
        except RuntimeError as exc:
            b = dict(status="unresolved", detail=str(exc))
    error = ((check["bill_usd"]-frozen["bill"])/frozen["bill"]
             if check["status"] == "full" else None)
    result = dict(field=name, signature=sig, source=str(frozen["source"]), control=frozen["control"],
                  expected_usd=frozen["bill"], replay_usd=check.get("bill_usd"), relative_error=error,
                  control_status=check["status"], b_status=b["status"], b_replay_usd=b.get("bill_usd"),
                  b_cut=b.get("cut"), b_day=b.get("day"), b_detail=b.get("detail"),
                  status="validated" if error is not None and abs(error) <= VALIDATION_TOL else "investigate",
                  rival_award_mw=sum(frozen["team_capacities"].values()) or TOTAL*9,
                  runtime_s=check["runtime_s"])
    save_json(path, result)
    return result


def awarded_exact(job):
    """Use the course dispatch and scorer, with allocation disabled by construction."""
    name, original, layout, buses = job
    frozen = snapshot(name, original)
    sig = signature(frozen)
    trace = STUDY/"exact"/key(layout)/f"{name}.json"
    if trace.exists():
        record = json.loads(trace.read_text())
        if record["signature"] == sig and record["scope"] != "fixed_awards_unresolved":
            return record
    # Identical course solves from the previous study are still exact when
    # none of the rival plans were changed.
    previous = OUT/"exact"/key(layout)/f"{name}.json"
    if not frozen["fractions"] and previous.exists() and previous.with_suffix(".npz").exists():
        cached = json.loads(previous.read_text())
        if cached["scope"] == "joint" and cached["field_sha256"] == field_hash(Path(original)):
            trace.parent.mkdir(parents=True, exist_ok=True)
            copyfile(previous.with_suffix(".npz"),trace.with_suffix(".npz"))
            record = dict(cached, scope="fixed_awards_joint", signature=sig,
                          backend="reused identical course batch")
            save_json(trace,record)
            return record
    # Original rival files are retained for parsing and field identity; the
    # instructor's scaling method applies the exact projected equipment sizes.
    started = monotonic()
    bid = STUDY/"bids"/key(layout)/"team07_week3_sub1.csv"
    collection = collect_csv_submissions(
        Path(original), horizon=HOURS, default_generator_cost_per_mwh=rules().default_generator_cost_per_mwh,
        max_team_connection_capacity_mw=TOTAL,
    )
    own = collect_csv_submissions(bid.parent, horizon=HOURS, default_generator_cost_per_mwh=rules().default_generator_cost_per_mwh,
                                  max_team_connection_capacity_mw=TOTAL)
    if collection.rejected or len(collection.accepted) != 9 or own.rejected or len(own.accepted) != 1:
        raise ValueError(f"{name}: rejected scenario or candidate CSV")
    plans = sorted([_scaled_plan(r.submission.plan, frozen["fractions"].get(r.team_id, {}))
                    for r in collection.accepted] + [own.accepted[0].submission.plan], key=lambda p:p.team_id)
    base = dict(field=name, signature=sig, layout=layout)
    if frozen["control"] == "A" and key(layout) != key(A):
        try:
            check = probe((name, original, layout, buses, ()))
        except RuntimeError:
            check = None
        if check and check["status"] == "infeasible":
            result = dict(base, scope="fixed_awards_infeasible", day=check["day"], cut=check.get("cut"),
                          runtime_s=monotonic()-started)
            save_json(trace,result)
            return result
    for backend in ("benders","monolithic"):
        try:
            d = _dispatch_plans(ARTIFACT, plans, tuple(range(HOURS)),
                                storage_boundary_mode=rules().storage_boundary_mode,
                                storage_wall_time_limit_seconds=180, storage_solver_backend="gurobi",
                                storage_solver=backend)
        except (DCOPFInfeasible, DCOPFUnresolved) as exc:
            checked = probe((name, original, layout, buses, ()))
            if checked["status"] != "full":
                result = dict(base, scope="fixed_awards_infeasible", day=checked["day"], cut=checked.get("cut"),
                              runtime_s=monotonic()-started)
                save_json(trace, result)
                return result
            if backend == "monolithic":
                raise RuntimeError("course dispatch unresolved but reusable LP proved feasible") from exc
        else:
            break
    teams = sorted([_score_team(p, d, rules(), submission_number=1, energy_cost_enabled=True) for p in plans],
                   key=lambda s:(-s.score,s.team_id))
    rows = [dict(asdict(score), rank=i) for i, score in enumerate(teams, 1)]
    our = next(s for s in rows if s["team_id"] == TEAM)
    rival = next(s for s in rows if s["team_id"] != TEAM)
    prices = np.clip(np.array([[p.dcopf.balance_dual_by_bus[b] for b in buses] for p in d.periods]),
                     0, rules().energy_price_cap_per_mwh)
    bill = np.asarray(rules().period_weight_hours) @ prices @ vector(layout,buses)
    if abs(bill-our["energy_cost"]) > 10:
        raise RuntimeError(f"course bill differs from reconstruction by ${bill-our['energy_cost']:,.0f}")
    result = dict(base, scope="fixed_awards_joint", backend=backend, bill_usd=our["energy_cost"],
                  score_usd=our["score"], rank=our["rank"], award_mw=our["served_load_mwh"]/8760,
                  alpha=1., class_award_mw=sum(s["served_load_mwh"] for s in rows)/8760,
                  top_rival=rival["team_id"], top_rival_score_usd=rival["score"],
                  gap_to_top_usd=max(0., rows[0]["score"]-our["score"]),
                  margin_to_rival_usd=our["score"]-rival["score"], teams=rows, runtime_s=monotonic()-started)
    save_npz(trace.with_suffix(".npz"), prices=prices, buses=buses)
    save_json(trace, result)
    return result
