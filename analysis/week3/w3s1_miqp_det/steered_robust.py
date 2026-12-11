"""Post-cross robust MIQCPs fitted to scenario-specific exact LMPs."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
import json
import multiprocessing as mp

import numpy as np

from ..w3s1_miqp.dispatch import rules
from ..w3s1_miqp.inputs import candidate_buses,layout_key
from ..w3s1_miqp.jobs import key,save_npz,vector
from ..w3s1_miqp.model import Surrogate
from .awards import AwardedField
from .workers import DET,SHARED_AWARDED,exact_cache,remaining,shared_award_signature,solve_job,study_full


def background(name):
    return "replay" if name.startswith(("L0-","L3-")) else name.split("-")[1]


def anchor_metric(f,name):
    same=background(f)==background(name)
    group=lambda s:s.split("-")[0] if not s.startswith(("L0-","L3-")) else "replay"
    try:
        gap=abs(int(background(f))-int(background(name)))
    except ValueError:
        gap=1000
    return (not same,group(f)!=group(name),gap,f)


def read_catalog(scenarios,buses):
    catalog=defaultdict(list)
    h=np.asarray(rules().period_weight_hours)/1e6
    for path in sorted((DET/"coefficients").glob("*/*.npz")):
        name=path.stem
        if name not in scenarios:
            continue
        detail=path.with_suffix(".json")
        audit=json.loads(detail.read_text()) if detail.is_file() else {}
        if isinstance(scenarios[name]["path"],AwardedField):
            if audit.get("direction")!="balanced":
                continue
        with np.load(path) as data:
            if tuple(data["buses"])==tuple(buses):
                r=data["response_million_per_mw2"]
                present=(np.max(abs(r),axis=0)>1e-12) | np.array([audit.get("step_mw",{}).get(b,0)>0 for b in buses])
                catalog[name].append((data["reference_mw"],r,present,str(path.relative_to(DET.parent))))
    for name,sc in scenarios.items():
        for path in sorted((SHARED_AWARDED/"probes").glob(f"{name}-*-all.npz")):
            with np.load(path) as data:
                if tuple(data["buses"])!=tuple(buses):
                    continue
                if isinstance(sc["path"],AwardedField) and str(data["signature"])!=shared_award_signature(sc["path"]):
                    continue
                steps=data["steps"]
                if not np.any(steps>0):
                    continue
                collapsed=np.einsum("t,tij->ij",h,data["gamma"])
                cols=data["columns"]
                response=np.zeros((len(buses),len(buses)))
                present=np.zeros(len(buses),dtype=bool)
                response[:,cols]=collapsed
                present[cols]=steps>0
                catalog[name].append((data["layout_mw"],response,present,str(path.relative_to(DET.parent))))
    return catalog,h


def field_coefficient(name,path,center,fallbacks,buses,catalog,h):
    pool=[center,*fallbacks]
    for layout in dict.fromkeys(pool):
        exact,loc=exact_cache((name,path,layout,buses))
        if not study_full(exact) or not loc.with_suffix(".npz").is_file():
            continue
        with np.load(loc.with_suffix(".npz")) as data:
            if tuple(data["buses"])!=tuple(buses):
                continue
            price=h@data["prices"]
        ref=vector(layout,buses)
        break
    else:
        raise ValueError(f"{name}: no exact LMP reference")
    responses=np.zeros((len(buses),len(buses)))
    ready=np.zeros(len(buses),dtype=bool)
    sources=[]
    for f in [name,*sorted((s for s in catalog if s!=name),key=lambda s:anchor_metric(name,s))]:
        ranked=sorted(catalog.get(f,[]),key=lambda r:(np.sum(abs(r[0]-ref)),-np.sum(r[2])))
        for locref,gamma,pres,p in ranked:
            fill=(~ready)&pres
            if not np.any(fill):
                continue
            responses[:,fill]=gamma[:,fill]
            ready|=fill
            sources.append(dict(field=f,path=p,columns=int(np.count_nonzero(fill)),reference_distance_mw=float(np.sum(abs(locref-ref)))))
            if np.all(ready):break
        if np.all(ready):break
    if not np.any(ready):
        raise ValueError(f"{name}: no usable Gamma")
    sur=Surrogate(price[None,:],responses[None,:,:],np.ones(1),ref)
    coefs=(sur,*sur.coefficients(),{})
    evidence=dict(lmp_reference=key(layout),gamma_sources=sources,missing_columns=int(np.count_nonzero(~ready)),
                  negative_eigenvalues=int(np.count_nonzero(coefs[4]<-1e-10)))
    return coefs,evidence


def model_jobs(state,scenarios,tracks,iteration,stage_end):
    from .steered import baselines,summaries
    buses,hosting,_=candidate_buses()
    hosting={b:min(v,state.get("cut_caps",{}).get(b,{}).get("cap_mw",float("inf"))*1.3) for b,v in hosting.items()}
    catalog,h=read_catalog(scenarios,buses)
    b=baselines(state)
    summ=summaries(state)
    fallback_keys=sorted(state["layouts"],key=lambda k:(-summ[k]["full"],summ[k]["max_all"] or float("inf")))
    fallback=[layout_key(state["layouts"][k]["layout"]) for k in fallback_keys]
    requests={}
    for label,t in tracks.items():
        center=layout_key(state["layouts"][t["ref"]]["layout"])
        coefs,info=[],{}
        for s,row in scenarios.items():
            coef,evidence=field_coefficient(s,row["path"],center,fallback,buses,catalog,h)
            coefs.append(coef)
            info[s]=evidence
        offsets=[b[s]["bill"]/1e6 if t["mode"]=="minimax-regret" else 0. for s in scenarios]
        limit=min(150.,max(1.,remaining(stage_end)-50))
        requests[label]=(t["mode"],coefs,offsets,hosting,buses,t["k"],t["radius"],limit,vector(center,buses),())
        path=DET/"steered_models"/f"{label}-i{iteration}.npz"
        save_npz(path,buses=buses,fields=list(scenarios),linear=np.stack([c[1] for c in coefs]),
                 quadratic=np.stack([c[2] for c in coefs]),center=vector(center,buses),offsets=offsets,
                 hosting_upper_mw=[hosting[b]/1.3 for b in buses],k=t["k"],radius=t["radius"])
        t.setdefault("models",{})[str(iteration)]=info
    return buses,requests


def robust(state,scenarios,workers,stage_end):
    from .steered import all_fields,checkpoint,log_progress,summaries
    sum0=summaries(state)
    def eligible(k,limit):
        layout=state["layouts"][k]["layout"]
        return (len(layout)<=limit and sum0[k]["cut"]==0 and sum0[k]["full"]>0 and
                all(m<=state.get("cut_caps",{}).get(b,{}).get("cap_mw",float("inf"))+1e-9 for b,m in layout))
    best_centers={}
    for k in (3,6):
        opts=[x for x in state["layouts"] if eligible(x,k)]
        if not opts:
            opts=[x for x in state["layouts"] if eligible(x,100)]
        if not opts:
            opts=list(state["layouts"])
        best_centers[k]=min(opts,key=lambda x:(sum0[x]["unknown"]+sum0[x]["unchecked"],
                                               sum0[x]["max_all"] or float("inf")))
    tracks=state.setdefault("robust",{})
    for k,ref in best_centers.items():
        for mode in ("minimax-regret","minimax-bill"):
            label=f"{mode}-K{k}"
            tracks.setdefault(label,dict(mode=mode,k=k,ref=ref,radius=500,iterations=[],
                                         incumbent=ref if eligible(ref,k) else None))
    log_progress("P3 robust started",f"{len(tracks)} tracks, {len(state.get('cut_caps',{}))} verified bus caps")
    for i in (1,2):
        if remaining(stage_end)<240:
            break
        alive={name:t for name,t in tracks.items() if len(t["iterations"])<i}
        if not alive:
            continue
        buses,requests=model_jobs(state,scenarios,alive,i,stage_end)
        proposals={}
        with ProcessPoolExecutor(min(workers,len(requests)),mp_context=mp.get_context("spawn")) as pool:
            future={pool.submit(solve_job,item):label for label,item in requests.items()}
            for f in as_completed(future):
                label=future[f]
                try:
                    mw,meta=f.result()
                except Exception as exc:
                    mw,meta=None,dict(status="error",detail=f"{type(exc).__name__}: {exc}")
                if mw is not None:
                    layout=layout_key(zip(buses,mw))
                    y=key(layout)
                    found=state["layouts"].setdefault(y,dict(layout=layout,sources=[]))
                    found["sources"].append(f"robust {label} iteration {i}")
                else:
                    y=None
                proposals[label]=y,meta
        checkpoint(state)
        all_fields(state,scenarios,list(dict.fromkeys(y for y,_ in proposals.values() if y)),workers)
        totals=summaries(state)
        for label,(y,meta) in proposals.items():
            t=tracks[label]
            old=t["incumbent"]
            objective="max_all" if t["mode"]=="minimax-regret" else "max_bill"
            # Missing exact cases cannot make a proposal appear to improve.
            accepted=(y is not None and totals[y]["cut"]==0 and totals[y]["full"]>0 and
                      (old is None or (totals[y]["unknown"]<=totals[old]["unknown"] and (
                          totals[y]["unknown"]<totals[old]["unknown"] or
                          totals[y][objective]<totals[old][objective]-2e6))))
            t["iterations"].append(dict(iteration=i,radius=t["radius"],reference=t["ref"],
                                        proposal=y,solver=meta,accepted=accepted,
                                        exact=totals.get(y),objective=objective))
            if accepted:
                t["incumbent"]=t["ref"]=y
            else:
                t["radius"]//=2
            print(f"Robust {label} i{i} {meta['status']} {y} accepted={accepted} "
                  f"checked={totals.get(y,{}).get('full','—')}",flush=True)
        checkpoint(state)
    log_progress("P3 robust exact checks ready",f"{sum(len(t['iterations']) for t in tracks.values())} solves, "
                 f"{len({t['incumbent'] for t in tracks.values() if t['incumbent']})} exact incumbents")
