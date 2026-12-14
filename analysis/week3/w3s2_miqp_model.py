"""W3S2 robust bill and score proposals, in millions of discounted game dollars.

Run with PYTHONPATH=.:analysis/week3:ercot-connection-game/src. Uses W3S1's
convexification and 25 MW opening units. Only complete 120-hour replays count.
"""

import argparse
import json
from time import monotonic

import gurobipy as gp
import numpy as np
from w3s2_grid import OUT, read
from w3s2_miqp_probe import BUSES, OURS, PROBES, ROOT, STEPS, TRAIN, design, path
from w3s2_results import write_csv

from analysis.week3.w3s1_miqp.model import DELTA, MIN_SITE, TOTAL, Surrogate

INDEX = {b: i for i, b in enumerate(BUSES)}
H = {r["bus"]: float(r["headroom_mw"]) for r in read(OUT / "diversity/geography.csv")}
FLOW = {r["bus"]: r for r in read(OUT.parent / "w3s2-siting/signed.csv")}


def v(team):
    load = {b: mw for b, mw, *_ in team}
    return np.array([load.get(b, 0) for b in BUSES], float)


BASE = v(OURS)


def row_vector(bus):
    return np.array([float(FLOW[b][bus]) / 100 for b in BUSES])


def fit(ids, keys):
    """On the fixed 1,500 MW plane, 2113 is the balancing location.
    Derivatives are differences of purchase-weighted unit costs, hence
    include both battery arbitrage and endogenous grid prices. Project
    the symmetric part as in W3S1, but preserve the value and gradient at
    the reference by centering on the original load. Keep loss estimates
    separate so the optimizer cannot mistake curtailment for price savings.
    """
    info = []
    models = []
    for i in ids:
        buf = {}
        for k in keys:
            with np.load(path(k, i)) as z:
                assert tuple(z["buses"]) == BUSES
                buf[k] = {
                    "rate": z["actual"],
                    "mw": float(z["mw"]),
                    "score": float(z["score"]),
                    "margin": float(z["margin"]),
                }
        ref = buf["ref"]
        p = ref["rate"]
        g = np.zeros((len(p), len(p)))
        cut = np.zeros(len(p))
        margin = np.zeros(len(p))
        for k, case in buf.items():
            if k == "ref":
                continue
            j = INDEX[k]
            step = STEPS[k]
            g[:, j] = (case["rate"] - p) / step
            cut[j] = (ref["mw"] - case["mw"]) / step
            # Nonlinear rank response. Bound large changes in competitor value
            # (one extreme sensitivity should not decide all site choices).
            margin[j] = (
                np.clip(
                    (case["margin"] - ref["margin"]) - (case["score"] - ref["score"]),
                    -550,
                    550,
                )
                / step
            )
        surrogate = Surrogate(p[None, :], g[None, :, :], np.ones(1), BASE)
        _, psd, raw, eig = surrogate.coefficients()
        bill, derivative = surrogate.scenario_affine()
        grad = derivative[0]
        assert np.linalg.eigvalsh(psd).min() > -1e-9
        info.append(
            {
                "scenario": i,
                "negative_eigenvalues": int(sum(eig < -1e-10)),
                "min_eigen": eig[0],
                "correction": np.linalg.norm(psd - raw),
                "base_rate_cost_m": bill[0],
                "base_mw": ref["mw"],
                "base_score_m": ref["score"],
                "best_observed_m": max(c["score"] for c in buf.values()),
                "margin_m": ref["margin"],
            }
        )
        models.append((grad, psd, cut, margin))
    return info, models


def solve(
    tag,
    ids,
    known,
    info,
    params,
    mode,
    k,
    radius,
    move,
    *,
    step=DELTA,
    mini=MIN_SITE,
    limit=3,
    zone=None,
    alpha=0.05,
    center=None,
    cap=None,
    lower=None,
    policy="keep",
    budget=5,
    shrink=1,
):
    t = monotonic()
    n = len(BUSES)
    center = BASE.copy() if center is None else center.copy()
    safe = np.array([H[b] / 1.3 for b in BUSES])
    if cap is None:
        cap = {}
    # Avoid assigning a large volume to an empty low-price pocket on the
    # strength of a 25 MW derivative. Require empirical support to expand.
    ceiling = {
        "1041": 100,
        "2091": 150,
        "3056": 50,
        "3038": 50,
        "3085": 50,
        "1061": 75,
        "7077": 125,
        "7259": 0,
    }
    ceiling.update(cap)
    ub = np.minimum.reduce(
        [
            safe,
            center + radius,
            np.array(
                [
                    ceiling.get(b, 1500) if b in known or b == "2113" else 0
                    for b in BUSES
                ]
            ),
        ]
    )
    lb = np.maximum(center - radius, np.array([(lower or {}).get(b, 0) for b in BUSES]))
    hi = np.floor(ub / step + 1e-9)
    lo = np.ceil(lb / step - 1e-9)
    meta = {
        "tag": tag,
        "ids": ids,
        "mode": mode,
        "k": k,
        "radius": radius,
        "max_moved": move,
        "step": step,
        "min_site": mini,
        "zone": zone,
        "policy": policy,
        "battery_excess": budget,
        "alpha": alpha,
        "time_limit": limit,
        "shrink": shrink,
        "center": center.tolist(),
        "ceiling": ceiling,
        "lower": lower or {},
    }
    with gp.Env(empty=True) as env:
        env.setParam("OutputFlag", 0)
        env.start()
        with gp.Model("w3s2_robust", env=env) as m:
            m.Params.Threads = 1
            m.Params.TimeLimit = limit
            m.Params.MIPGap = 0.002
            m.Params.MIPGapAbs = 0.35
            m.Params.NonConvex = 0
            m.Params.MIQCPMethod = 1
            m.Params.Seed = 51032
            m.Params.MIPFocus = 1
            units = m.addMVar(n, lb=lo, ub=hi, vtype=gp.GRB.INTEGER, name="units")
            y = m.addMVar(n, ub=(hi > 0).astype(int), vtype=gp.GRB.BINARY, name="open")
            x = step * units
            dx = x - BASE
            m.addConstr(units.sum() == TOTAL // step, name="total")
            m.addConstr(y.sum() <= k, name="site_count")
            m.addConstr(units >= y * int(np.ceil(mini / step)))
            m.addConstr(units <= hi * y)
            shift = m.addMVar(n, lb=0, ub=radius)
            m.addConstr(shift >= x - center)
            m.addConstr(shift.sum() <= move)
            m.addConstr(x[INDEX["1041"]] + x[INDEX["1061"]] <= 100)
            m.addConstr(x[INDEX["7079"]] + x[INDEX["7080"]] <= 600)
            m.addConstr(x[INDEX["1047"]] + x[INDEX["1048"]] <= 450)
            if zone is not None:
                add_zone(m, x, zone)
            if (
                np.all(BASE <= hi * step)
                and np.all(BASE >= lo * step)
                and k >= 8
                and zone is None
            ):
                units.Start = BASE / step
                y.Start = (BASE > 0).astype(float)
            short = m.addMVar(len(ids), lb=0, ub=1500, name="shortfall")
            expressions = []
            for l, (a, q, loss, rival) in enumerate(params):
                ctx = info[l]
                lost = TOTAL - ctx["base_mw"]
                m.addConstr(short[l] >= lost + loss @ dx)
                pure = a @ dx + dx @ (q * shrink) @ dx
                # At an all-served comparison, battery expenditure is the same.
                # Lost MW normally cost about $34M net of site, energy and battery.
                if mode == "bill":
                    expr = ctx["base_rate_cost_m"] + pure
                elif mode == "bill_regret":
                    expr = pure
                elif mode == "rank":
                    expr = -ctx["margin_m"] + pure + 34 * (short[l] - lost) - rival @ dx
                elif mode == "minimax":
                    expr = ctx["base_rate_cost_m"] + pure + 34 * short[l]
                else:
                    expr = (
                        ctx["best_observed_m"]
                        - ctx["base_score_m"]
                        + pure
                        + 34 * (short[l] - lost)
                    )
                expressions.append(expr)
            W = np.ones(len(ids)) / len(ids)
            mean = sum(w * e for w, e in zip(W, expressions, strict=True))
            if mode in ("mean", "solo"):
                m.setObjective(mean)
            else:
                z = m.addVar(lb=-gp.GRB.INFINITY, name="maximum")
                for l, e in enumerate(expressions):
                    m.addConstr(e <= z, name=f"robust_{ids[l]}")
                m.setObjective(z + alpha * mean)
            m.optimize()
            meta.update(status=int(m.Status), wall=monotonic() - t, nsol=m.SolCount)
            if not m.SolCount:
                return None, meta
            sx = np.rint(units.X).astype(int) * step
            assert (
                sx.sum() == 1500
                and (sx > 0).sum() <= k
                and np.abs(sx - center).sum() <= 2 * move + 1e-4
            )
            assert (
                np.all(sx <= ub + 0.001)
                and np.all(sx >= lb - 0.001)
                and np.all((sx == 0) | (sx >= mini))
            )
            meta.update(
                objective=m.ObjVal,
                bound=m.ObjBound,
                gap=m.MIPGap if np.isfinite(m.MIPGap) else None,
                moved=int(abs(sx - center).sum() / 2),
            )
            return design(dict(zip(BUSES, sx, strict=True)), policy, budget), meta


def add_zone(m, x, zone):
    # Optional corridor and trust-region variants. These constraints are
    # candidate generation heuristics, not game or submission rules.
    def total(buses):
        return sum(x[INDEX[b]] for b in buses.split())

    if "relief" in zone:
        m.addConstr(row_vector("b02389:lower") @ x <= -11.22)
    if "west" in zone:
        m.addConstr(total("1041") >= 75)
        m.addConstr(total("2091") >= 75)
    if "hold" in zone:
        m.addConstr(total("7079") <= 375)
    if "east" in zone:
        m.addConstr(total("8155 8060 8126 8127 8112") >= 150)
    if "bridge" in zone:
        m.addConstr(total("7150 7341 7190 7422") >= 100)
    if "both" in zone:
        m.addConstr(total("7150 7341 7190 7422 7429") >= 75)
        m.addConstr(total("6076") <= 50)
    if "link" in zone:
        m.addConstr(total("6076") <= 25)
        m.addConstr(total("7077") >= 75)
    if "spur" in zone:
        m.addConstr(total("6076") == 0)
        m.addConstr(total("6036") >= 250)
    if "mesh" in zone:
        m.addConstr(total("6076") == 0)
        m.addConstr(total("7150 7341 7422 7429 7190") >= 200)
        m.addConstr(total("7077") >= 50)
    if "trim" in zone:
        m.addConstr(total("6076") == 0)
        m.addConstr(total("7077") >= 50)
        m.addConstr(total("7390") <= 100)
    if "split" in zone:
        m.addConstr(total("6076") == 0)
        m.addConstr(total("7150 7341 7422 7429 7190") >= 75)
        m.addConstr(total("7390") <= 100)
    if "spare" in zone:
        m.addConstr(total("7077") >= 75)
        m.addConstr(total("6076") >= 50)


def configs(stage):
    # Spend seconds per solve. Distinct objectives test different allocation risks.
    if stage == "narrow":
        for mode in ("regret", "mean", "bill", "rank", "minimax"):
            for k in (8, 10):
                yield f"{mode}{k}", {"mode": mode, "k": k, "radius": 150, "move": 225}
        opts = [
            ("relief", "regret", 175, 250),
            ("relief_west", "bill", 150, 200),
            ("link", "regret", 175, 200),
            ("link_west", "bill", 150, 250),
            ("split", "bill", 150, 225),
            ("trim", "mean", 150, 200),
            ("mesh", "regret", 250, 400),
            ("spur", "bill", 300, 375),
            ("spare", "minimax", 175, 200),
            ("west", "regret", 100, 125),
        ]
        for z, mode, radius, move in opts:
            yield z, {"zone": z, "mode": mode, "k": 10, "radius": radius, "move": move}
    if stage == "wide":
        for mode in ("regret", "bill", "mean", "minimax", "rank", "bill_regret"):
            for k in (8, 11):
                yield f"{mode}{k}", {"mode": mode, "k": k, "radius": 225, "move": 375}
        opts = [
            ("west", "regret"),
            ("relief", "rank"),
            ("relief_west", "bill"),
            ("spare", "regret"),
            ("east", "rank"),
            ("hold", "regret"),
            ("west_link", "mean"),
            ("spare_west", "bill_regret"),
            ("link", "rank"),
            ("mesh", "mean"),
            ("split", "rank"),
            ("spur", "mean"),
            ("trim", "rank"),
        ]
        for z, mode in opts:
            yield z, {"zone": z, "mode": mode, "k": 10, "radius": 300, "move": 450}
    if stage == "single":
        for i in TRAIN:
            yield (
                f"p{i}",
                {"mode": "solo", "k": 10, "radius": 150, "move": 225, "scenario": i},
            )


def run(stage, limit, seconds, source=None):
    start = monotonic()
    dest = ROOT / stage
    dest.mkdir(parents=True, exist_ok=True)
    keys = [k for k in PROBES if all(path(k, i).exists() for i in TRAIN)]
    # Preserve the early probe subsets even after the remaining jobs finish.
    expected = PROBES[: {"narrow": 16, "flow": 29}.get(stage, len(PROBES))]
    keys = [k for k in keys if k in expected]
    assert keys == expected, "Missing probes for this stage"
    known = set(keys)
    info, params = fit(TRAIN, keys)
    np.savez(
        dest / "coefficients.npz",
        scenarios=TRAIN,
        buses=BUSES,
        keys=keys,
        base=BASE,
        gradient=np.stack([p[0] for p in params]),
        quadratic=np.stack([p[1] for p in params]),
        loss=np.stack([p[2] for p in params]),
        rival=np.stack([p[3] for p in params]),
    )
    write_csv(dest / "audit.csv", info)
    stream = list(configs(stage)) if source is None else source
    data = {}
    log = []
    print("stage", stage, len(keys), len(stream), flush=True)
    for name, opt in stream:
        if monotonic() - start > seconds:
            break
        j = opt.pop("scenario", None)
        ids = TRAIN if j is None else [j]
        select = [TRAIN.index(i) for i in ids]
        tag = stage + "_" + name
        result, meta = solve(
            tag,
            ids,
            known,
            [info[h] for h in select],
            [params[h] for h in select],
            limit=limit,
            **opt,
        )
        if result and result not in data.values() and result != OURS:
            data[tag] = result
        meta["proposal"] = result
        log.append(meta)
        (dest / "log.json").write_text(json.dumps(log, indent=2, allow_nan=False))
        (ROOT / (stage + ".json")).write_text(json.dumps(data, indent=1))
        print(
            tag,
            meta["status"],
            round(meta["wall"], 3),
            round(meta["gap"], 4) if meta.get("gap") is not None else None,
            [(b, c) for b, c, *_ in result] if result else "-",
            flush=True,
        )
    print("distinct proposals", len(data), flush=True)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("stage", choices=["narrow", "wide", "single"])
    cmd.add_argument("--limit", type=float)
    cmd.add_argument("--seconds", default=100, type=int)
    args = cmd.parse_args()
    run(args.stage, args.limit or (2 if args.stage == "single" else 3), args.seconds)
