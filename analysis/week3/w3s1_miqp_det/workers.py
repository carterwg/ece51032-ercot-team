"""Read shared artifacts but isolate all writes under deterministic/."""
import csv
import json
from functools import lru_cache
from datetime import datetime, time
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

import gurobipy as gp
import numpy as np

from ..w3s1_miqp import jobs
from ..w3s1_miqp.campaign import exact_full
from ..w3s1_miqp.dispatch import FullAwardInfeasible, rules
from ..w3s1_miqp.inputs import B, DELTA, HEADER, HEAD, MIN_SITE, OUT, TOTAL, read_csv, rival_files
from ..w3s1_miqp.model import Surrogate, active_constraints
from ..w3s1_miqp.model import solve as solve_single
from .awards import AwardedDispatch, AwardedField, frozen_exact, signature

DET = OUT / "deterministic"
SHARED_AWARDED = OUT / "awarded_study"
ET = ZoneInfo("America/Indiana/Indianapolis")


def remaining(stop):
    now = datetime.now(ET)
    return (datetime.combine(now.date(), time.fromisoformat(stop), ET) - now).total_seconds()


def json_cache(rel, signature):
    for root in (DET, OUT):
        path = root / rel
        if path.is_file():
            row = json.loads(path.read_text())
            if row.get("field_sha256") == signature:
                return row, path
    return None, None


def screen_job(item):
    name, path, layout, _ = item
    rel = Path("screen") / f"{name}-{jobs.key(layout)}.json"
    result, _ = json_cache(rel, jobs.field_hash(path))
    if result is not None:
        return result
    jobs.OUT = DET
    return jobs.screen(item)


@lru_cache(maxsize=64)
def shared_award_signature(path):
    from ..w3s1_miqp.awarded_workers import signature, snapshot
    return signature(snapshot(path.name,path.original))


def exact_cache(item):
    name, path, layout, _ = item
    rel = Path("exact") / jobs.key(layout) / f"{name}.json"
    sig = signature(path)
    result,loc = json_cache(rel,sig)
    if result is not None or not isinstance(path,AwardedField):
        return result,loc
    alt = SHARED_AWARDED/rel
    if alt.is_file():
        row = json.loads(alt.read_text())
        if row.get("signature") == shared_award_signature(path):
            if row.get("scope") == "fixed_awards_joint" and alt.with_suffix(".npz").is_file():
                return dict(row,scope="frozen_joint",field_sha256=sig),alt
            if row.get("scope") == "fixed_awards_infeasible":
                return dict(row,scope="a1_infeasible",field_sha256=sig,
                            proof="shared program's frozen-rival dispatch infeasibility"),alt
    return None,None


def exact_job(item):
    name, path, layout, _ = item
    result, from_path = exact_cache(item)
    if result is not None:
        return dict(result, cache=str(from_path.relative_to(OUT)))
    if isinstance(path, AwardedField):
        return frozen_exact(item)
    # Avoid invoking the allocation stage on an A1 violation. The ordinary
    # course batch fast path is still used for bill and rank on full awards.
    screen = screen_job(item)
    if screen["status"] == "infeasible":
        return dict(screen, scope="a1_infeasible")
    jobs.OUT = DET
    return jobs.official(item)


def study_full(row):
    if row is None:
        return False
    if row.get("scope") == "frozen_joint":
        return row["award_mw"] >= TOTAL-.01 and row["alpha"] >= 1-1e-6
    return row.get("scope") == "joint" and exact_full(row)


def awarded_probes(path, buses, layout, columns, cache, sig):
    reference = jobs.vector(layout, buses)
    gamma = np.zeros((120,len(buses),len(columns)))
    steps = np.zeros(len(columns))
    unresolved = []
    with AwardedDispatch(path,buses) as disp:
        prices = disp.solve(reference)
        for j,i in enumerate(columns):
            direction = -reference/TOTAL
            direction[i] += 1
            for step in (100,50,25,10):
                moved = reference+step*direction
                try:
                    plus = disp.solve(moved)
                except FullAwardInfeasible:
                    continue
                except RuntimeError as exc:
                    unresolved.append((buses[i],step,str(exc)))
                    break
                gamma[:,:,j] = (plus-prices)/step
                steps[j] = step
                break
    jobs.save_npz(cache,buses=buses,columns=columns,prices=prices,gamma=gamma,steps=steps,
                  layout_mw=reference,field_sha256=sig,direction="balanced")
    if unresolved:
        jobs.save_json(cache.with_name(f"{cache.stem}-unresolved.json"),unresolved)
    return cache


def usable_probe(path,sig,buses,columns,*,balanced=False,shared=False):
    if not path.is_file():
        return False
    with np.load(path) as data:
        method = "balanced" if shared else str(data["direction"]) if "direction" in data else "pure"
        sig_name = "signature" if shared else "field_sha256"
        return (str(data[sig_name]) == sig and method == ("balanced" if balanced else "pure")
                and tuple(data["buses"]) == tuple(buses)
                and set(columns) <= set(data["columns"]))


def coef_job(item):
    name, path, layout, buses, columns, parent = item
    rel = Path("sensitivities") / f"{name}-{jobs.key(layout)}.npz"
    sig = signature(path)
    projected = isinstance(path,AwardedField)
    probes = [root / rel for root in (DET, OUT)]
    base = next((p for p in probes if usable_probe(p,sig,buses,columns,balanced=projected)),None)
    if base is None and projected:
        stem = f"{name}-{jobs.key(layout)}"
        refs = sorted((SHARED_AWARDED/"probes").glob(f"{stem}-*.npz"))
        base = next((p for p in refs if usable_probe(p,shared_award_signature(path),buses,columns,
                                                     balanced=True,shared=True)),None)
    if base is None:
        jobs.OUT = DET
        base = (awarded_probes(path,buses,layout,columns,DET/rel,sig) if isinstance(path,AwardedField)
                else Path(jobs.sensitivities((name,path,layout,buses,columns))))
    h = np.asarray(rules().period_weight_hours) / 1e6
    with np.load(base) as data:
        response = parent.copy() if parent is not None else np.zeros((len(buses), len(buses)))
        by_col = dict(zip(data["columns"].tolist(), range(len(data["columns"]))))
        steps = {str(buses[i]): float(data["steps"][by_col[i]]) for i in columns}
        collapsed = np.einsum("t,tij->ij", h, data["gamma"])
        for i in columns:
            j = by_col[i]
            if data["steps"][j]:
                response[:, i] = collapsed[:, j]
    exact, exact_path = exact_cache((name,path,layout,buses))
    if not study_full(exact):
        raise ValueError(f"need exact joint reference for {name} {layout}")
    with np.load(exact_path.with_suffix(".npz")) as data:
        if tuple(data["buses"]) != tuple(buses):
            raise ValueError("exact prices have mismatched candidate bus ordering")
        prices = h @ data["prices"]
    reference = jobs.vector(layout, buses)
    sur = Surrogate(prices[None, :], response[None, :, :], np.ones(1), reference)
    c, q, raw, eig = sur.coefficients()
    audit = dict(probe=str(base.relative_to(OUT)), prices=str(exact_path.relative_to(OUT)),
                 direction="balanced" if projected else "pure_plus",
                 step_mw=steps, min_eigenvalue=float(eig[0]),
                 negative_eigenvalues=int(np.count_nonzero(eig < -1e-10)),
                 psd_correction_frobenius=float(np.linalg.norm(q-raw)))
    return sur, c, q, raw, eig, audit


def solve_job(item):
    mode, coefs, offsets, hosting, buses, k, radius, limit, *centers = item
    cuts = centers[1] if len(centers)>1 else ()
    if mode == "scenario":
        kwargs = dict(time_limit=limit)
        if cuts:
            kwargs["cuts"] = cuts
        return solve_single(coefs[0][0],hosting,buses,k,0,radius,**kwargs)
    ref = centers[0] if centers else coefs[0][0].reference
    if not centers and any(not np.array_equal(ref, a[0].reference) for a in coefs):
        raise ValueError("robust scenario reference mismatch")
    upper = np.floor(np.array([hosting[b] for b in buses]) / 1.3 / DELTA + 1e-9).astype(int)
    lo = np.maximum(0, np.ceil((ref-radius)/DELTA)).astype(int)
    hi = np.minimum.reduce([upper, np.floor((ref+radius)/DELTA).astype(int),
                            np.full(len(buses), TOTAL//DELTA)])
    if (np.any(lo > hi) or lo.sum() > TOTAL//DELTA or np.count_nonzero(lo) > k
            or np.sort(hi)[-k:].sum() < TOTAL//DELTA):
        return None, dict(status="infeasible_bounds")
    with gp.Env(empty=True) as env:
        env.setParam("OutputFlag", 0)
        env.start()
        with gp.Model(f"w3s1_{mode}", env=env) as model:
            model.Params.Threads = 1
            model.Params.TimeLimit = max(.01, limit)
            model.Params.MIPGap = 1e-4
            model.Params.NonConvex = 0
            model.Params.MIQCPMethod = 1  # convex outer approximation
            n = model.addMVar(len(buses), vtype=gp.GRB.INTEGER, lb=lo, ub=hi, name="units")
            y = model.addMVar(len(buses), vtype=gp.GRB.BINARY, name="open")
            z = model.addVar(lb=-gp.GRB.INFINITY, name="worst")
            model.addConstr(n.sum() == TOTAL//DELTA, name="total")
            model.addConstr(y.sum() <= k, name="site_cap")
            model.addConstr(n >= MIN_SITE//DELTA*y, name="min_size")
            model.addConstr(n <= upper*y, name="hosting")
            if cuts:
                left = np.asarray([c["coefficients"] for c in cuts])*DELTA
                model.addConstr(left@n >= np.asarray([c["lower"] for c in cuts]),name="full_own_award")
            for i, ((_, c, q, *_), baseline) in enumerate(zip(coefs, offsets, strict=True)):
                model.addConstr((c*DELTA) @ n + n @ (q*DELTA**2) @ n - baseline <= z, name=f"bill_{i}")
            model.setObjective(z)
            if (np.count_nonzero(ref) <= k and np.all(ref/DELTA <= hi)
                    and np.all(ref/DELTA >= lo) and np.all((ref == 0) | (ref >= MIN_SITE))):
                n.Start = ref/DELTA
                y.Start = (ref > 0).astype(float)
                z.Start = max(float(c@ref + ref@q@ref - base)
                              for (_, c, q, *_), base in zip(coefs, offsets, strict=True))
            model.optimize()
            status = {gp.GRB.OPTIMAL: "optimal", gp.GRB.TIME_LIMIT: "time_limit",
                      gp.GRB.INFEASIBLE: "infeasible"}.get(model.Status, str(model.Status))
            meta = dict(status=status,runtime_s=model.Runtime,fixed_award_cut_count=len(cuts))
            if not model.SolCount:
                return None, meta
            m = np.rint(n.X).astype(int)*DELTA
            assert (m.sum() == TOTAL and np.count_nonzero(m) <= k and np.all(m <= upper*DELTA)
                    and np.all(abs(m-ref) <= radius) and np.all((m == 0) | (m >= MIN_SITE)))
            pred = [float(c@m + m@q@m - base) for (_,c,q,*_), base in zip(coefs, offsets, strict=True)]
            meta.update(objective_million=max(pred), bound_million=model.ObjBound, mip_gap=model.MIPGap,
                        scenario_objective_million=pred, active=active_constraints(m, ref, hosting, buses, k, radius))
            return m, meta


def gate_path(anchor, bg):
    name = f"C2-{bg}-two-{anchor}"
    original = HEAD / "fields" / name
    if original.is_dir():
        return original
    template = HEAD / "fields" / f"C2-{bg}-two-5358"
    dest = DET / "gate_fields" / name
    dest.mkdir(parents=True, exist_ok=True)
    for rival in rival_files(template):
        rows = read_csv(rival)
        if rows[0]["team_id"] in {"rival-08", "rival-09"}:
            assert len(rows) == 1 and rows[0]["bus_id"] == "5358"
            rows[0]["bus_id"] = anchor
        with (dest / rival.name).open("w", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=HEADER)
            writer.writeheader()
            writer.writerows(rows)
    return dest


def gate_job(item):
    job, stop = item
    name, path, layout, buses = job
    timeout = min(1800, remaining(stop) - 5)
    if timeout <= 0:
        return dict(status="unresolved_cutoff", field=name)
    rel = Path("exact") / jobs.key(layout) / f"{name}.json"
    exact, exact_path = json_cache(rel, jobs.field_hash(path))
    if exact is None:
        output = DET / "gate_logs" / f"{jobs.key(layout)}-{name}.log"
        output.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(dict(name=name, path=str(path), layout=layout, buses=buses))
        with output.open("w") as log:
            try:
                proc = subprocess.run([sys.executable, "-m", __name__, payload], stdout=log,
                                      stderr=subprocess.STDOUT, timeout=timeout)
            except subprocess.TimeoutExpired:
                return dict(status="timeout" if timeout == 1800 else "unresolved_cutoff",
                            field=name, time_limit_s=timeout, log=str(output.relative_to(DET)))
        exact, exact_path = json_cache(rel, jobs.field_hash(path))
        if proc.returncode or exact is None:
            return dict(status="unresolved_error", field=name, log=str(output.relative_to(DET)))
    passed = exact["award_mw"] >= TOTAL-.01 and exact["alpha"] >= 1-1e-6
    return dict(status="pass" if passed else "cut", field=name, award_mw=exact["award_mw"],
                alpha=exact["alpha"], scope=exact["scope"], rank=exact["rank"],
                bill_usd=exact["bill_usd"], audit=str(exact_path.relative_to(OUT)))


if __name__ == "__main__":
    payload = json.loads(sys.argv[1])
    jobs.OUT = DET
    jobs.official((payload["name"], Path(payload["path"]), payload["layout"], payload["buses"]))
