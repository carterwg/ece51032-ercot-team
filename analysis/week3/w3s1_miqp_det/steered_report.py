"""Publish the cross-first deliverables and verify any suggested study CSV."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from ..w3s1_miqp.inputs import ARTIFACT,HOURS,RELEASE,TEAM_RELEASE,TEAM_RULES,layout_key,write_bid
from ..w3s1_miqp.jobs import key,save_json
from .workers import DET


def million(v):
    return "—" if v is None else f"{v/1e6:,.3f}"


def sites(l):
    return ", ".join(f"{b}×{m}" for b,m in sorted(l,key=lambda x:(-x[1],x[0])))


def gate_status(st,k):
    records=st["gates"].get(k,{})
    if not records:
        return "not tested" if k not in st.get("gate_targets",[]) else "unresolved"
    counts=Counter(r["status"] for r in records.values())
    return (f"PASS {counts['verified-full']}/6" if counts["verified-full"]==6 else
            f"FAIL ({counts['verified-cut']} confirmed cut{'s' if counts['verified-cut']!=1 else ''})" if counts["verified-cut"] else
            f"incomplete ({counts['verified-full']}/6 full)")


def matched(st,k,b):
    from .steered import full
    l,r=st["cases"].get(k,{}),st["cases"].get(b,{})
    common=[s for s in st["fields"] if full(l.get(s,{})) and full(r.get(s,{}))]
    if not common:
        return None,0
    return sum(l[s]["bill_usd"]-r[s]["bill_usd"] for s in common)/len(common),len(common)


def recommendation(st,stats,b):
    qualified=[]
    for k in st.get("gate_targets",[]):
        delta,n=matched(st,k,b)
        if (k!=b and delta is not None and delta<0 and stats[k]["cut"]==0
                and gate_status(st,k)=="PASS 6/6"):
            qualified.append((delta,k,n))
    return min(qualified) if qualified else None


def checker(k,layout):
    path=DET/"recommended.csv"
    write_bid(path,layout_key(layout))
    exe=Path(sys.executable).with_name("ercot-game-check-csv")
    result=subprocess.run([str(exe),"--file",str(path),"--artifact-dir",str(ARTIFACT),
                           "--horizon",str(HOURS),"--json"],capture_output=True,text=True,timeout=30)
    try:
        course=json.loads(result.stdout)
    except ValueError:
        course=dict(valid=False,stdout=result.stdout,stderr=result.stderr)
    from ercot_game.csv_validator import validate_csv_submission
    cap=json.loads(TEAM_RELEASE.read_text())["max_team_connection_capacity_mw"]
    assert cap==json.loads(TEAM_RULES.read_text())["max_team_connection_capacity_mw"]
    historical=validate_csv_submission(path,artifact_dir=ARTIFACT,horizon=HOURS,
                                        max_team_connection_capacity_mw=cap).as_json()
    record=dict(layout=k,course_release=RELEASE.name,course=course,exit_code=result.returncode,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),finalized_500mw=historical)
    save_json(DET/"recommendation_checker.json",record)
    if result.returncode or not course.get("valid"):
        path.replace(DET/"failed_recommendation.csv")
        return False
    return True


def finish(st,final=True,log_final=True):
    from .steered import A,B,checkpoint,log_progress,summaries
    stats=summaries(st)
    a,b=key(A),key(B)
    rec=recommendation(st,stats,b) if final else None
    if rec:
        change,k,n=rec
        if checker(k,st["layouts"][k]["layout"]):
            st["recommendation"]=dict(layout=k,matched_delta_usd=change,matched_fields=n)
        else:
            rec=None
    if final and not rec:
        st["recommendation"]=None
        p=DET/"recommended.csv"
        if p.is_file():
            p.replace(DET/"superseded_recommendation.csv")
    nt=len(st["fields"])
    seen=sum(len(v) for v in st["cases"].values())
    line=["# W3S1 cross-field siting and award verification",""]
    if rec:
        change,k,n=rec
        line += [f"**Recommend {sites(st['layouts'][k]['layout'])} for the 1,500 MW study.** "
                 f"It passed all six full-course checks, had no verified cuts, and saved "
                 f"${million(-change)}M versus B across {n} jointly checked full-award fields. "
                 "The generated CSV passed the 1,500 MW course checker.",""]
    elif final:
        line += ["**B stays.** No alternative has both six resolved full-award gate results, "
                 "zero verified scenario cuts, and a lower mean bill than B on the same checked fields. "
                 "No recommendation CSV was produced.",""]
    line += [f"Cross-matrix coverage is {seen}/{len(st['layouts'])*nt} layout–field cases over {nt} usable fields. "
             "This is a conditional 1,500 MW course simulation, not a valid bid under the repository’s separate "
             "500 MW release. No upload or changes to submissions.","",
             "## Decision table","",
             "| Role | Layout | Mean bill ($M) | Max L0-type regret ($M) | Max L1 regret ($M) | Max one-crowd regret ($M) | Full award | Verified scenario cuts | Unverified | Six-field gate |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    detail=[]
    for role,k in (("A",a),("B",b),("Best robust",st.get("best_robust")),("Best mean bill",st.get("best_mean"))):
        if not k or k not in stats:
            line.append(f"| {role} | unresolved | — | — | — | — | — | — | — | — |")
            continue
        r=stats[k]
        rg=r["max_regret"]
        line.append(f"| {role} | {sites(st['layouts'][k]['layout'])} | {million(r['mean'])} | {million(rg.get('L0'))} | "
                    f"{million(rg.get('L1'))} | {million(rg.get('Crowd'))} | {r['full']}/{nt} | {r['cut']} | "
                    f"{r['unknown']} | {gate_status(st,k)} |")
        if k!=b:
            diff,n=matched(st,k,b)
            if diff is not None:
                detail.append(f"- {role} minus B on {n} mutually full fields: ${million(diff)}M.")
    line += ["","The full-award count combines feasible frozen dispatch and independently verified awards. "
             "Mean bill uses only those cells. Regret uses the best exact bill found in each full-award "
             "field. For a verified cut, regret is the full-award benchmark score minus the layout’s actual score "
             "so the lost award is not rewarded as a low energy bill. Unresolved cells have no regret. "
             "The maximum over field types gives equal standing to L0-type (L0-0 plus the three L3 copies), "
             "L1, and one-crowd fields.","",*detail,"",
             "## Award truth and six-field gates",""]
    for k in st.get("shortlist",[]):
        r=st["truth"].get(k,{})
        if r:
            line.append(f"- Shortlist `{k}`: "+", ".join(f"{s} {x['status']}"+
                    (f" ({x['award_mw']:.3f} MW)" if "award_mw" in x else "") for s,x in sorted(r.items())))
    if not st["truth"]:
        line.append("No originally unverified shortlist cases have a completed full-evaluator check yet.")
    for k in st.get("gate_targets",[]):
        details=st.get("gate_details",{}).get(k,{})
        line.append(f"- Gate `{k}` ({gate_status(st,k)}), anchor {details.get('anchor','—')}, "
                    f"one-crowd neighbor {details.get('neighbor','—')}.")
        for name,r in st["gates"].get(k,{}).items():
            mw=f" · {r['award_mw']:.3f} MW" if "award_mw" in r else ""
            line.append(f"  - {name} — {r['status']}{mw}")
    if st.get("cut_caps"):
        line += ["","Confirmed per-bus caps enforced in P3: "+
                 ", ".join(f"{x} ≤ {v['cap_mw']:.3f} MW ({v['field']})" for x,v in sorted(st["cut_caps"].items()))+"."]
    line += ["","## Robust MIQCPs","",
             "| Objective | Iteration | Initial radius (MW) | Solver status/gap | Proposal | Full fields | Verified cuts | Accepted |",
             "|---|---:|---:|---|---|---:|---:|---|"]
    for label,t in st["robust"].items():
        for r in t["iterations"]:
            m=r["solver"]
            q=r.get("exact") or {}
            sl=m["status"]+(f" / {m['mip_gap']:.2%}" if "mip_gap" in m else "")
            line.append(f"| {label} | {r['iteration']} | {r['radius']} | {sl} | {r['proposal'] or '—'} | "
                        f"{q.get('full','—')} | {q.get('cut','—')} | {'yes' if r['accepted'] else 'no'} |")
    incumbents=sorted({(t["k"],t["incumbent"]) for t in st["robust"].values() if t["incumbent"]})
    if incumbents:
        line += ["","Incumbents after exact checks:"]
        for size,k in incumbents:
            r=stats[k]
            line.append(f"- K={size}, {sites(st['layouts'][k]['layout'])}. "
                        f"Worst verified or frozen-full bill ${million(r['max_bill'])}M, "
                        f"maximum regret ${million(r['max_all'])}M.")
    used=set()
    for t in st["robust"].values():
        for m in t.get("models",{}).values():
            for target,entry in m.items():
                borrowed=tuple(sorted({r["field"] for r in entry["gamma_sources"] if r["field"]!=target}))
                if borrowed:
                    used.add((target,borrowed))
    if used:
        line += ["","Borrowed Gamma columns (nearest available background): "+
                 "; ".join(f"{s} ← {', '.join(src)}" for s,src in sorted(used))+".",""]
    line += ["","## Scope and evidence","",
             "The fast path holds rival sites at the full evaluator’s A/B-run awards and uses the course dispatch "
             "matrices and scoring. Rival allocations may change when Team 07 relocates. A failed frozen dispatch "
             "is **unverified-cut**, not a cut. Only full-evaluator awards below 1,499.9 MW count as cuts. "
             "The gate uses three candidate-specific same-area neighbor fields and three two-rival anchor fields.","",
             "Excluded because award extraction had no successful result: "+", ".join(st["excluded"])+".","",
             "[Bill, rank, regret and award matrix](matrix.csv) · [Reference bill validation](reference_validation.csv) · "
             "[State and solver evidence](cross_state.json) · [Milestones](progress.txt)",""]
    dest=DET/"report.md"
    temp=dest.with_suffix(".steered.tmp")
    temp.write_text("\n".join(line))
    temp.replace(dest)
    checkpoint(st)
    if final and log_final:
        log_progress("Final report ready",f"{seen} cells, recommendation "+("validated" if rec else "none; B stays"))
