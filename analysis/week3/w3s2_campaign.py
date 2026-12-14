"""Paired W3S2 experiments. Invoke from the ece51032 team repository."""

import os

for var in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
import argparse
import hashlib
import json
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic

import numpy as np
from w3s2_fields import fields
from w3s2_grid import OUT, WEIGHT, Study, allocation, dispatch_day, prepare
from w3s2_layouts import layouts


def rank(scores, gaps):
    diff = scores[0] - scores[1:] + np.array(gaps)
    return dict(
        rank=int(1 + (diff < -0.01).sum()),
        tie=bool((abs(diff) <= 0.01).any()),
        margin=float(diff.min()),
        first=int(diff.min() > 0.01),
        severe=int((diff < -0.01).sum() >= 3),
    )


def assess(teams, gaps, screen=False, strict=False, extra_days=(), force=False, verify_raw=False):
    s = Study(teams, strict)
    active = [4, *extra_days]
    while True:
        a, best = allocation(s, days=active)
        ta = monotonic()
        aa = np.where(a >= 1 - 1e-5, 1.0, 0.9999 * a)
        days = [4] if screen else [4, 3, 2, 1, 0]
        data = {}
        # A restricted optimum feasible on every omitted day is also an
        # optimum on all five days. Check before and after the course margin.
        if verify_raw:
            for d in days:
                if d in active:
                    continue
                try:
                    dispatch_day(s, a, d)
                except RuntimeError as e:
                    if e.args[0][0] == "status" and e.args[0][1] in (3, 4):
                        active.append(d)
                        break
                    raise
            else:
                d = None
            if d is not None:
                continue
        for margin in (0.9999, 0.999, 0.99):
            if margin != 0.9999:
                aa = margin * a
            data = {}
            try:
                for d in days:
                    data[d] = dispatch_day(s, aa, d)
            except RuntimeError as e:
                if e.args[0][0] != "status" or e.args[0][1] not in (3, 4):
                    raise
                if d not in active and not verify_raw:
                    active.append(d)
                    break
                if margin == 0.99:
                    raise
            else:
                break
        if len(data) == len(days):
            break
    awarded = s.totals(aa * s.c)
    g = s.totals(aa * s.g)
    p = s.totals(aa * s.p)
    hours = np.concatenate([np.arange(24) + i * 24 for i in sorted(days)])
    price = np.vstack([data[k][0] for k in sorted(days)])
    power = np.vstack([data[k][1] for k in sorted(days)])
    q = np.tile(aa * s.net, (len(hours), 1))
    q[:, s.new] -= power
    q = np.maximum(q, 0)
    bill = WEIGHT[hours] @ (q * price)
    if screen:
        bill += 19.5 * (aa * s.net) * (WEIGHT.sum() - WEIGHT[hours].sum())
    bills = s.totals(bill)
    costs = 2e6 * g + 1.4e6 * p + 157.5 * g * WEIGHT.sum()
    scores = awarded * (WEIGHT.sum() * 1000 - 25e6) - costs - bills
    r = rank(scores, gaps)
    ours = s.owner == 0
    r.update(
        award=float(awarded[0]),
        full=bool(np.all(aa[ours] == 1)),
        score=float(scores[0]),
        bill=float(bills[0]),
        battery=float(p[0]),
        gen=float(g[0]),
        cost=float(costs[0]),
        class_grid=float(best),
        class_award=sum(awarded),
        raw_alphas=s.nested(a),
        tie_gap=s.tie_gap,
        alphas=s.nested(aa),
        scores=scores.tolist(),
        awards=awarded.tolist(),
        bills=bills.tolist(),
        site_bills=bill[ours].tolist(),
        site_awards=(aa[ours] * s.c[ours]).tolist(),
        hours=len(hours),
        price=price[:, ours].round(8).tolist(),
        purchases=q[:, ours].round(8).tolist(),
        soc=[data[k][2][:, : sum(ours[s.new])].round(6).tolist() for k in sorted(days)],
        bound_lines=[[s.z.lines[j] for j in data[k][5]] for k in sorted(days)],
        max_viol=max(0.0, max(v[3] for v in data.values())),
        daily_cost=[data[k][4] for k in sorted(days)],
        active=active,
        margin_factor=margin,
        seconds=round(monotonic() - s.t0, 3),
        alloc_seconds=round(ta - s.t0, 3),
    )
    if force and not r["full"]:
        try:
            r["forced_gap"] = float(best - allocation(s, days=active, force=True))
        except RuntimeError as e:
            r["force_error"] = str(e)
    return r


def battery(t, p):
    if isinstance(p, (int, float)):
        p = [round(p * (c - g) / sum(v[1] - v[2] for v in t), 6) for _, c, g, _ in t]
    return [[str(b), c, g, x] for (b, c, g, _), x in zip(t, p, strict=True)]


def initial():
    L = layouts()
    pool = {}
    for key in ["placement_east", "placement_north"]:
        for tag, p in [
            ("zero", 0),
            ("prop", 750),
            ("main", [750, 0, 0]),
            ("small", [0, 375, 375]),
            ("west", [375, 375, 0]),
            ("coast", [375, 0, 375]),
            ("full", 1500),
        ]:
            pool[key + "_" + tag] = battery(L[key], p)
    for k, t in L.items():
        if not k.startswith("placement"):
            pool[k + "_1500"] = battery(t, 1500)
    return pool


def job(arg):
    name, team, f, folder, options = arg
    path = Path(folder) / (name + "__" + f["id"] + ".json")
    config = {
        "name": name,
        "team": team,
        "field": f["id"],
        "family": f["family"],
        "gaps": f["gaps"],
        "options": options,
        "field_sha": hashlib.sha256(json.dumps(f, sort_keys=True).encode()).hexdigest(),
    }
    if path.exists():
        r = json.loads(path.read_text())
        if not r.get("error") and all(r.get(k) == v for k, v in config.items()):
            return r
    try:
        r = {**config, **assess([team] + f["teams"], f["gaps"], **options)}
    except Exception:
        r = {**config, "error": traceback.format_exc()}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, allow_nan=False))
    tmp.replace(path)
    return r


def run(group, candidates, scenarios, workers=6, **options):
    folder = OUT / group
    folder.mkdir(parents=True, exist_ok=True)
    for file, v in [("bids", candidates), ("fields", scenarios)]:
        path = folder / (file + ".json")
        if path.exists() and json.loads(path.read_text()) != v:
            raise ValueError("inputs changed: use new group")
        path.write_text(json.dumps(v, indent=1))
    start = monotonic()
    jobs = [(name, t, f, str(folder), options) for f in scenarios for name, t in candidates.items()]
    print("group", group, "cases", len(jobs), flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, future in enumerate(as_completed([ex.submit(job, x) for x in jobs])):
            r = future.result()
            print(
                i + 1,
                round(monotonic() - start, 1),
                r["field"],
                r["name"],
                r["error"].splitlines()[-1]
                if "error" in r
                else (round(r["award"], 2), round(r["score"] / 1e9, 4), r["rank"], r["seconds"]),
                flush=True,
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("group")
    cli.add_argument("--bids", type=Path)
    cli.add_argument("--fields", type=Path)
    cli.add_argument("--split", default="dev")
    cli.add_argument("--start", type=int, default=0)
    cli.add_argument("--end", type=int, default=7)
    cli.add_argument("--workers", type=int, default=6)
    cli.add_argument("--screen", action="store_true")
    cli.add_argument("--strict", action="store_true")
    cli.add_argument("--force", action="store_true")
    cli.add_argument("--verify-raw", action="store_true")
    cli.add_argument("--extra-days", type=int, nargs="*", default=[])
    args = cli.parse_args()
    if not (OUT / "ptdf.npy").exists():
        prepare()
    bids = json.loads(args.bids.read_text()) if args.bids else initial()
    scen = json.loads(args.fields.read_text()) if args.fields else fields(args.split, args.end)[args.start :]
    run(
        args.group,
        bids,
        scen,
        args.workers,
        screen=args.screen,
        strict=args.strict,
        extra_days=args.extra_days,
        force=args.force,
        verify_raw=args.verify_raw,
    )
