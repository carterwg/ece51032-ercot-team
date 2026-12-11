"""Convex finite-difference MIQP in $M, with linearized scenario CVaR."""
from dataclasses import dataclass
import math

import gurobipy as gp
import numpy as np

from .inputs import DELTA, MIN_SITE, TOTAL

USD_PER_MILLION = 1e6


@dataclass(frozen=True)
class Surrogate:
    prices: np.ndarray  # discounted annual sum [scenario, bus], in $M / MW
    response: np.ndarray  # discounted annual sum [scenario, price bus, load bus], $M / MW^2
    weights: np.ndarray
    reference: np.ndarray

    def coefficients(self):
        linear = self.weights @ (self.prices - self.response @ self.reference)
        raw = np.tensordot(self.weights, self.response, axes=1)
        symmetric = (raw + raw.T) / 2
        eigenvalues, basis = np.linalg.eigh(symmetric)
        psd = (basis * np.maximum(eigenvalues, 0)) @ basis.T
        return linear, psd, symmetric, eigenvalues

    def scenario_affine(self):
        """First-order Taylor approximation to each bill at the reference."""
        ref_bill = self.prices @ self.reference
        gradient = self.prices + self.response.transpose(0, 2, 1) @ self.reference
        return ref_bill, gradient


def active_constraints(m, reference, hosting, buses, k, radius):
    units = np.floor(np.array([hosting[b] for b in buses]) / 1.3 / DELTA + 1e-9)
    return dict(total_mw=int(m.sum()), sites=int(np.count_nonzero(m)), site_cap_active=bool(np.count_nonzero(m) == k),
                min_site=[b for b, x in zip(buses, m) if x == MIN_SITE],
                hosting_grid_cap=[b for b, x, n in zip(buses, m, units) if x > 0 and x == n * DELTA],
                hosting_continuous_cap=[b for b, x in zip(buses, m) if x > 0 and abs(x-hosting[b]/1.3) < 1e-6],
                trust_bound=[b for b, x, ref in zip(buses, m, reference) if abs(x-ref) == radius])


def solve(surrogate, hosting, buses, k, beta, radius, *, time_limit=50, cuts=()):
    c, q, raw, eig = surrogate.coefficients()
    ref = surrogate.reference
    upper = np.floor(np.array([hosting[b] for b in buses]) / 1.3 / DELTA + 1e-9).astype(int)
    lower_band = np.maximum(0, np.ceil((ref-radius)/DELTA)).astype(int)
    upper_band = np.minimum.reduce([upper, np.floor((ref+radius)/DELTA).astype(int),
                                    np.full(len(buses), TOTAL//DELTA)])
    # Collapse obvious infeasibilities before creating a model.
    if (np.any(lower_band > upper_band) or lower_band.sum() > TOTAL//DELTA
            or np.sort(upper_band)[-k:].sum() < TOTAL//DELTA
            or np.count_nonzero(lower_band) > k):
        return None, dict(status="infeasible_bounds")
    ref_bill, gradient = surrogate.scenario_affine()
    with gp.Env(empty=True) as env:
        env.setParam("OutputFlag", 0)
        env.start()
        with gp.Model("w3s1_miqp", env=env) as model:
            model.Params.Threads = 1
            model.Params.TimeLimit = max(0.01, time_limit)
            model.Params.MIPGap = 1e-4
            model.Params.NonConvex = 0
            n = model.addMVar(len(buses), vtype=gp.GRB.INTEGER, lb=lower_band, ub=upper_band, name="units")
            y = model.addMVar(len(buses), vtype=gp.GRB.BINARY, name="open")
            m = DELTA * n
            model.addConstr(n.sum() == TOTAL//DELTA, name="team_cap")
            model.addConstr(y.sum() <= k, name="site_cap")
            model.addConstr(n >= math.ceil(MIN_SITE/DELTA) * y, name="min_size")
            model.addConstr(n <= upper * y, name="hosting")
            if cuts:
                lhs = np.array([cut["coefficients"] for cut in cuts])
                rhs = np.array([cut["lower"] for cut in cuts])
                model.addConstr(lhs @ m >= rhs, name="fixed_award_feasibility")
            expr = c @ m + n @ (q * DELTA**2) @ n
            if beta > 0:
                eta = model.addVar(lb=-gp.GRB.INFINITY, name="VaR")
                z = model.addMVar(len(ref_bill), lb=0, name="excess")
                model.addConstr(z >= ref_bill + gradient @ (m-ref) - eta, name="risk")
                expr += beta * (eta + 10 * (surrogate.weights @ z))
            model.setObjective(expr)
            if (np.count_nonzero(ref) <= k and np.all(ref/DELTA <= upper_band)
                    and np.all(ref/DELTA >= lower_band)
                    and np.all((ref == 0) | (ref >= MIN_SITE))):
                n.Start = ref/DELTA
                y.Start = (ref > 0).astype(float)
            model.optimize()
            status = {gp.GRB.OPTIMAL: "optimal", gp.GRB.INFEASIBLE: "infeasible",
                      gp.GRB.TIME_LIMIT: "time_limit"}.get(model.Status, str(model.Status))
            meta = dict(status=status, runtime_s=model.Runtime, min_eigenvalue=float(eig[0]),
                        negative_eigenvalues=int(np.count_nonzero(eig < -1e-10)),
                        psd_correction_frobenius=float(np.linalg.norm(q-raw)),
                        total_variables=model.NumVars, fixed_award_cut_count=len(cuts))
            if not model.SolCount:
                return None, meta
            candidate = np.rint(n.X).astype(int) * DELTA
            assert (candidate.sum() == TOTAL and np.count_nonzero(candidate) <= k
                    and np.all(candidate <= upper*DELTA) and np.all(abs(candidate-ref) <= radius+1e-6)
                    and np.all((candidate == 0) | (candidate >= MIN_SITE)))
            meta.update(objective_million=model.ObjVal, bound_million=model.ObjBound, mip_gap=model.MIPGap,
                        active=active_constraints(candidate, ref, hosting, buses, k, radius))
            if cuts:
                meta["active"]["fixed_award_cuts"] = [
                    i for i, slack in enumerate(lhs @ candidate-rhs) if abs(slack) <= .001
                ]
            return candidate, meta
