"""Sequential MIQP with rival assets fixed at their exact reference awards."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import time
import json
import multiprocessing as mp

import numpy as np

from .awarded_workers import STUDY, awarded_exact, probe
from .campaign import Campaign, Track, rank_points
from .inputs import A, B, BRUTE, OUT, TOTAL, layout_key, read_csv, rival_start, write_bid
from .jobs import key, save_json, vector
from .model import Surrogate, solve
from .awarded_report import render


def summarized(layout, rows, weights):
    base = dict(layout=layout, key=key(layout), missing=[n for n in weights if n not in rows],
                infeasible=[n for n in weights if rows.get(n,{}).get("scope") == "fixed_awards_infeasible"],
                unresolved=[n for n in weights if rows.get(n,{}).get("scope") == "fixed_awards_unresolved"])
    good = {n: p for n,p in weights.items() if rows.get(n,{}).get("scope") == "fixed_awards_joint"
            and rows[n]["award_mw"] >= TOTAL - .01}
    base["a1"] = bool(good) and len(good) == len(weights)
    if not good:
        return base
    denominator = sum(good.values())
    def weighted(feature):
        return sum(p*feature(rows[n]) for n,p in good.items())/denominator
    return dict(base, bill_usd=weighted(lambda r:r["bill_usd"]), points=weighted(lambda r:rank_points(r["rank"])),
                rank=weighted(lambda r:r["rank"]), first=weighted(lambda r:r["rank"]==1),
                worst=max(rows[n]["rank"] for n in good), gap_usd=weighted(lambda r:r["gap_to_top_usd"]),
                worst_gap_usd=max(rows[n]["gap_to_top_usd"] for n in good), coverage=denominator)


class AwardedCampaign(Campaign):
    def __init__(self, workers, iteration_limit, deadline):
        super().__init__(workers,iteration_limit,deadline)
        self.model_dir = STUDY/"models"
        self.final_deadline = time(21, 55)
        self.corridor = {r["bus_id"]:r["corridor"] for r in read_csv(BRUTE/"bus_metrics_final.csv")}
        self.intake = {}
        self.cuts = {}
        self.reference_repairs = []
        self.phase = "awarded field intake"

    def checkpoint(self):
        save_json(STUDY/"campaign.json", dict(
            phase=self.phase, candidate_buses=self.buses, hosting=self.hosting, bus_selection=self.selection,
            intake=self.intake, prior_weights={n:d["prior"] for n,d in self.fields.items()},
            weights=self.weights, trajectory=self.trajectory, errors=self.errors, pool=self.pool_candidates,
            repairs=self.reference_repairs, feasibility_cuts=list(self.cuts.values()),
            exact={key(layout): self.stats(layout) for layout in self.exact} if self.weights else {},
            gate=self.gate_results, winner=self.winner, checker=self.checker,
        ))
        render(STUDY/"campaign.json", OUT/"report.md")

    def add_cut(self, cut, field):
        if not cut:
            return
        coefficients = np.asarray(cut["coefficients"])
        lower = cut["lower"] - 1e-4
        # Protect valid incumbents from numerical Farkas noise.
        for layout, rows in self.exact.items():
            if rows.get(field,{}).get("scope") == "fixed_awards_joint":
                if coefficients @ vector(layout,self.buses) < lower - .001:
                    self.errors.append(f"discarded inconsistent numerical feasibility certificate for {field}")
                    return
        signature = tuple(np.round(coefficients, 7))
        existing = self.cuts.get(signature)
        if existing is None or lower > existing["lower"]:
            self.cuts[signature] = dict(cut, lower=lower, field=field)

    def solve_options(self):
        return {"time_limit": 60, "cuts": tuple(self.cuts.values())}

    def model_evidence(self):
        cuts = tuple(self.cuts.values())
        return dict(fixed_award_lhs=np.asarray([c["coefficients"] for c in cuts]).reshape(-1,len(self.buses)),
                    fixed_award_rhs=[c["lower"] for c in cuts], fixed_award_field=[c["field"] for c in cuts])

    def stats(self, layout):
        return summarized(layout, self.exact.get(layout,{}), self.weights)

    def run_exact(self, pool, layouts):
        items = {}
        for layout in dict.fromkeys(map(layout_key,layouts)):
            self.exact.setdefault(layout,{})
            write_bid(STUDY/"bids"/key(layout)/"team07_week3_sub1.csv",layout)
            for n in self.weights:
                if n in self.exact[layout]:
                    continue
                prior = self.intake.get("validations",{}).get(n,{})
                if layout == layout_key(B) and prior.get("b_status") == "infeasible":
                    # Already tested while validating the A-only source field.
                    # This is not an exclusion of the field or a reassignment
                    # of B's rivals. A numerical timeout still gets retried.
                    row = dict(scope="fixed_awards_"+prior["b_status"], day=prior.get("b_day"),
                               cut=prior.get("b_cut"), detail=prior.get("b_detail"), field=n,
                               signature=prior["signature"], layout=layout)
                    self.exact[layout][n] = row
                    self.add_cut(row["cut"],n)
                    save_json(STUDY/"exact"/key(layout)/f"{n}.json",row)
                else:
                    items[layout,n] = (n,self.fields[n]["path"],layout,self.buses)
        for (layout,n),row in self.jobs(pool,awarded_exact,items).items():
            self.exact[layout][n] = row
            if row["scope"] == "fixed_awards_infeasible":
                self.add_cut(row.get("cut"),n)
                print("awarded exact",key(layout),n,"infeasible on day",row["day"],flush=True)
            elif row["scope"] == "fixed_awards_joint":
                print("awarded exact",key(layout),n,f"${row['bill_usd']/1e6:.3f}M",row["rank"],flush=True)
            else:
                print("awarded exact",key(layout),n,row["scope"],flush=True)

    def coefficients(self, pool, requests):
        data = {}
        for layout,parent in requests.items():
            if layout in self.responses:
                continue
            if parent is None or parent not in self.responses:
                columns = tuple(range(len(self.buses)))
                response = np.zeros((len(self.weights),len(self.buses),len(self.buses)))
            else:
                before, after = dict(parent), dict(layout)
                corridors = {self.corridor[b] for b in before.keys() | after.keys() if before.get(b,0)!=after.get(b,0)}
                columns = tuple(i for i,b in enumerate(self.buses) if self.corridor[b] in corridors)
                response = self.responses[parent].response.copy()
            data[layout] = (columns,response)
        jobs = {(layout,n):(n,self.fields[n]["path"],layout,self.buses,columns)
                for layout,(columns,_) in data.items() for n in self.weights}
        results = self.jobs(pool,probe,jobs)
        for layout,(columns,response) in data.items():
            prices,steps = [],[]
            for j,n in enumerate(self.weights):
                result = results.get((layout,n),{})
                if result.get("status") != "full":
                    self.errors.append(f"no feasible sensitivity base in {n} at {key(layout)}")
                    break
                for cut in result["cuts"][:4]:
                    self.add_cut(cut,n)
                with np.load(result["coefficients_path"]) as array:
                    step = array["steps"]
                    local = np.einsum("t,tij->ij",self.price_hours,array["gamma"])
                    for i,c in enumerate(columns):
                        if step[i] > 0:
                            response[j,:,c] = local[:,i]
                    steps.append(dict(zip((self.buses[i] for i in columns),step.tolist())))
                with np.load(STUDY/"exact"/key(layout)/f"{n}.npz") as exact:
                    prices.append(self.price_hours @ exact["prices"])
                print("awarded gamma",key(layout),n,len(columns),"columns",
                      int(np.count_nonzero(step==0)),"blocked",f"{result['runtime_s']:.0f}s",flush=True)
            if len(prices) != len(self.weights):
                continue
            self.responses[layout] = Surrogate(np.array(prices),response,np.array(list(self.weights.values())),
                                               vector(layout,self.buses))
            save_json(STUDY/"probes"/f"reference-{key(layout)}.json",
                      dict(layout=layout,parent=requests[layout],fields=list(self.weights),
                           refreshed_corridor_buses=[self.buses[i] for i in columns],steps_mw=steps))

    def repair(self, pool, seed, k):
        """Find the nearest admissible full-award layout using dispatch certificates."""
        ref = vector(seed,self.buses)
        objective = Surrogate(np.array([-ref]), np.array([np.eye(len(ref))]), np.array([1.]), ref)
        last = None
        priority = {n for rows in self.exact.values() for n,row in rows.items()
                    if row.get("scope") == "fixed_awards_infeasible"}
        for iteration in range(1,9):
            state = tuple((a,c["lower"]) for a,c in self.cuts.items())
            if state == last or not self.continue_optimizing():
                return None
            last = state
            m,meta = solve(objective,self.hosting,self.buses,k,0,1500,time_limit=40,cuts=tuple(self.cuts.values()))
            if m is None:
                self.reference_repairs.append(dict(seed=seed,iteration=iteration,solver=meta))
                return None
            layout = layout_key(zip(self.buses,m))
            first = [n for n in self.weights if n in priority]
            checks = self.jobs(pool,probe,{n:(n,self.fields[n]["path"],layout,self.buses,()) for n in first})
            bad = [n for n in first if checks.get(n,{}).get("status")!="full"]
            if not bad:
                rest = [n for n in self.weights if n not in priority]
                checks.update(self.jobs(pool,probe,{n:(n,self.fields[n]["path"],layout,self.buses,()) for n in rest}))
                bad = [n for n in rest if checks.get(n,{}).get("status")!="full"]
            if bad:
                priority.update(bad)
                for n in bad:
                    self.add_cut(checks.get(n,{}).get("cut"),n)
                self.reference_repairs.append(dict(seed=seed,iteration=iteration,solver=meta,
                                                   layout=layout,failed_fields=bad))
                self.checkpoint()
                continue
            self.run_exact(pool,(layout,))
            stats = self.stats(layout)
            self.reference_repairs.append(dict(seed=seed,iteration=iteration,solver=meta,result=stats))
            self.checkpoint()
            if stats["a1"]:
                return layout
        return None

    def assess_gate(self, pool, layouts):
        # Reuse the original evaluator and requested-capacity crowds, not the
        # awarded rivals, only for these official allocation checks.
        for layout in layouts:
            write_bid(OUT/"bids"/key(layout)/"team07_week3_sub1.csv",layout)
        return super().assess_gate(pool,layouts)

    def finish_gate(self, pool):
        super().finish_gate(pool)
        if self.winner is not None:
            return
        fallback = [self.stats(layout_key(attempt["result"]["layout"])) for attempt in self.reference_repairs
                    if attempt.get("result",{}).get("a1")]
        fallback = sorted((s for s in fallback if s["a1"] and s["key"] not in self.pool_candidates),
                          key=lambda s:(-s["points"],-s["first"],s["bill_usd"]))
        if fallback:
            self.phase = "robust fallback gate"
            for row in fallback:
                self.pool_candidates[row["key"]] = dict(row,sources=["feasible repaired reference fallback"])
            super().finish_gate(pool)

    def resume_gate(self):
        """Recover gate/fallback selection without rerunning completed MIQPs."""
        state = json.loads((STUDY/"campaign.json").read_text())
        if not state["pool"]:
            raise ValueError("the awarded campaign has not reached final selection")
        self.intake = state["intake"]
        self.weights = state["weights"]
        self.trajectory = state["trajectory"]
        self.errors = state["errors"]
        self.reference_repairs = state["repairs"]
        self.pool_candidates = state["pool"]
        self.gate_results = state["gate"]
        self.winner = state["winner"]
        self.checker = state["checker"]
        for stats in state["exact"].values():
            layout = layout_key(stats["layout"])
            self.exact[layout] = {}
            for n in self.weights:
                record = STUDY/"exact"/key(layout)/f"{n}.json"
                if record.exists():
                    self.exact[layout][n] = json.loads(record.read_text())
        for cut in state["feasibility_cuts"]:
            self.add_cut(cut,cut["field"])
        self.phase = "exact selection and robustness gate"
        with ProcessPoolExecutor(self.workers,mp_context=mp.get_context("spawn")) as pool:
            self.finish_gate(pool)

    def full_run(self):
        self.intake = json.loads((STUDY/"intake.json").read_text())
        previous = STUDY/"campaign.json"
        previous_state = json.loads(previous.read_text()) if previous.exists() else {}
        if not self.intake["complete"]:
            raise RuntimeError("wait for the extraction to finish before expanding worker count")
        valid = [n for n in self.fields if self.intake["validations"].get(n,{}).get("status")=="validated"]
        investigations = {n:r for n,r in self.intake["validations"].items() if r["status"]!="validated"}
        if investigations or self.intake["issues"]:
            self.checkpoint()
            raise RuntimeError(f"resolve validation or data issues before optimizing: {list(investigations)}")
        self.weights = {n:self.fields[n]["prior"]/sum(self.fields[s]["prior"] for s in valid) for n in valid}
        if not self.weights:
            raise RuntimeError("no fields with validated fixed rival awards")
        self.phase = "awarded reference scores"
        self.checkpoint()
        def workers():
            return ProcessPoolExecutor(self.workers, mp_context=mp.get_context("spawn"))
        tracks = []
        with workers() as pool:
            self.run_exact(pool,(A,B,rival_start()))
            prior_snapshots = {n:r["signature"] for n,r in previous_state.get("intake",{}).get("validations",{}).items()}
            if (previous_state.get("candidate_buses")==self.buses and
                    prior_snapshots == {n:r["signature"] for n,r in self.intake["validations"].items()}):
                for cut in previous_state.get("feasibility_cuts",[]):
                    self.add_cut(cut,cut["field"])
                self.reference_repairs.extend(previous_state.get("repairs",[]))
            for path in sorted((STUDY/"probes").glob("*.json")):
                record = json.loads(path.read_text())
                n = record.get("field")
                prior = self.intake["validations"].get(n,{})
                if record.get("cut") and n in self.weights and record["signature"] == prior.get("signature"):
                    self.add_cut(record["cut"],n)
            self.checkpoint()
            references = {"B":layout_key(B), "rival09":rival_start()}
            for label,ref in references.items():
                if self.stats(ref)["a1"]:
                    start = ref
                elif label == "B" and self.stats(layout_key(A))["a1"]:
                    start = layout_key(A)
                    self.reference_repairs.append(dict(seed=ref,layout=start,
                                                       reason="substituted the already feasible finalist A"))
                else:
                    # A repaired reference need not obey each individual K:
                    # the K-specific MIQP enforces that cardinality on its
                    # proposals. Start B's repair with room to reroute load.
                    start = self.repair(pool,ref,6 if label=="B" else 15)
                    if start is None and label=="B":
                        start = self.repair(pool,ref,15)
                if start is None:
                    self.errors.append(f"{label} has no jointly feasible start under the fixed awards")
                    continue
                for k in (3,4,6,15):
                    for beta in (0.,.25):
                        tracks.append(Track(label,k,beta,start,best=start if len(start)<=k else None))
            self.checkpoint()
        if not tracks:
            raise RuntimeError("no common admissible reference; the award-frozen ensemble can be incompatible")
        self.iterating = True
        with workers() as pool:
            self.iterate(pool,tracks)
        self.iterating = False
        with workers() as pool:
            self.final_selection(pool,tracks)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers",type=int,default=8)
    p.add_argument("--iterations",type=int,choices=range(1,5),default=4)
    p.add_argument("--deadline",type=time.fromisoformat,default=time(20,30))
    p.add_argument("--gate-only",action="store_true")
    args = p.parse_args()
    c = AwardedCampaign(args.workers,args.iterations,args.deadline)
    if args.gate_only:
        c.resume_gate()
        return
    try:
        c.full_run()
    except Exception as exc:
        c.errors.append(f"{type(exc).__name__}: {exc}")
        c.checkpoint()
        raise


if __name__ == "__main__":
    main()
