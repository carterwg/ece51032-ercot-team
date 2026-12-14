"""W3S2 daily dispatch and allocation with separated DC thermal constraints.

Run from the team root. Use the W3S1 reconstruction, not its old hourly dispatch.
The power transfer factors recover flows for any balanced injection vector.
A solution of the restricted model that passes all line checks also solves
the full model. All new awards share one alpha per site over the horizon.
"""

import csv
import json
import os
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from time import monotonic

import gurobipy as gp
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/w3s2"
NATIVE = ROOT / "ercot-connection-game/data/processed/activsg2000_representative_v1"
RULES = json.loads(
    (ROOT / "ercot-connection-game/data/teaching/dispatch_scoring_rules_representative_v1.json").read_text()
)
WEIGHT = np.array(RULES["period_weight_hours"])
S1 = ROOT / "analysis/week3/w3s2_carryover"
# Reconditioning a failed LP never changes the objective gap or constraints.
RETRY = int(os.environ.get("W3S2_RETRY", "0"))


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def prepare():
    OUT.mkdir(exist_ok=True, parents=True)
    ix = {r["bus_id"]: i for i, r in enumerate(read(NATIVE / "bus.csv"))}
    lines = [r for r in read(NATIVE / "branch_limits.csv") if int(r["status"])]
    a = sp.coo_matrix(
        (
            [1.0, -1.0] * len(lines),
            (
                np.repeat(np.arange(len(lines)), 2),
                [ix[r[k]] for r in lines for k in ("from_bus_id", "to_bus_id")],
            ),
        ),
        shape=(len(lines), len(ix)),
    ).tocsr()
    f = sp.diags([1 / float(r["reactance_pu"]) for r in lines]) @ a
    take = np.arange(len(ix)) != ix["7098"]
    b = (a.T @ f)[take][:, take].tocsc()
    inv = sla.splu(b)
    ptdf = np.zeros(a.shape)
    for start in range(0, len(lines), 32):
        ptdf[start : start + 32, take] = inv.solve(f[start : start + 32, take].toarray().T).T
    ptdf[abs(ptdf) < 1e-12] = 0
    np.save(OUT / "ptdf.npy", ptdf)
    np.save(OUT / "limit.npy", [float(r["thermal_limit_mva"]) for r in lines])
    print("PTDF", ptdf.shape)


class Grid:
    def __init__(self):
        self.ix = {r["bus_id"]: i for i, r in enumerate(read(NATIVE / "bus.csv"))}
        self.h = np.load(OUT / "ptdf.npy", mmap_mode="r")
        self.lim = np.load(OUT / "limit.npy")
        self.d = np.array([[float(r[k]) for k in self.ix] for r in read(NATIVE / "demand_bus.csv")])
        g = [r for r in read(NATIVE / "generator_limits.csv") if int(r["status"])]
        self.gb = np.array([self.ix[r["bus_id"]] for r in g])
        self.gc = np.array([float(r["marginal_cost_c1_per_mwh"]) for r in g])
        self.gm = np.array([float(r["p_max_mw"]) for r in g])
        self.prior = defaultdict(float)
        self.retained = []
        for j in range(10):
            for r in read(S1 / "inputs" / f"team-{j:03}.csv"):
                k = self.ix[r["bus_id"]]
                c = float(r["connection_capacity_mw"]) - float(r["generator_capacity_mw"])
                self.prior[j, k] += c
                self.d[:, k] += c
                if float(r["storage_power_mw"]):
                    self.retained.append((j, k, c, float(r["storage_power_mw"])))
        pub = read(S1 / "official_bus_totals.csv")
        assert len(pub) == 147 and abs(sum(self.prior.values()) - 15000) < 1e-6
        for r in pub:
            k = self.ix[r["bus_id"]]
            assert abs(sum(self.prior[j, k] for j in range(10)) - float(r["grid_load_mw"])) < 0.00051
            assert abs(sum(x[3] for x in self.retained if x[1] == k) - float(r["storage_power_mw"])) < 1e-7
        self.reserve = self.gm.sum() - self.d.sum(1)
        assert abs(self.reserve.min() - 3114.244) < 0.01 and self.reserve.argmin() == 109
        self.hd = self.d @ self.h.T
        self.lines = [r["branch_id"] for r in read(NATIVE / "branch_limits.csv") if int(r["status"])]
        self.env = gp.Env(empty=True)
        self.env.setParam("OutputFlag", 0)
        self.env.start()


grid = lru_cache(maxsize=1)(Grid)


class Study:
    def __init__(self, teams, strict=False):
        z = grid()
        self.z = z
        self.teams = teams
        sites = [r for team in teams for r in team]
        self.owner = np.repeat(np.arange(len(teams)), list(map(len, teams)))
        self.bus = np.array([z.ix[str(r[0])] for r in sites], int)
        self.c, self.g, self.p = np.array([r[1:] for r in sites], float).T
        assert min(self.c) > 0 and min(self.g) >= 0 and min(self.p) >= 0
        self.net = self.c - self.g
        assert min(self.net) >= 0 and max(self.totals(self.c)) <= 1500.00001
        self.w = np.maximum(self.net, 1e-6 * self.c)
        self.new = np.flatnonzero(self.p > 0)
        self.sb = np.r_[self.bus[self.new], [r[1] for r in z.retained]].astype(int)
        self.sp = np.r_[self.p[self.new], [r[3] for r in z.retained]]
        self.ns = len(self.new)
        self.cap_prior = np.array([0 if strict else z.prior[self.owner[i], self.bus[i]] for i in self.new])
        self.shared = {}
        if not strict:
            carry = {(j, k): l + self.ns for l, (j, k, _, _) in enumerate(z.retained)}
            for l, i in enumerate(self.new):
                key = (self.owner[i], self.bus[i])
                if key in carry and self.p[i] > self.net[i]:
                    self.shared[l] = carry[key]
        self.strict = strict
        self.t0 = monotonic()

    def totals(self, v):
        return np.bincount(self.owner, weights=v, minlength=len(self.teams))

    def nested(self, v):
        return [v[self.owner == j].tolist() for j in range(len(self.teams))]


def model(name):
    m = gp.Model(name, env=grid().env)
    m.Params.Threads = 1
    m.Params.FeasibilityTol = 1e-8
    m.Params.OptimalityTol = 1e-8
    m.Params.Method = 1
    m.Params.TimeLimit = 12
    if RETRY:
        m.Params.TimeLimit = 45
        m.Params.NumericFocus = 1
        m.Params.ScaleFlag = 2
        m.Params.MarkowitzTol = 0.1
        if RETRY == 2:
            m.Params.SimplexPricing = 2
    return m


class Day:
    def __init__(self, s, m, day, alpha, *, alloc):
        z = s.z
        self.day = day
        self.s, self.m, self.a, self.alloc = s, m, alpha, alloc
        hours = self.hours = np.arange(24) + day * 24
        ns = s.ns
        c = 0 if alloc else np.broadcast_to(z.gc, (24, len(z.gc)))
        gen = self.gen = m.addMVar((24, len(z.gc)), ub=np.broadcast_to(z.gm, (24, len(z.gm))), obj=c)
        x = s.sp.copy()
        if not alloc:
            x[:ns] *= alpha[s.new]
        ub = x.copy()
        if not alloc:
            ub[:ns] = np.minimum(ub[:ns], s.net[s.new] * alpha[s.new] + s.cap_prior)
        for t in s.shared:
            ub[t] = x[t]
        power = self.power = m.addMVar((24, len(x)), lb=np.tile(-x, (24, 1)), ub=np.tile(ub, (24, 1)))
        soc = self.soc = m.addMVar((23, len(x)), lb=np.tile(-2 * x, (23, 1)), ub=np.tile(2 * x, (23, 1)))
        ds = sp.diags([np.ones(23), -np.ones(23)], [0, -1], shape=(24, 23))
        m.addConstr(ds @ soc + power == 0)
        if ns and alloc:
            pmax = s.p[s.new] * alpha[s.new]
            m.addConstr(power[:, :ns] <= pmax)
            m.addConstr(power[:, :ns] >= -pmax)
            m.addConstr(soc[:, :ns] <= 2 * pmax)
            m.addConstr(soc[:, :ns] >= -2 * pmax)
            more = np.flatnonzero(s.p[s.new] > s.net[s.new])
            more = [j for j in more if j not in s.shared]
            if len(more):
                i = s.new[more]
                m.addConstr(power[:, more] <= s.net[i] * alpha[i] + s.cap_prior[more])
        for t, u in s.shared.items():
            i = s.new[t]
            m.addConstr(power[:, t] + power[:, u] <= s.net[i] * alpha[i] + s.cap_prior[t])
        dem = z.d[hours].sum(1)
        self.bal = m.addConstr(gen.sum(1) + power.sum(1) == dem + s.net @ alpha)
        self.rows = []
        self.added = set()
        self.hd = z.hd[hours].copy()
        if not alloc:
            self.hd += (z.h[:, s.bus] @ (s.net * alpha))[None, :]

    def add(self, t, line, sg):
        z = self.s.z
        s = self.s
        h = z.h[line, :]
        vals = [h[:, z.gb], h[:, s.sb]]
        if self.alloc:
            vals.append(-h[:, s.bus] * s.net)

        # Each constraint below belongs to one hour.
        n = len(t)
        arr = sp.hstack(
            [
                sp.csr_matrix(
                    (
                        v.ravel(),
                        (
                            np.repeat(np.arange(n), v.shape[1]),
                            np.tile(np.arange(v.shape[1]), n) + np.repeat(t * v.shape[1], v.shape[1]),
                        ),
                    ),
                    shape=(n, 24 * v.shape[1]),
                )
                for v in vals[:2]
            ]
            + ([sp.csr_matrix(vals[2])] if self.alloc else []),
            format="csr",
        )
        arr.eliminate_zeros()
        row = self.m.addMConstr(
            arr,
            gp.concatenate([self.gen.reshape(-1), self.power.reshape(-1)] + ([self.a] if self.alloc else [])),
            np.where(sg > 0, "<", ">"),
            self.hd[t, line] + sg * z.lim[line],
        )
        self.rows.append((row, t, line))
        self.added.update(zip(t, line, sg))

    def separate(self):
        z = self.s.z
        s = self.s
        inj = np.zeros((24, len(z.ix)))
        np.add.at(inj.T, z.gb, self.gen.X.T)
        np.add.at(inj.T, s.sb, self.power.X.T)
        if self.alloc:
            np.add.at(inj.T, s.bus, -(s.net * self.a.X)[:, None])
        flow = inj @ z.h.T - self.hd
        over = abs(flow) - z.lim
        self.maxviol = float(over.max())
        self.flow = flow
        if self.maxviol <= 1e-5:
            return 0
        if not self.added:
            cutoff = np.partition(over, -6, axis=1)[:, -6, None]
            t, line = np.where((over >= cutoff) & (over > 1e-5))
        else:
            t, line = np.where(over > 1e-5)
        sg = np.sign(flow[t, line])
        if any(key in self.added for key in zip(t, line, sg)):
            raise RuntimeError(("line residual", self.maxviol))
        self.add(t, line, sg)
        return len(t)

    def prices(self):
        s = self.s
        lmps = np.broadcast_to(self.bal.Pi[:, None], (24, len(s.bus))).copy()
        for row, t, line in self.rows:
            np.add.at(lmps, t, row.Pi[:, None] * s.z.h[line[:, None], s.bus])
        return np.clip(lmps, 0.0, 5000.0)


def solve_lp(m):
    m.optimize()
    if m.Status in (gp.GRB.NUMERIC, gp.GRB.TIME_LIMIT):
        # Retry the same mathematical problem from a clean basis.
        m.reset()
        m.Params.NumericFocus = 2
        m.Params.Method = 1 - m.Params.Method
        m.Params.TimeLimit = 24
        m.optimize()


def optimize(m, days, verbose=False):
    for step in range(70):
        t = monotonic()
        solve_lp(m)
        if m.Status != gp.GRB.OPTIMAL:
            raise RuntimeError(("status", m.Status, step))
        new = sum(d.separate() for d in days)
        if verbose:
            print("iter", step, round(m.ObjVal, 4), new, round(monotonic() - t, 3), flush=True)
        if not new:
            return
    raise RuntimeError("row generation stalled")


def allocation(s, days=(4,), force=False, verbose=False):
    with model("allocation") as m:
        fixed = (s.net == 0).astype(float)
        if force:
            fixed[s.owner == 0] = 1
        a = m.addMVar(len(s.bus), lb=fixed, ub=1.0)
        blocks = [Day(s, m, k, a, alloc=True) for k in days]
        m.setObjective(s.w @ a, gp.GRB.MAXIMIZE)
        optimize(m, blocks, verbose)
        best = m.ObjVal
        if force:
            return best
        m.addConstr(s.w @ a >= best * (1 - 1e-7))
        # Outer approximation of the separable quadratic tie-break. The LP
        # objective is a global lower bound and the feasible point an upper bound.
        m.Params.Method = 0
        y = m.addMVar(len(s.w), lb=0)
        scale = (1000.0, 32.0, 125.0)[RETRY]
        m.setObjective((s.w / (100.0 if RETRY else 1.0)) @ y, gp.GRB.MINIMIZE)
        for x in np.linspace(0.0, 1.0, 9)[:-1]:
            m.addConstr(y >= scale * ((1 - x) ** 2 + 2 * (x - 1) * (a - x)))
        for iteration in range(90):
            solve_lp(m)
            if m.Status != 2:
                raise RuntimeError(("tie", m.Status))
            aa = np.clip(a.X, 0.0, 1.0)
            gap = (1.0 - aa) ** 2 - y.X / scale
            if float(s.w @ np.maximum(0, gap)) < 1e-6:
                if not sum(block.separate() for block in blocks):
                    s.tie_gap = float(s.w @ np.maximum(0, gap))
                    return aa, best
                m.Params.Method = 1
                continue
            hit = np.flatnonzero(gap > 1e-11)
            x = aa[hit]
            m.addConstr(y[hit] >= scale * ((1 - x) ** 2 + 2 * (x - 1) * (a[hit] - x)))
        raise RuntimeError(("tie tolerance", s.w @ np.maximum(0, gap)))


def dispatch_day(s, a, day, verbose=False):
    with model("dispatch") as m:
        d = Day(s, m, day, a, alloc=False)
        optimize(m, [d], verbose)
        return (
            d.prices(),
            d.power.X[:, : s.ns],
            d.soc.X[:, : s.ns],
            d.maxviol,
            m.ObjVal,
            np.unique(np.where(abs(d.flow) >= s.z.lim - 1e-4)[1]),
        )
