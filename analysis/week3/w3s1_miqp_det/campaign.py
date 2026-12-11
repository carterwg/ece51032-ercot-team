"""Run isolated deterministic and robust W3S1 optimization and verification."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
import json
import hashlib
import multiprocessing as mp
import os
from pathlib import Path
import re
import time

import numpy as np

from ..w3s1_miqp.inputs import A, B, BRUTE, TOTAL, candidate_buses, fields, layout_key, read_csv, rival_start, write_bid
from ..w3s1_miqp.jobs import key, save_json, save_npz, vector
from ..w3s1_miqp.model import Surrogate
from .awards import AWARDS, RIVALS, AwardedField, settings, signature
from .workers import (DET, OUT, SHARED_AWARDED, coef_job, exact_job, gate_job, gate_path, remaining,
                      screen_job, shared_award_signature, solve_job, study_full)

A, B = layout_key(A), layout_key(B)
BACKGROUNDS = ("L0-0", "L1-301", "L1-313")


@dataclass
class Track:
    mode: str
    scenarios: tuple
    k: int
    start: str
    reference: tuple
    radius: int = 500

    @property
    def label(self):
        name = self.scenarios[0] if self.mode == "scenario" else self.mode
        return f"{name}-K{self.k}-{self.start}"


is_full = study_full


class Campaign:
    def __init__(self, workers, stop, limit, progress_root=DET, primary_guard=None):
        self.workers = workers
        self.progress_root = progress_root
        self.primary_guard = primary_guard
        self.pool_size = min(2, workers)
        self.pool = ProcessPoolExecutor(self.pool_size, mp_context=mp.get_context("spawn"))
        self.stop, self.limit = stop, limit
        self.buses, self.hosting, self.selection = candidate_buses()
        self.areas = {r["bus_id"]: r["area"] for r in read_csv(BRUTE / "bus_metrics_final.csv")}
        self.fields = fields()
        self.extraction_fields = {s for s,d in self.fields.items() if s != "L0-0" and d["path"].parent.parent.name == "w3s1-headtohead"}
        assert len(self.extraction_fields) == 21
        self.screens, self.weights, self.exact, self.coefs = {}, {}, defaultdict(dict), {}
        self.scenario_winners, self.robust_winners, self.fit_baseline = {}, {}, {}
        self.fit_layout = {}
        self.trajectory, self.errors = [], []
        self.gates, self.extra, self.expected, self.focus = {}, {}, {}, {}
        self.phase = "setup"
        self.stopped = False
        self.validation = {}
        before = DET / "pre-correction-campaign.json"
        if not before.exists() and (DET / "campaign.json").exists():
            save_json(before, json.loads((DET / "campaign.json").read_text()))
        previous = json.loads(before.read_text()) if before.exists() else {}
        self.reusable = {(r["track"],r["iteration"]):r for r in previous.get("trajectory",[])
                         if r["mode"] == "scenario" and r["scenarios"][0] not in self.extraction_fields}
        for latest_path in dict.fromkeys((DET / "campaign.json",DET / "standby" / "campaign.json",
                                         progress_root / "campaign.json")):
            if not latest_path.exists():
                continue
            latest = json.loads(latest_path.read_text())
            if latest.get("award_policy") == "frozen-rival-course-awards":
                for r in latest["trajectory"]:
                    if r["mode"] == "scenario":
                        if (r["scenarios"][0] in self.extraction_fields and
                                r.get("calibration") != "balanced"):
                            continue
                        self.reusable[r["track"],r["iteration"]] = r

    def resize(self):
        # A pool is resized only between completed batches.
        if self.pool_size != self.workers and self.extraction_fields <= self.extraction_status().keys():
            self.pool.shutdown()
            self.pool_size = self.workers
            self.pool = ProcessPoolExecutor(self.pool_size, mp_context=mp.get_context("spawn"))
            print(f"Extraction reached a terminal status for all 21 fields; now {self.pool_size} workers",flush=True)

    def extraction_status(self):
        path = AWARDS / "extract.log"
        present = {}
        if path.is_file():
            for line in path.read_text().splitlines():
                m = re.match(r"^(\S+)\s+(ok|timeout|fail)(?=\s|:|$)",line)
                if m and m[1] in self.extraction_fields:
                    present[m[1]] = m[2]
        return present

    def batch(self, fn, jobs, each=None):
        if not jobs or self.stopped:
            return {}
        timeout = remaining(self.stop)
        if timeout <= 0:
            self.errors.append(f"Cutoff before {self.phase}")
            self.stopped = True
            return {}
        if self.primary_guard is not None:
            return self.guarded_batch(fn,jobs,each)
        futures = {self.pool.submit(fn, item): label for label, item in jobs.items()}
        out = {}
        try:
            for future in as_completed(futures, timeout=timeout):
                label = futures[future]
                try:
                    value = future.result()
                except Exception as exc:
                    msg = f"{fn.__name__} {label}: {type(exc).__name__}: {exc}"
                    self.errors.append(msg)
                    print(msg, flush=True)
                else:
                    out[label] = value
                    if each is not None:
                        each(label, value)
        except TimeoutError:
            self.errors.append(f"Cutoff {self.stop} Eastern during {self.phase}")
            self.stopped = True
            self.pool.kill_workers()
        return out

    def guarded_batch(self, fn, jobs, each):
        """Use only the known spare slot and stand down if the main run resumes."""
        out = {}
        for label,item in jobs.items():
            future = None
            while not self.stopped:
                primary = DET/"campaign.json"
                stamp, digest = self.primary_guard
                new_stamp = primary.stat().st_mtime_ns
                moved = (new_stamp != stamp and hashlib.sha256(primary.read_bytes()).digest() != digest)
                if moved or remaining(self.stop) <= 0:
                    self.errors.append("Standby relinquished its one slot after the primary checkpoint changed or cutoff.")
                    self.stopped = True
                    self.pool.kill_workers()
                    return out
                if new_stamp != stamp:
                    self.primary_guard = (new_stamp,digest)
                if future is None:
                    future = self.pool.submit(fn,item)
                try:
                    value = future.result(timeout=.25)
                except TimeoutError:
                    if not future.done():
                        continue
                    self.errors.append(f"{fn.__name__} {label}: worker timeout")
                except Exception as exc:
                    msg = f"{fn.__name__} {label}: {type(exc).__name__}: {exc}"
                    self.errors.append(msg)
                    print(msg,flush=True)
                else:
                    out[label] = value
                    if each is not None:
                        each(label,value)
                break
        return out

    def bid(self, layout):
        path = DET / "bids" / key(layout) / "team07_week3_sub1.csv"
        if not path.exists():
            write_bid(path, layout)
        return path

    def exact_checks(self, requests):
        cases = {}
        for layout, scenario in sorted(set(requests),key=lambda x:(x[1],x[0])):
            if scenario not in self.exact[layout]:
                self.bid(layout)
                cases[layout, scenario] = (scenario, self.fields[scenario]["path"], layout, self.buses)

        def receive(label, row):
            layout, scenario = label
            self.exact[layout][scenario] = row
            bill = f"{row['bill_usd']/1e6:.3f}M" if is_full(row) else "not A1"
            print(f"exact {key(layout)} {scenario} {bill} rank={row.get('rank', '-')}", flush=True)
            self.checkpoint()

        self.batch(exact_job, cases, receive)

    def fit(self, requests):
        cases = {}
        for (layout, scenario), parent in requests.items():
            if (layout, scenario) in self.coefs:
                continue
            if parent is None or (parent, scenario) not in self.coefs:
                columns = tuple(range(len(self.buses)))
                prev = None
            else:
                before, after = dict(parent), dict(layout)
                regions = {self.areas[b] for b in before.keys() | after.keys()
                           if before.get(b, 0) != after.get(b, 0)}
                columns = tuple(i for i, b in enumerate(self.buses) if self.areas[b] in regions)
                prev = self.coefs[parent, scenario][0].response[0]
            cases[layout, scenario] = (scenario, self.fields[scenario]["path"], layout, self.buses, columns, prev)

        def receive(pair, coef):
            self.coefs[pair] = coef
            layout, scenario = pair
            sur, c, q, raw, eig, audit = coef
            dest = DET / "coefficients" / key(layout) / scenario
            save_npz(dest.with_suffix(".npz"), buses=self.buses, reference_mw=sur.reference,
                     linear_million_per_mw=c, symmetric_million_per_mw2=raw,
                     psd_million_per_mw2=q, raw_eigenvalues=eig,
                     prices_million_per_mw=sur.prices[0], response_million_per_mw2=sur.response[0],
                     hosting_upper_mw=[self.hosting[b]/1.3 for b in self.buses])
            save_json(dest.with_suffix(".json"), audit)

        self.batch(coef_job, cases, receive)

    def objective(self, track, layout):
        rows = [self.exact[layout].get(s) for s in track.scenarios]
        if not all(map(is_full, rows)):
            return None
        offsets = [self.fit_baseline[s] if track.mode == "minimax-regret" else 0 for s in track.scenarios]
        return max(r["bill_usd"] - base for r, base in zip(rows, offsets, strict=True))

    def feasible(self, layout, k):
        return (len(layout) <= k and sum(m for _,m in layout) == TOTAL
                and all(m >= 50 and m % 25 == 0 and m <= self.hosting.get(b, 0)/1.3 + 1e-8 for b,m in layout))

    def shared_state(self):
        path = SHARED_AWARDED/"campaign.json"
        return json.loads(path.read_text()) if path.is_file() else {}

    def cuts_for(self, scenarios):
        shared = self.shared_state()
        if tuple(shared.get("candidate_buses",())) != tuple(self.buses):
            return ()
        valid = shared.get("intake",{}).get("validations",{})
        cuts = {}
        for c in shared.get("feasibility_cuts",[]):
            s = c["field"]
            if s not in scenarios or not isinstance(self.fields[s]["path"],AwardedField):
                continue
            if valid.get(s,{}).get("signature") != shared_award_signature(self.fields[s]["path"]):
                continue
            a = np.asarray(c["coefficients"])
            lower = c["lower"] - .005
            if any(is_full(rs.get(s)) and a@vector(l,self.buses) < lower for l,rs in self.exact.items()):
                continue
            sig = tuple(np.round(a,7))
            if sig not in cuts or cuts[sig]["lower"] < lower:
                cuts[sig] = dict(c,lower=lower)
        return tuple(cuts.values())

    def optimize(self, tracks, winners):
        parents = {}
        contenders = defaultdict(set)
        choices = {"A":A,"B":B,"rival09":rival_start()}
        for t in tracks:
            if self.feasible(t.reference, t.k):
                contenders[t.label].add(t.reference)
            if t.mode == "scenario":
                s = t.scenarios[0]
                control = choices[self.validation[s]["our_bid"]]
                if self.feasible(control,t.k) and is_full(self.exact[control].get(s)):
                    contenders[t.label].add(control)
        for i in (1,2):
            prefix = f"{tracks[0].mode if all(t.mode == tracks[0].mode for t in tracks) else 'robust'} iteration {i}"
            self.phase = prefix + " coefficients"
            self.checkpoint()
            reuse = {t.label:r for t in tracks if (r := self.reusable.get((t.label,i)))
                     and layout_key(r["reference"]) == t.reference and r["radius"] == t.radius}
            anchors = {}
            for t in tracks:
                if t.label in reuse:
                    continue
                for s in t.scenarios:
                    reference = t.reference
                    if not is_full(self.exact[reference].get(s)) and t.mode != "scenario":
                        reference = choices[self.validation[s]["our_bid"]]
                    if is_full(self.exact[reference].get(s)):
                        anchors[t.label,s] = reference
            self.fit({(anchor,s):parents.get(anchor) for (_,s),anchor in anchors.items()})
            self.phase = prefix + " solve"
            requests = {}
            for t in tracks:
                if t.label in reuse:
                    continue
                if any((anchors.get((t.label,s)),s) not in self.coefs for s in t.scenarios):
                    continue
                coefs = [self.coefs[anchors[t.label,s],s] for s in t.scenarios]
                offsets = [self.fit_baseline[s]/1e6 if t.mode == "minimax-regret" else 0 for s in t.scenarios]
                requests[t.label] = (t.mode,coefs,offsets,self.hosting,self.buses,t.k,t.radius,self.limit,
                                     vector(t.reference,self.buses),self.cuts_for(t.scenarios))
            solves = self.batch(solve_job, requests)
            for label, r in reuse.items():
                solves[label] = (vector(layout_key(r["proposal"]),self.buses) if r["proposal"] else None,
                                 r["solver"])
            proposals = {label: layout_key(zip(self.buses, mw)) for label, (mw,_) in solves.items()
                         if mw is not None}
            self.phase = prefix + " exact check"
            self.checkpoint()
            self.exact_checks((proposals[t.label],s) for t in tracks if t.label in proposals for s in t.scenarios)
            for t in tracks:
                if t.label not in solves:
                    continue
                prop = proposals.get(t.label)
                reference_obj = self.objective(t, t.reference)
                proposal_obj = self.objective(t, prop) if prop else None
                if proposal_obj is not None:
                    assert self.feasible(prop, t.k)
                    contenders[t.label].add(prop)
                improvement = (reference_obj-proposal_obj if reference_obj is not None and proposal_obj is not None
                               else None)
                accepted = proposal_obj is not None and (reference_obj is None or improvement > 2e6)
                meta = solves[t.label][1]
                if "scenario_objective_million" in meta:
                    meta["scenario_objective_million"] = dict(zip(t.scenarios, meta["scenario_objective_million"]))
                log = dict(track=t.label, mode=t.mode, scenarios=t.scenarios, k=t.k, iteration=i,
                           radius=t.radius, reference=t.reference, reference_key=key(t.reference),
                           proposal=prop, proposal_key=key(prop) if prop else None,
                           field_reference_keys={s:key(anchors.get((t.label,s),t.reference)) for s in t.scenarios},
                           calibration="balanced" if any(s in self.extraction_fields for s in t.scenarios) else "pure_plus",
                           reference_objective_usd=reference_obj, proposal_objective_usd=proposal_obj,
                           improvement_usd=improvement, accepted=accepted, solver=meta)
                self.trajectory.append(log)
                print(f"{t.label} i{i} {meta['status']} {log['proposal_key']} exact={proposal_obj} "
                      f"improvement={improvement} accepted={accepted}", flush=True)
                if accepted:
                    parents.setdefault(prop, t.reference)
                    t.reference = prop
                else:
                    t.radius //= 2
            for t in tracks:
                name = (t.scenarios[0] if t.mode == "scenario" else t.mode) + f"/K{t.k}"
                nested = set().union(*(contenders[other.label] for other in tracks
                                       if other.scenarios == t.scenarios and other.mode == t.mode))
                for lay in sorted(nested):
                    if not self.feasible(lay,t.k):
                        continue
                    obj = self.objective(t, lay)
                    if obj is not None and (name not in winners or obj < winners[name]["objective_usd"]):
                        provenance = next(other.label for other in tracks if other.scenarios == t.scenarios
                                          and other.mode == t.mode and lay in contenders[other.label])
                        winners[name] = dict(key=key(lay), layout=lay, objective_usd=obj, track=provenance,
                                             model_mode=t.mode, k=t.k)
            self.checkpoint()
            if self.stopped:
                break

    def gate(self):
        self.phase = "course evaluator crowding gate"
        for mode in ("minimax-regret", "minimax-bill"):
            choices = [r for r in self.robust_winners.values() if r["model_mode"] == mode]
            if choices:
                row = min(choices, key=lambda r: r["objective_usd"])
                self.focus[mode] = row["key"]
        runs = {}
        for instance in dict.fromkeys(self.focus.values()):
            layout = next(layout_key(r["layout"]) for r in self.robust_winners.values() if r["key"] == instance)
            self.bid(layout)
            anchor = min(layout, key=lambda x: (-x[1],x[0]))[0]
            for background in BACKGROUNDS:
                path = gate_path(anchor, background)
                runs[instance, background] = ((path.name, path, layout, self.buses), self.stop)
        self.checkpoint()

        def receive(label, row):
            instance, bg = label
            self.gates.setdefault(instance, {})[bg] = row
            print(f"gate {instance} {bg} {row['status']} {row.get('award_mw')}", flush=True)
            self.checkpoint()

        self.batch(gate_job, runs, receive)

    def expected_candidates(self):
        study = SHARED_AWARDED if (SHARED_AWARDED/"campaign.json").is_file() else OUT
        source = study / "campaign.json"
        if not source.is_file():
            return []
        shared = json.loads(source.read_text())
        self.expected = {k: shared.get(k) for k in ("phase","winner","weights")}
        available = {}
        recommendation = study / "recommended.csv"
        if recommendation.is_file():
            rows = read_csv(recommendation)
            if rows:
                layout = layout_key((r["bus_id"], int(float(r["connection_capacity_mw"]))) for r in rows)
                available.setdefault(layout, set()).add("expected-value recommended.csv")
        for instance, row in shared.get("pool", {}).items():
            labels = row.get("sources", [])
            if row.get("layout") and (any(x not in ("A","B") for x in labels) or instance == shared.get("winner")):
                layout = layout_key(row["layout"])
                if key(layout) != instance:
                    raise ValueError(f"expected-value campaign key mismatch: {instance}")
                available.setdefault(layout, set()).update(f"expected-value {x}" for x in labels)
                if instance == shared.get("winner"):
                    available[layout].add("expected-value gate winner")
        if study == SHARED_AWARDED and not shared.get("pool"):
            refs = [r for r in shared.get("exact",{}).values() if r.get("a1") and r.get("layout")]
            for row in sorted(refs,key=lambda r:r["bill_usd"])[:2]:
                layout = layout_key(row["layout"])
                available.setdefault(layout,set()).add("expected-value provisional full-award reference")
        for layout, sources in available.items():
            self.extra.setdefault(layout, set()).update(sources)
        return list(available)

    def checkpoint(self):
        from .report import publish
        data = dict(phase=self.phase, stopped=self.stopped, cutoff_et=self.stop, fields=self.screens,
                    award_policy="frozen-rival-course-awards", validation=self.validation,
                    standby=self.primary_guard is not None,
                    extraction=self.extraction_status(), pool_size=self.pool_size,
                    weights=self.weights, candidate_buses=self.buses, hosting=self.hosting, selection=self.selection,
                    best_s_before_robust=self.fit_baseline, best_s_layout=self.fit_layout,
                    scenario_winners=self.scenario_winners, robust_winners=self.robust_winners,
                    expected_study=self.expected, extra={key(k):sorted(v) for k,v in self.extra.items()},
                    robust_gate_targets=self.focus, gates=self.gates, errors=self.errors,
                    trajectory=self.trajectory,
                    exact={key(layout):dict(layout=layout, cases={
                        s:{k: v for k,v in r.items() if k != "teams"} for s,r in rows.items()})
                        for layout,rows in self.exact.items()})
        save_json(self.progress_root / "campaign.json", data)
        publish(data,self.progress_root)

    def process_fields(self, names):
        """Validate and optimize each newly ready field without waiting for extraction to finish."""
        active = []
        for s in names:
            orig = self.fields[s]["path"]
            if s not in self.extraction_fields and s != "L0-0":
                self.screens[s] = dict(status="awaiting_validation",source="original full-award copier")
                self.validation[s] = dict(our_bid="B",source="original full-award copier")
                active.append(s)
                continue
            where = AwardedField(orig,RIVALS/s)
            try:
                d = settings(where)
            except (ValueError,KeyError,AssertionError,OSError) as exc:
                self.screens[s] = dict(status="validation_failed",proof=str(exc))
                continue
            self.fields[s]["path"] = orig if d["course_scope"] == "joint" else where
            self.validation[s] = d
            self.screens[s] = dict(status="awaiting_validation",source=d["source"])
            active.append(s)
        self.phase = "replay validation of newly available award fields"
        self.exact_checks((A if self.validation[s]["our_bid"]=="A" else B,s) for s in active)
        copies = {s:(s,self.fields[s]["path"],B,self.buses) for s in active
                  if "course_bill_usd" not in self.validation[s]}
        self.batch(screen_job,copies,
                   lambda s,r: self.validation[s].update(course_bill_usd=r.get("bill_usd"),
                   source="independent reusable dispatch on original full-award copier"))
        keep = []
        for s in active:
            v = self.validation[s]
            lay = A if v["our_bid"] == "A" else B
            row = self.exact[lay].get(s)
            base = v.get("course_bill_usd")
            if is_full(row) and base:
                error = (row["bill_usd"]-base)/base
                v.update(replay_bill_usd=row["bill_usd"],error_fraction=error,replay_rank=row["rank"],
                         replay_class_award_mw=row["class_award_mw"])
                if abs(error) <= .01:
                    keep.append(s)
                    self.screens[s].update(status="full")
                    continue
                issue = f"frozen replay differed from course/reference bill by {error:+.3%}"
            else:
                issue = "no validated reference bill at the extraction reference bid"
            self.screens[s].update(status="validation_failed",proof=issue)
            self.errors.append(f"{s}: {issue}")
        available = {s for s,r in self.screens.items() if r["status"]=="full"}
        mass = sum(self.fields[s]["prior"] for s in available)
        self.weights = {s:d["prior"]/mass for s,d in self.fields.items() if s in available}
        self.checkpoint()
        if not keep or self.stopped:
            return
        starts = {"B":B,"rival09":rival_start()}
        self.phase = "exact checks at trust-region starts"
        full_starts = [s for s in keep if self.primary_guard is None or s not in self.extraction_fields]
        self.exact_checks((l,s) for l in starts.values() for s in full_starts)
        self.exact_checks((A,s) for s in full_starts if not is_full(self.exact[B].get(s)))
        tracks = [Track("scenario",(s,),k,label,l) for s in full_starts for k in (3,6)
                  for label,l in starts.items() if is_full(self.exact[l].get(s))]
        tracks += [Track("scenario",(s,),k,"A",A) for s in full_starts for k in (3,6)
                   if not is_full(self.exact[B].get(s)) and is_full(self.exact[A].get(s))]
        shared_seeds = [r for r in self.shared_state().get("exact",{}).values()
                        if r.get("a1") and r.get("layout") and len(r["layout"]) <= 6]
        for s in keep:
            if s in full_starts:
                continue
            label = self.validation[s]["our_bid"]
            ref = A if label == "A" else B
            for r in sorted(shared_seeds,key=lambda r:r["bill_usd"]):
                alt = layout_key(r["layout"])
                if ((SHARED_AWARDED/"probes"/f"{s}-{key(alt)}-all.npz").exists() and
                        (SHARED_AWARDED/"exact"/key(alt)/f"{s}.json").exists()):
                    self.exact_checks(((alt,s),))
                    if is_full(self.exact[alt].get(s)):
                        label,ref = f"shared-{key(alt)}",alt
                        break
            tracks.extend(Track("scenario",(s,),k,label,ref) for k in (3,6))
        # Restore calibrated parent columns for the unchanged, previously computed reference tracks.
        for t in tracks:
            s = t.scenarios[0]
            if (t.label,1) not in self.reusable or (t.reference,s) in self.coefs:
                continue
            name = DET / "coefficients" / key(t.reference) / s
            if name.with_suffix(".npz").is_file():
                with np.load(name.with_suffix(".npz")) as a:
                    sur = Surrogate(a["prices_million_per_mw"][None,:],
                                    a["response_million_per_mw2"][None,:,:],np.ones(1),a["reference_mw"])
                    self.coefs[t.reference,s] = (sur,*sur.coefficients(),json.loads(name.with_suffix(".json").read_text()))
        if tracks:
            self.optimize(tracks,self.scenario_winners)

    def run(self, wait_expected_minutes):
        self.process_fields([s for s in self.fields if s not in self.extraction_fields])
        loaded = set(self.screens)
        while not self.stopped:
            statuses = self.extraction_status()
            self.resize()
            ready = [s for s in self.fields if s in self.extraction_fields and s not in loaded
                     and (RIVALS/s/"awards.json").is_file()]
            if ready:
                self.process_fields(ready[:max(2,self.pool_size)])
                loaded.update(self.screens)
                continue
            for s in self.extraction_fields - loaded:
                status = statuses.get(s)
                if status in ("timeout","fail"):
                    self.screens[s] = dict(status=status,proof=f"rival allocation extraction {status}")
                    loaded.add(s)
            if self.extraction_fields <= loaded or remaining(self.stop) < 3600:
                break
            self.phase = "waiting for new rival-award extractions"
            self.checkpoint()
            time.sleep(30)
        for s in self.extraction_fields - loaded:
            self.screens[s] = dict(status="pending",proof="no usable extraction by optimization start")
        kept = list(self.weights)
        for s in kept:
            found = [(row["bill_usd"], key(layout)) for layout,rows in self.exact.items()
                     if is_full(row := rows.get(s)) and self.feasible(layout, 6)]
            if found:
                self.fit_baseline[s], self.fit_layout[s] = min(found)
        if kept and not self.stopped and len(self.fit_baseline) == len(kept):
            start_options = {"B":B} if self.primary_guard is not None else {"B":B,"rival09":rival_start(),"A":A}
            shared = [r for r in self.shared_state().get("exact",{}).values()
                      if r.get("a1") and r.get("layout") and len(r["layout"]) <= 6]
            if shared:
                chosen = min(shared,key=lambda r:r["bill_usd"])
                l = layout_key(chosen["layout"])
                start_options[f"shared-{key(l)}"] = l
            self.phase = "testing common full-Team-07 robust references"
            self.exact_checks((l,s) for l in start_options.values() for s in kept)
            common = {start:l for start,l in start_options.items() if all(is_full(self.exact[l].get(s)) for s in kept)}
            if not common and kept and self.primary_guard is None:
                for r in list(sorted(self.scenario_winners.values(),key=lambda r:r["objective_usd"]))[:3]:
                    l = layout_key(r["layout"])
                    self.exact_checks((l,s) for s in kept)
                    if all(is_full(self.exact[l].get(s)) for s in kept):
                        common[f"scenario-{r['key']}"] = l
                        break
            if not common:
                self.errors.append("No common starting layout kept full Team 07 award in all fields. "
                                   "Robust surrogates use the validated per-field extraction references "
                                   "where the common trust-region center was not feasible.")
                common = {"B-fallback":B,"A-fallback":A}
            else:
                # The two requested original starts take priority when available.
                common = dict(list(common.items())[:2])
            robust = [Track(mode,tuple(kept),k,start,l)
                      for mode in ("minimax-regret","minimax-bill") for k in (3,6)
                      for start,l in common.items()]
            if robust:
                self.optimize(robust, self.robust_winners)
        if self.stopped:
            return
        self.gate()
        if self.stopped:
            return
        self.phase = "cross-evaluation"
        mandatory = {A:["A"], B:["B"]}
        for name, row in self.scenario_winners.items():
            mandatory.setdefault(layout_key(row["layout"]), []).append(f"scenario {name}")
        for name, row in self.robust_winners.items():
            mandatory.setdefault(layout_key(row["layout"]), []).append(f"robust {name}")
        for layout, labels in mandatory.items():
            self.extra.setdefault(layout, set()).update(labels)
        self.phase = "exact matrix cross-evaluation"
        picks = self.expected_candidates()
        self.exact_checks((l,s) for l in dict.fromkeys([*mandatory,*picks]) for s in kept)
        start_wait = time.monotonic()
        while not self.stopped:
            self.phase = "checking expected-value campaign"
            picks = self.expected_candidates()
            self.exact_checks((l,s) for l in picks for s in kept)
            self.checkpoint()
            if (self.expected.get("phase") == "finished" or remaining(self.stop) < 150
                    or time.monotonic()-start_wait >= wait_expected_minutes*60):
                break
            time.sleep(min(30, max(0, wait_expected_minutes*60+start_wait-time.monotonic())))
        if not self.stopped:
            self.phase = "finished"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers", type=int, choices=(1,2,3), default=3)
    p.add_argument("--cutoff", default="22:00")
    p.add_argument("--solve-seconds", type=float, default=120)
    p.add_argument("--wait-expected-minutes", type=float, default=60)
    p.add_argument("--standby-if-stalled", action="store_true")
    args = p.parse_args()
    progress = DET
    guard = None
    if args.standby_if_stalled:
        primary = DET/"campaign.json"
        state = json.loads(primary.read_text())
        if state["phase"] != "exact checks at trust-region starts":
            p.error("primary runner is no longer at the stalled two-case batch")
        if args.workers != 1:
            p.error("standby may use only one worker")
        guard = (primary.stat().st_mtime_ns,hashlib.sha256(primary.read_bytes()).digest())
        progress = DET/"standby"
        progress.mkdir(exist_ok=True)
    (progress / "runner.pid").write_text(f"{os.getpid()}\n")
    c = Campaign(args.workers,args.cutoff,args.solve_seconds,progress,guard)
    try:
        c.run(args.wait_expected_minutes)
    except Exception as exc:
        c.errors.append(f"{type(exc).__name__}: {exc}")
        raise
    finally:
        c.pool.shutdown(wait=True, cancel_futures=True)
        c.checkpoint()


if __name__ == "__main__":
    main()
