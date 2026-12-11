"""Full course allocation checks for the shortlist and the final gates."""
from collections import defaultdict,deque
from concurrent.futures import ThreadPoolExecutor,as_completed
import csv
from datetime import datetime
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from contextlib import redirect_stdout

from ..w3s1_miqp.inputs import ARTIFACT, BRUTE, HEAD, HEADER, ROOT, TEAM, read_csv, rival_files
from ..w3s1_miqp.jobs import field_hash,key,save_json
from .workers import DET,gate_path,remaining

THRESHOLD=1499.9
BACKGROUNDS=("L0-0","L1-301","L1-313")
NEAR_FIELDS=("L1-301","L1-302","L1-305")


def course_child(bid,field):
    sys.path.insert(0,str(ROOT/"analysis/week3"))
    import w3s1_campaign as course
    import ercot_game.batch_evaluation as api
    orig = api.evaluate_csv_batch
    capture = {}
    def wrapped(*a,**kw):
        evaluation = orig(*a,**kw)
        projection = evaluation.projection_diagnostics
        capture.update(scope=evaluation.competition_scope,
                       fractions=dict(projection.site_fraction_by_team.get(TEAM,{})) if projection else {})
        return evaluation
    api.evaluate_csv_batch = wrapped
    try:
        with redirect_stdout(io.StringIO()) as stream:
            course.evaluation(Path(bid),Path(field),"economic")
        row = json.loads(stream.getvalue().splitlines()[-1])
    finally:
        api.evaluate_csv_batch = orig
    rows = read_csv(Path(bid))
    row.update(capture)
    row["award_by_bus"] = {r["bus_id"]:float(r["connection_capacity_mw"])*
                           capture["fractions"].get(r["site_id"],1.) for r in rows}
    if abs(sum(row["award_by_bus"].values())-row["our_award_mw"]) > .05:
        raise ValueError("cannot reconcile full-evaluator site allocations with total")
    print(json.dumps(row),flush=True)


def truth_job(item):
    inst, layout, field, stop, section = item
    import time
    before = time.monotonic()
    addr = DET/section/inst/f"{field.name}.json"
    sig = field_hash(field)
    if addr.exists():
        old=json.loads(addr.read_text())
        if old.get("field_sha256")==sig and old["status"] in ("verified-full","verified-cut"):
            return old
    time_limit=min(1800,remaining(stop)-5)
    base=dict(field=field.name,field_sha256=sig,layout_id=inst,original_field=str(field))
    if time_limit <= 0:
        return dict(base,status="unresolved",detail=f"{stop} phase cutoff")
    bid = DET/"bids"/inst/"team07_week3_sub1.csv"
    args=[sys.executable,"-B","-m",__name__,"--course-child",str(bid),str(field)]
    try:
        proc = subprocess.run(args,timeout=time_limit,capture_output=True,text=True,
                              env=os.environ|{"W3S1_STORAGE_SOLVER":"benders","W3S1_SOLVER_BACKEND":"gurobi",
                                              "OPENBLAS_NUM_THREADS":"1","VECLIB_MAXIMUM_THREADS":"1","OMP_NUM_THREADS":"1"})
        if proc.returncode:
            r=dict(status="unresolved",detail=(proc.stderr or proc.stdout)[-1800:])
        else:
            raw=json.loads(proc.stdout.splitlines()[-1])
            mw=float(raw["our_award_mw"])
            r=dict(status="verified-cut" if mw<THRESHOLD else "verified-full",
                   bill_usd=raw["our_energy_cost"],score_usd=raw["our_score"],rank=raw["our_rank"],
                   award_mw=mw,award_by_bus=raw["award_by_bus"],raw=raw)
    except subprocess.TimeoutExpired:
        r=dict(status="unresolved",detail=f"{time_limit:.0f}s timeout")
    except (ValueError,KeyError) as exc:
        r=dict(status="unresolved",detail=f"{type(exc).__name__}: {exc}")
    r.update(base,runtime_s=time.monotonic()-before)
    save_json(addr,r)
    return r


def run_truth(items,workers,on_result):
    if not items:
        return
    with ThreadPoolExecutor(workers) as pool:
        pending={pool.submit(truth_job,item):item for item in items}
        for f in as_completed(pending):
            result=f.result()
            print(f"{pending[f][-1]} {result['layout_id']} {result['field']} {result['status']} "
                  f"{result.get('award_mw','—')}",flush=True)
            on_result(pending[f],result)


def add_truth(state,instance,field,result):
    state["truth"].setdefault(instance,{})[field]=result
    if result["status"] in ("verified-full","verified-cut"):
        state["cases"].setdefault(instance,{})[field]=dict(result,provenance="full course allocation")
    if result["status"]=="verified-cut":
        caps=state.setdefault("cut_caps",{})
        for bus,m in state["layouts"][instance]["layout"]:
            allocated=result["award_by_bus"][bus]
            if allocated+1e-6<m:
                entry=caps.get(bus,{})
                if allocated < entry.get("cap_mw",float("inf")):
                    caps[bus]=dict(cap_mw=allocated,field=field,layout=instance,request_mw=m)


def nearest_neighbor(anchor):
    known={"5358":"5279","6003":"6292","6161":"6056"}
    metrics={r["bus_id"]:r for r in read_csv(BRUTE/"bus_metrics_final.csv")}
    if anchor in known:
        return known[anchor],1
    area=metrics[anchor]["area"]
    graph=defaultdict(set)
    for r in read_csv(ARTIFACT/"branch_limits.csv"):
        if r.get("status","1") != "1":
            continue
        source,target=r["from_bus_id"],r["to_bus_id"]
        graph[source].add(target)
        graph[target].add(source)
    seen={anchor}
    q=deque([(anchor,0)])
    dists={}
    while q:
        bus,dist=q.popleft()
        if bus!=anchor and bus in metrics:
            r=metrics[bus]
            if r["area"]==area and float(r["hosting_mw"] or 0)>=1950:
                dists[bus]=dist
        for next_bus in graph[bus]-seen:
            seen.add(next_bus)
            q.append((next_bus,dist+1))
    if not dists:
        raise ValueError(f"No same-area ≥1950 MW hosting neighbor from {anchor}")
    pick=min(dists,key=lambda b:(dists[b],float(metrics[b]["lmp_500"] or "inf"),b))
    return pick,dists[pick]


def one_gate(anchor,background,neighbor):
    original=HEAD/"fields"/f"C1-{background.split('-')[1]}-nbr-{neighbor}"
    if original.is_dir():
        return original
    source=HEAD/"fields"/background
    target=DET/"gate_fields"/f"C1-{background}-nbr-{neighbor}-for-{anchor}"
    target.mkdir(parents=True,exist_ok=True)
    for path in rival_files(source):
        rows=read_csv(path)
        if rows[0]["team_id"]=="rival-09":
            rows=[dict(zip(HEADER,("rival-09","w3-s1-0001",neighbor,1500,0,0,0),strict=True))]
        with (target/path.name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=HEADER)
            w.writeheader()
            w.writerows(rows)
    return target


def gate_fields(layout):
    anchor=min(layout,key=lambda x:(-x[1],x[0]))[0]
    neighbor,hops=nearest_neighbor(anchor)
    result=[one_gate(anchor,b,neighbor) for b in NEAR_FIELDS]+[gate_path(anchor,b) for b in BACKGROUNDS]
    return result,dict(anchor=anchor,neighbor=neighbor,hops=hops)


if __name__=="__main__":
    assert sys.argv[1]=="--course-child"
    course_child(*sys.argv[2:])
