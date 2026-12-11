"""Saket's cross-first run. Does not run per-field optimizers."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from datetime import datetime
import json
import multiprocessing as mp
import os

from ..w3s1_miqp.inputs import A,B,candidate_buses,fields,layout_key,write_bid
from ..w3s1_miqp.jobs import key,save_json
from .awards import AwardedField, RIVALS, frozen_exact, settings
from .workers import DET, ET, SHARED_AWARDED, exact_cache, study_full

STATE = DET/"cross_state.json"
A,B = layout_key(A),layout_key(B)


def load_json(p):
    return json.loads(p.read_text())


def log_progress(phase, counts):
    line = f"{datetime.now(ET):%H:%M:%S %Z} | {phase} | {counts}"
    with (DET/"progress.txt").open("a") as f:
        print(line,file=f)
    print(line,flush=True)


def bid_path(layout):
    p = DET/"bids"/key(layout)/"team07_week3_sub1.csv"
    if not p.is_file():
        write_bid(p,layout)
    return p


def spec():
    scenarios,excluded = {},{}
    for name,row in fields().items():
        original = row["path"]
        group = "L0" if name.startswith(("L0-","L3-")) else "L1" if name.startswith("L1-") else "Crowd"
        origin = RIVALS/name
        if name.startswith("L3-"):
            path = original
        elif (origin/"awards.json").is_file():
            candidate = AwardedField(original,origin)
            audit = settings(candidate)
            path = original if audit["course_scope"] == "joint" else candidate
        else:
            excluded[name] = "extractor failed or had no completed award document"
            continue
        scenarios[name] = dict(path=path,original=original,group=group)
    assert len(scenarios)==24 and len(excluded)==1, (list(scenarios),excluded)
    return scenarios,excluded


def initial_layouts():
    d = {}
    def add(layout,tag):
        k = key(layout)
        record = d.setdefault(k,dict(layout=layout_key(layout),sources=[]))
        if tag not in record["sources"]:
            record["sources"].append(tag)
    add(A,"A")
    add(B,"B")
    for root in (DET,DET/"standby"):
        for name,r in load_json(root/"campaign.json").get("scenario_winners",{}).items():
            add(r["layout"],"scenario "+name)
    expected = SHARED_AWARDED/"campaign.json"
    if expected.is_file():
        state = load_json(expected)
        for r in state.get("pool",{}).values():
            add(r["layout"],"expected-value pool")
        for r in sorted((r for r in state.get("exact",{}).values() if r.get("a1")),
                        key=lambda r:r["bill_usd"])[:2]:
            add(r["layout"],"expected-value verified frozen reference")
    return d


def reduced(row,site):
    if study_full(row):
        keys = ("bill_usd","score_usd","rank","award_mw","class_award_mw","runtime_s","numerical")
        return dict(status="frozen-full",provenance=site,**{k:row[k] for k in keys if k in row})
    return dict(status="unverified-cut",provenance=site,detail=row.get("proof",row.get("scope","unknown")))


def fast_group(item):
    name,path,layouts,buses = item
    output = {}
    for instance,layout in layouts:
        job = (name,path,layout,buses)
        try:
            row,loc = exact_cache(job)
            if row is None:
                row = frozen_exact(job,numerical="warm")
                where = "new exact frozen dispatch"
            else:
                where = str(loc.relative_to(DET.parent))
            output[instance] = reduced(row,where)
        except Exception as exc:
            output[instance] = dict(status="unverified-cut",provenance="frozen solver unresolved",
                                    detail=f"{type(exc).__name__}: {exc}")
    return name,output


def full(row):
    return row.get("status") in ("frozen-full","verified-full")


def baselines(state):
    out = {}
    for s in state["fields"]:
        rows = [r[s] for r in state["cases"].values() if s in r and full(r[s])]
        if rows:
            out[s] = dict(bill=min(r["bill_usd"] for r in rows),
                          score=max(r["score_usd"] for r in rows if "score_usd" in r))
    return out


def regret(row, ref):
    if not ref:
        return None
    if full(row):
        return row["bill_usd"]-ref["bill"]
    if row.get("status")=="verified-cut":
        return max(0.,ref["score"]-row["score_usd"])
    return None


def summaries(state):
    base = baselines(state)
    out = {}
    for k,r in state["cases"].items():
        by = defaultdict(list)
        for s,c in r.items():
            val = regret(c,base.get(s))
            if val is not None:
                by[state["fields"][s]["group"]].append(val)
        bills = [c["bill_usd"] for c in r.values() if full(c)]
        out[k] = dict(mean=sum(bills)/len(bills) if bills else None,
                      max_bill=max(bills) if bills else None,
                      max_regret={t:max(v) for t,v in by.items()},
                      max_all=max((max(v) for v in by.values()),default=None),
                      full=len(bills),unknown=sum(c["status"]=="unverified-cut" for c in r.values()),
                      cut=sum(c["status"]=="verified-cut" for c in r.values()),
                      unchecked=len(state["fields"])-len(r))
    return out


def write_matrix(state):
    b = baselines(state)
    ms = ("status","bill_usd","rank","regret_usd","award_mw","score_usd")
    dest = DET/"matrix.csv"
    temp = dest.with_suffix(".write.tmp")
    with temp.open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(["layout_id","sources","layout"]+[f"{s}_{m}" for s in state["fields"] for m in ms])
        for k,lay in state["layouts"].items():
            values = [k,"; ".join(lay["sources"])," / ".join(f"{b}x{m}" for b,m in lay["layout"])]
            for s in state["fields"]:
                r = state["cases"].get(k,{}).get(s,{"status":"unchecked"})
                values += [regret(r,b.get(s)) if m=="regret_usd" else r.get(m,"") for m in ms]
            w.writerow(values)
    temp.replace(dest)


def checkpoint(state):
    save_json(STATE,state)
    write_matrix(state)


def all_fields(state,scenarios,layouts,workers):
    buses = candidate_buses()[0]
    for k in layouts:
        bid_path(state["layouts"][k]["layout"])
        state["cases"].setdefault(k,{})
    pending = sum(s not in state["cases"][k] for k in layouts for s in scenarios)
    if not pending:
        return
    sizes,done = 0,0
    with ProcessPoolExecutor(workers,mp_context=mp.get_context("spawn")) as pool:
        futures = {}
        for s,d in scenarios.items():
            entries = [(k,layout_key(state["layouts"][k]["layout"])) for k in layouts if s not in state["cases"][k]]
            if entries:
                futures[pool.submit(fast_group,(s,d["path"],entries,buses))] = len(entries)
        for f in as_completed(futures):
            s,rows = f.result()
            for k,r in rows.items():
                state["cases"][k][s] = r
            done += len(rows)
            sizes += len(rows)
            print(f"Cross {s}, {done}/{pending} new, {sum(full(r) for r in rows.values())}/{len(rows)} frozen-full",flush=True)
            if sizes >= 45 or done == pending:
                checkpoint(state)
                sizes = 0


def p1(workers):
    sc,excluded = spec()
    if STATE.is_file():
        state = load_json(STATE)
    else:
        state = dict(fields={s:dict(group=d["group"],original=str(d["original"])) for s,d in sc.items()},
                     excluded=excluded,layouts=initial_layouts(),cases={},gates={},truth={},robust={})
        checkpoint(state)
    total = len(state["layouts"])*len(sc)
    log_progress("P1 cross started",f"{len(state['layouts'])} layouts × {len(sc)} fields = {total} cases")
    all_fields(state,sc,list(state["layouts"]),workers)
    count = sum(len(v) for v in state["cases"].values())
    unverified = sum(r["status"]=="unverified-cut" for v in state["cases"].values() for r in v.values())
    log_progress("P1 matrix ready",f"{count}/{total} checked, {unverified} unverified-cut")
    return state,sc


def p2(state,scenarios,workers):
    from .steered_truth import add_truth,run_truth
    stats=summaries(state)
    valid=[k for k,r in stats.items() if r["unknown"]<=3 and r["unchecked"]==0 and r["full"]>0 and r["cut"]==0]
    risk=sorted(valid,key=lambda k:(stats[k]["max_all"],stats[k]["mean"],k))[:5]
    cheap=sorted(valid,key=lambda k:(stats[k]["mean"],stats[k]["max_all"],k))[:3]
    if "shortlist" not in state:
        state["shortlist"]=list(dict.fromkeys([*risk,*cheap]))
        state["shortlist_order"]=dict(regret=risk,mean=cheap)
    items=[]
    for k in state["shortlist"]:
        for s,r in state["cases"][k].items():
            if r["status"]=="unverified-cut":
                items.append((k,state["layouts"][k]["layout"],scenarios[s]["original"],"19:15","truth"))
    checkpoint(state)
    log_progress("P2 full allocation started",f"{len(state['shortlist'])} layouts, {len(items)} unverified cases")

    def accept(item,rec):
        k,_,f,_,_=item
        add_truth(state,k,f.name,rec)
        checkpoint(state)

    run_truth(items,workers,accept)
    labels=[r["status"] for v in state["truth"].values() for r in v.values()]
    log_progress("P2 award truth ready",f"{labels.count('verified-full')} full, {labels.count('verified-cut')} cuts, "
                 f"{labels.count('unresolved')} unresolved, {len(state.get('cut_caps',{}))} constrained buses")


def gate_candidates(state):
    stats=summaries(state)
    def valid(k):
        r=stats[k]
        return r["cut"]==0 and r["unknown"]<=3 and r["unchecked"]==0 and r["full"]>0
    def relative(k):
        br=state["cases"][key(B)]
        rows=state["cases"][k]
        common=[s for s in state["fields"] if full(rows.get(s,{})) and full(br.get(s,{}))]
        return (sum(rows[s]["bill_usd"]-br[s]["bill_usd"] for s in common)/len(common),len(common)) if common else (float("inf"),0)
    by_robust=[t["incumbent"] for name,t in state["robust"].items()
               if t["incumbent"] and valid(t["incumbent"]) and name.startswith("minimax-regret")]
    if not by_robust:
        by_robust=[k for k,r in stats.items() if valid(k)]
    best_robust=min(by_robust,key=lambda k:(stats[k]["unknown"],stats[k]["max_all"],stats[k]["mean"])) if by_robust else None
    eligible=[k for k,r in stats.items() if valid(k)]
    best_mean=min(eligible,key=lambda k:(stats[k]["mean"],stats[k]["unknown"],stats[k]["max_all"])) if eligible else None
    state["best_robust"],state["best_mean"]=best_robust,best_mean
    expected=[k for k in eligible if any("expected-value" in s for s in state["layouts"][k]["sources"])]
    extras=sorted(expected,key=lambda k:(relative(k)[0],stats[k]["max_all"]))
    proposed=list(dict.fromkeys(k for k in [best_robust,best_mean,*extras,key(B)] if k))
    # If two analyses pick the same bid, the second slot goes to the next
    # expected-value reference or to B for an auditable fallback.
    return proposed[:2]


def p4(state,workers):
    from .steered_truth import gate_fields,run_truth
    candidates=gate_candidates(state)
    state["gate_targets"]=candidates
    items=[]
    state.setdefault("gate_details",{})
    for k in candidates:
        lay=state["layouts"][k]["layout"]
        try:
            paths,details=gate_fields(lay)
        except ValueError as exc:
            state["gate_details"][k]=dict(error=str(exc))
            continue
        state["gate_details"][k]=dict(details,fields=[f.name for f in paths])
        for f in paths:
            items.append((k,lay,f,"21:00","gates"))
    checkpoint(state)
    log_progress("P4 gates started",f"{len(candidates)} layouts, {len(items)} full-course cases")

    def accept(item,rec):
        state["gates"].setdefault(item[0],{})[rec["field"]]=rec
        checkpoint(state)

    run_truth(items,workers,accept)
    rows=[r["status"] for v in state["gates"].values() for r in v.values()]
    log_progress("P4 gates ready",f"{rows.count('verified-full')} full, {rows.count('verified-cut')} cuts, "
                 f"{rows.count('unresolved')} unresolved")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers",type=int,choices=range(1,9),default=8)
    p.add_argument("--phase",choices=("p1","rest","p2","p3","p4","report"),default="p1")
    a = p.parse_args()
    if a.phase=="p1":
        p1(a.workers)
        return
    state=load_json(STATE)
    sc,_=spec()
    from .steered_report import finish
    if a.phase=="rest":
        finish(state,final=False)
    if a.phase in ("rest","p2"):
        p2(state,sc,a.workers)
        if a.phase=="rest":
            finish(state,final=False)
    if a.phase in ("rest","p3"):
        from .steered_robust import robust
        try:
            robust(state,sc,a.workers,"20:00")
        except Exception as exc:
            if a.phase!="rest":
                raise
            issue=f"{type(exc).__name__}: {exc}"
            state.setdefault("stage_issues",[]).append("P3 "+issue)
            checkpoint(state)
            log_progress("P3 blocked",issue)
        if a.phase=="rest":
            finish(state,final=False)
    if a.phase in ("rest","p4"):
        p4(state,a.workers)
    finish(state,final=a.phase in ("rest","p4","report"))


if __name__ == "__main__":
    main()
