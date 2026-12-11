"""Run the full-award sequential MIQP study and exact course verification."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, time
import json
import multiprocessing as mp
from zoneinfo import ZoneInfo

import numpy as np

from .dispatch import rules
from .inputs import A, B, OUT, TOTAL, candidate_buses, fields, gate_field, layout_key, read_csv, rival_start, write_bid, BRUTE
from .jobs import key, official, save_json, save_npz, screen, sensitivities, vector
from .model import USD_PER_MILLION, Surrogate, solve
from .report import report, verify

ET = ZoneInfo("America/Indiana/Indianapolis")


def exact_full(row):
    return (row["scope"] == "joint" and row["class_award_mw"] >= 10*TOTAL-.01
            and row["class_alpha"] >= 1-1e-6)


def passing_gate(row):
    return row["award_mw"] >= TOTAL-.01 and row["alpha"] >= 1-1e-6


def rank_points(rank):
    if not 1 <= rank <= 10:
        raise ValueError(f"invalid ten-team rank: {rank}")
    return 5 - (rank-1)//2


def summarize(layout, rows, weights):
    missing = sorted(set(weights)-set(rows))
    if missing:
        return dict(key=key(layout), layout=layout, missing=missing, a1=False)
    weighted = lambda feature: sum(p*feature(rows[s]) for s, p in weights.items())
    return dict(key=key(layout), layout=layout, missing=[], a1=all(exact_full(r) for r in rows.values()),
                bill_usd=weighted(lambda r: r["bill_usd"]), rank=weighted(lambda r: r["rank"]),
                first=weighted(lambda r: r["rank"] == 1), points=weighted(lambda r: rank_points(r["rank"])),
                worst=max(r["rank"] for r in rows.values()), gap_usd=weighted(lambda r: r["gap_to_top_usd"]),
                worst_gap_usd=max(r["gap_to_top_usd"] for r in rows.values()),
                alpha=min(r["alpha"] for r in rows.values()), class_alpha=min(r["class_alpha"] for r in rows.values()))


@dataclass
class Track:
    start: str
    k: int
    beta: float
    reference: tuple
    radius: int = 500
    best: tuple | None = None
    model: str | None = None
    done: bool = False

    @property
    def label(self):
        return f"{self.start}-K{self.k}-beta{self.beta:g}"


def solve_job(job):
    return solve(*job[0], **job[1])


class Campaign:
    def __init__(self, workers, iteration_limit, deadline):
        self.buses, self.hosting, self.selection = candidate_buses()
        rows = read_csv(BRUTE / "bus_metrics_final.csv")
        self.area = {r["bus_id"]: r["area"] for r in rows}
        self.fields = fields()
        self.workers, self.iteration_limit, self.deadline = workers, iteration_limit, deadline
        self.price_hours = np.asarray(rules().period_weight_hours) / USD_PER_MILLION
        self.weights, self.screens, self.exact, self.responses, self.trajectory = {}, {}, {}, {}, []
        self.errors = []
        self.phase = "full-award screen"
        self.iterating = False
        self.pool_candidates, self.gate_results = {}, {}
        self.winner = None
        self.checker = None
        self.model_dir = OUT/"models"
        self.final_deadline = time(21, 13)

    def solve_options(self):
        return {"time_limit": 60}

    def model_evidence(self):
        return {}

    def jobs(self, pool, function, items):
        futures = {pool.submit(function, item): label for label, item in items.items()}
        found = {}
        now = datetime.now(ET)
        stop = self.deadline if self.iterating else self.final_deadline
        remaining = max(0., (datetime.combine(now.date(), stop, ET)-now).total_seconds())
        try:
            for f in as_completed(futures, timeout=remaining):
                label = futures[f]
                try:
                    found[label] = f.result()
                except Exception as exc:
                    message = f"{function.__name__} {label}: {type(exc).__name__}: {exc}"
                    self.errors.append(message)
                    print(message, flush=True)
        except TimeoutError:
            pool.kill_workers()
            message = f"{stop} Eastern cutoff reached during {self.phase}; unfinished jobs were stopped"
            self.errors.append(message)
            print(message, flush=True)
            if not self.iterating:
                self.checkpoint()
                raise
        return found

    def checkpoint(self):
        save_json(OUT/"campaign.json", dict(
            phase=self.phase, candidate_buses=self.buses, hosting=self.hosting, bus_selection=self.selection,
            screening=self.screens, prior_weights={s:d["prior"] for s,d in self.fields.items()},
            weights=self.weights, trajectory=self.trajectory, errors=self.errors, pool=self.pool_candidates,
            exact={key(layout): summarize(layout, rows, self.weights) for layout, rows in self.exact.items()} if self.weights else {},
            gate=self.gate_results, winner=self.winner, checker=self.checker,
        ))
        report(OUT/"campaign.json", OUT/"report.md")

    def run_exact(self, pool, layouts):
        items = {}
        for layout in dict.fromkeys(map(layout_key, layouts)):
            if layout not in self.exact:
                self.exact[layout] = {}
            write_bid(OUT/"bids"/key(layout)/"team07_week3_sub1.csv", layout)
            for name in self.weights:
                if name not in self.exact[layout]:
                    items[layout, name] = (name, self.fields[name]["path"], layout, self.buses)
        for (layout, name), result in self.jobs(pool, official, items).items():
            self.exact[layout][name] = result
            print(f"exact {key(layout)} {name} {result['scope']} bill={result['bill_usd']/1e6:.3f}M "
                  f"rank={result['rank']} alpha={result['alpha']:.6f}", flush=True)

    def stats(self, layout):
        return summarize(layout, self.exact.get(layout, {}), self.weights)

    def continue_optimizing(self):
        return datetime.now(ET).time() < self.deadline

    def coefficients(self, pool, requests):
        """Refresh all initial columns, then refresh changed-area columns."""
        data = {}
        for layout, parent in requests.items():
            if layout in self.responses:
                continue
            if parent is None or parent not in self.responses:
                columns = tuple(range(len(self.buses)))
                response = np.zeros((len(self.weights), len(self.buses), len(self.buses)))
            else:
                before, after = dict(parent), dict(layout)
                changed = {b for b in set(before) | set(after) if before.get(b, 0) != after.get(b, 0)}
                regions = {self.area[b] for b in changed}
                columns = tuple(i for i, b in enumerate(self.buses) if self.area[b] in regions)
                response = self.responses[parent].response.copy()
            data[layout] = (columns, response, [])
        inputs = {(layout, name): (name, self.fields[name]["path"], layout, self.buses, columns)
                  for layout, (columns, _, _) in data.items() for name in self.weights}
        results = self.jobs(pool, sensitivities, inputs)
        for layout, (columns, response, steps) in data.items():
            prices = []
            for j, name in enumerate(self.weights):
                if (layout, name) not in results:
                    break
                with np.load(results[layout, name]) as probe:
                    step = probe["steps"]
                    new_response = np.einsum("t,tij->ij", self.price_hours, probe["gamma"])
                    for i, col in enumerate(columns):
                        # On refresh, preserve the previous column if none of
                        # the feasible forward steps can estimate a new one.
                        if step[i] > 0:
                            response[j, :, col] = new_response[:, i]
                    steps.append(dict(zip((self.buses[i] for i in columns), step.tolist())))
                path = OUT/"exact"/key(layout)/f"{name}.npz"
                with np.load(path) as exact:
                    if tuple(exact["buses"]) != tuple(self.buses):
                        raise RuntimeError(f"inconsistent saved bus ordering for {name} {layout}")
                    prices.append(self.price_hours @ exact["prices"])
            if len(prices) != len(self.weights):
                continue
            self.responses[layout] = Surrogate(np.array(prices), response, np.array(list(self.weights.values())),
                                               vector(layout, self.buses))
            save_json(OUT/"sensitivities"/f"ref-{key(layout)}.json",
                      dict(layout=layout, previous=parent, fields=list(self.weights),
                           refreshed_buses=[self.buses[i] for i in columns], step_mw=steps))

    def save_model(self, track, iteration):
        surrogate = self.responses[track.reference]
        c, q, raw, eigenvalues = surrogate.coefficients()
        ref_bill, g = surrogate.scenario_affine()
        model_id = f"{track.label}-i{iteration}"
        save_npz(self.model_dir/f"{model_id}.npz", buses=self.buses, fields=list(self.weights),
                 c_million_per_mw=c, Qbar_psd_million_per_mw2=q, Qbar_raw_million_per_mw2=raw,
                 raw_eigenvalues_million_per_mw2=eigenvalues, scenario_affine_gradient_million_per_mw=g,
                 scenario_reference_bill_million=ref_bill, annual_pv_prices_million_per_mw=surrogate.prices,
                 scenario_response_million_per_mw2=surrogate.response, weights=surrogate.weights,
                 reference_mw=surrogate.reference, k=track.k, beta=track.beta, radius_mw=track.radius,
                 hosting_upper_mw=[self.hosting[b]/1.3 for b in self.buses], **self.model_evidence())
        return model_id

    def iterate(self, pool, tracks):
        refresh = {track.reference: None for track in tracks}
        for iteration in range(1, self.iteration_limit+1):
            live = [t for t in tracks if not t.done and t.radius >= 100]
            if not live or not self.continue_optimizing():
                break
            self.phase = f"iteration {iteration} sensitivity refresh"
            self.checkpoint()
            self.coefficients(pool, {t.reference: refresh.get(t.reference) for t in live})
            if not self.continue_optimizing():
                break
            self.phase = f"iteration {iteration} MIQP"
            self.checkpoint()
            requests = {}
            for t in live:
                if t.reference not in self.responses:
                    t.done = True
                    self.errors.append(f"missing sensitivity model for {t.label} at iteration {iteration}")
                    continue
                self.save_model(t, iteration)
                requests[t.label] = ((self.responses[t.reference], self.hosting, self.buses, t.k, t.beta, t.radius),
                                     self.solve_options())
            solves = self.jobs(pool, solve_job, requests)
            if not self.continue_optimizing():
                break
            proposals = {label: layout_key(zip(self.buses, mw)) for label, (mw, _) in solves.items() if mw is not None}
            self.phase = f"iteration {iteration} exact check"
            self.checkpoint()
            self.run_exact(pool, proposals.values())
            for t in live:
                if t.label not in solves:
                    t.done = True
                    continue
                _, meta = solves[t.label]
                other = proposals.get(t.label)
                previous = self.stats(t.reference)
                result = self.stats(other) if other else None
                improvement = previous["bill_usd"] - result["bill_usd"] if result and result["a1"] else None
                accepted = improvement is not None and improvement > 2e6
                model_id = f"{t.label}-i{iteration}"
                log = dict(track=t.label, start=t.start, k=t.k, beta=t.beta, iteration=iteration,
                           radius=t.radius, reference=t.reference, reference_bill_usd=previous["bill_usd"],
                           proposal=other, exact=result, improvement_usd=improvement, accepted=accepted,
                           model=model_id, solver=meta)
                self.trajectory.append(log)
                if accepted:
                    refresh.setdefault(other, t.reference)
                    t.reference = t.best = other
                    t.model = model_id
                else:
                    t.radius //= 2
                    if t.radius < 100 or meta["status"] == "infeasible_bounds" and t.best is None:
                        t.done = True
                print(f"iter {iteration} {t.label} {log['radius']}MW {meta['status']} "
                      f"{other} {improvement=} {accepted=}", flush=True)
            self.checkpoint()

    def final_selection(self, pool, tracks):
        self.phase = "exact selection and robustness gate"
        layouts = {layout_key(A): ["A"], layout_key(B): ["B"]}
        for k in (3, 4, 6, 15):
            for beta in (0., .25):
                eligible = [t for t in tracks if (t.k, t.beta) == (k, beta) and t.best is not None]
                if not eligible:
                    continue
                t = min(eligible, key=lambda t: self.stats(t.best)["bill_usd"])
                layouts.setdefault(t.best, []).append(t.model or t.label)
        self.run_exact(pool, layouts)
        ordered = sorted(((self.stats(layout), names) for layout, names in layouts.items()),
                         key=lambda t: (not t[0]["a1"], -t[0].get("points", 0), -t[0].get("first", 0),
                                        t[0].get("bill_usd", float("inf")), t[0]["key"]))
        self.pool_candidates = {stats["key"]: dict(stats, sources=names) for stats, names in ordered}
        self.checkpoint()
        self.finish_gate(pool)

    def assess_gate(self, pool, layouts):
        items = {}
        for layout in layouts:
            anchor = min(layout, key=lambda v: (-v[1], v[0]))[0]
            for background in ("L0-0", "L1-301", "L1-313"):
                path = gate_field(anchor, background)
                items[key(layout), path.name] = (path.name, path, layout, self.buses)
        results = self.jobs(pool, official, items)
        for layout in layouts:
            instance = key(layout)
            rows = {name: results.get((k, name)) for k, name in items if k == instance}
            passed = all(row is not None and passing_gate(row) for row in rows.values())
            self.gate_results[instance] = dict(passed=passed, fields=rows)
            if passed and self.winner is None:
                self.winner = instance

    def finish_gate(self, pool):
        # Always test both leaders. If neither clears the gate, test the next
        # two in order rather than returning a known-cut or unverified bid.
        pending = [layout_key(row["layout"]) for row in self.pool_candidates.values()
                   if row["a1"] and row["key"] not in self.gate_results]
        for start in range(0, len(pending), 2):
            if self.winner is not None:
                break
            self.assess_gate(pool, pending[start:start+2])
            self.checkpoint()
        if self.winner:
            layout = self.pool_candidates[self.winner]["layout"]
            write_bid(OUT/"recommended.csv", layout)
            self.checker = verify(OUT/"recommended.csv")
        self.phase = "finished"
        self.checkpoint()

    def resume_gate(self):
        payload = json.loads((OUT/"campaign.json").read_text())
        if payload["phase"] != "finished" or not payload["pool"]:
            raise ValueError("gate-only recovery requires a finished exact selection checkpoint")
        self.screens = payload["screening"]
        self.weights = payload["weights"]
        self.trajectory = payload["trajectory"]
        self.errors = payload["errors"]
        self.pool_candidates = payload["pool"]
        self.gate_results = payload["gate"]
        self.winner = payload["winner"]
        for stats in payload["exact"].values():
            layout = layout_key(stats["layout"])
            self.exact[layout] = {}
            for field in self.weights:
                path = OUT/"exact"/key(layout)/f"{field}.json"
                if path.exists():
                    self.exact[layout][field] = json.loads(path.read_text())
        self.phase = "exact selection and robustness gate"
        with ProcessPoolExecutor(self.workers, mp_context=mp.get_context("spawn")) as pool:
            self.finish_gate(pool)

    def run(self, mode):
        def workers():
            return ProcessPoolExecutor(self.workers, mp_context=mp.get_context("spawn"))

        with workers() as pool:
            self.screens = self.jobs(pool, screen, {n: (n,d["path"],B,self.buses) for n,d in self.fields.items()})
            eligible = [n for n in self.fields if self.screens.get(n, {}).get("status") == "full"]
            mass = sum(self.fields[n]["prior"] for n in eligible)
            self.weights = {n: self.fields[n]["prior"]/mass for n in eligible} if mass else {}
            self.checkpoint()
            if not self.weights or len(self.screens) != len(self.fields):
                raise RuntimeError("incomplete A1 scenario screen")
            self.phase = "reference exact checks"
            self.run_exact(pool, (A, B, rival_start()))
            self.checkpoint()
            for initial in (B,):
                if not self.stats(layout_key(initial))["a1"]:
                    raise RuntimeError(f"initial reference not fully served on official evaluator: {initial}")
            tracks = []
            for label, initial in (("B", layout_key(B)), ("rival09", rival_start())):
                if not self.stats(initial)["a1"]:
                    self.errors.append(f"{label} start is not fully served in all retained fields")
                    continue
                for k in (3, 4, 6, 15):
                    for beta in (0., .25):
                        tracks.append(Track(label,k,beta,initial,best=initial if len(initial)<=k else None))
        if mode != "baseline":
            self.iterating = True
            with workers() as pool:
                self.iterate(pool, tracks)
            self.iterating = False
        with workers() as pool:
            self.final_selection(pool, tracks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--iterations", type=int, choices=range(1,5), default=4)
    parser.add_argument("--deadline", type=time.fromisoformat, default=time(20,30))
    parser.add_argument("--mode", choices=("full", "baseline", "gate"), default="full")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    campaign = Campaign(args.workers, args.iterations, args.deadline)
    if args.mode == "gate":
        campaign.resume_gate()
        return
    try:
        campaign.run(args.mode)
    except Exception as exc:
        campaign.errors.append(f"{type(exc).__name__}: {exc}")
        campaign.checkpoint()
        raise


if __name__ == "__main__":
    main()
