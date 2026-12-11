"""Publish the wide cross-evaluation matrix and an auditable Markdown report."""
from collections import Counter
import csv
import os

from ..w3s1_miqp.inputs import A, B
from ..w3s1_miqp.jobs import key
from .workers import DET, OUT, study_full


def full(r):
    return study_full(r)


def layout_text(layout):
    return ", ".join(f"{b}×{m}" for b,m in sorted(layout, key=lambda x:(-x[1],x[0])))


def usd(value):
    return f"{value/1e6:,.3f}" if value is not None else "—"


def labels(data):
    sources = {k:list(v) for k,v in data["extra"].items()}
    for k, val in ((key(A),"A"),(key(B),"B")):
        sources.setdefault(k, []).append(val)
    for group, prefix in (("scenario_winners","scenario"),("robust_winners","robust")):
        for name, row in data[group].items():
            sources.setdefault(row["key"],[]).append(f"{prefix} {name}")
    return {k:sorted(set(v)) for k,v in sources.items()}


def publish(data, destination=DET):
    scenarios = list(data["weights"])
    sources = labels(data)
    exact = data["exact"]
    best = {}
    for s in scenarios:
        rows = [(r["bill_usd"], k) for k,v in exact.items() if full(r := v["cases"].get(s))
                and (len(v["layout"]) <= 6 or k in sources)]
        if rows:
            best[s] = min(rows)

    def row_status(r):
        return "full" if full(r) else (r or {}).get("scope", "unchecked")

    comparison, matrix = {}, []
    for k, sources_k in sources.items():
        row = exact.get(k)
        if row is None:
            continue
        layout, cases = row["layout"], row["cases"]
        entry = dict(layout_id=k, sources="; ".join(sources_k), layout=layout_text(layout))
        for s in scenarios:
            r = cases.get(s)
            ok = full(r)
            entry[f"{s}_status"] = row_status(r)
            entry[f"{s}_bill_usd"] = r["bill_usd"] if ok else ""
            entry[f"{s}_rank"] = r["rank"] if ok else ""
            entry[f"{s}_regret_usd"] = r["bill_usd"]-best[s][0] if ok and s in best else ""
        matrix.append(entry)
        if scenarios and all(full(cases.get(s)) for s in scenarios):
            bills = [cases[s]["bill_usd"] for s in scenarios]
            comparison[k] = dict(
                layout=layout, maximum=max(bills), regret=max(cases[s]["bill_usd"]-best[s][0] for s in scenarios),
                mean=sum(bills)/len(bills), weighted=sum(cases[s]["bill_usd"]*data["weights"][s] for s in scenarios),
                ranks=[cases[s]["rank"] for s in scenarios], sources=sources_k)
    header = ["layout_id", "sources", "layout"] + [
        f"{s}_{measure}" for s in scenarios for measure in ("status","bill_usd","rank","regret_usd")]
    dest = destination / "matrix.csv"
    tmp = dest.with_suffix(f".{os.getpid()}.tmp")
    with tmp.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=header)
        writer.writeheader()
        writer.writerows(matrix)
    tmp.replace(dest)

    lines = ["# W3S1 deterministic and robust siting", "", "## Robust layouts", "",
             f"Run status: **{data['phase']}**. Computation cutoff: {data['cutoff_et']} Eastern.", "",
             "This is a conditional **1,500 MW** experiment using the representative course release and its matching evaluator. "
             "It does not produce a valid bid under the repository’s separate finalized 500 MW release. "
             "No uploads or changes to submissions.", ""]
    if data.get("standby"):
        lines += ["This one-worker recovery uses the extraction reference or a shared, exact-verified "
                  "six-site reference with cached sensitivities. It retains the extraction reference "
                  "as an incumbent when it meets the site cap.", ""]
    if data["robust_winners"]:
        lines += ["All bills and regrets below are in $M of ten-year present value. "
                  "The robust acceptance objective uses the frozen task-1 baseline. Matrix regret uses the best eligible "
                  "exact bill found by the end of cross-evaluation, which can be lower.", "",
                  "| Robust objective | K | Layout | Frozen objective | Worst bill | Max matrix regret | Mean bill | Gate |",
                  "|---|---:|---|---:|---:|---:|---:|---|"]
        for name, r in data["robust_winners"].items():
            k = r["key"]
            m = comparison.get(k, {})
            gates = data["gates"].get(k, {})
            statuses = [x["status"] for x in gates.values()]
            status = ("pass 3/3" if statuses.count("pass") == 3 else
                      "cut" if "cut" in statuses else
                      f"{statuses.count('pass')}/3, unresolved" if k in data["robust_gate_targets"].values()
                      else "not gated")
            lines.append(f"| {r['model_mode']} | {r['k']} | {layout_text(r['layout'])} | "
                         f"{usd(r['objective_usd'])} | {usd(m.get('maximum'))} | {usd(m.get('regret'))} | "
                         f"{usd(m.get('mean'))} | {status} |")
    else:
        lines += ["No robust finalist has been exactly validated yet."]
    lines += ["", "### Full-evaluator crowding gate", ""]
    if data["robust_gate_targets"]:
        for mode, k in data["robust_gate_targets"].items():
            checks = data["gates"].get(k,{})
            r = next(r for r in data["robust_winners"].values() if r["key"] == k)
            lines.append(f"- **{mode}** ({layout_text(r['layout'])})")
            for bg in ("L0-0","L1-301","L1-313"):
                g = checks.get(bg,{})
                mw = f", {g['award_mw']:.3f}/1500 MW" if "award_mw" in g else ""
                lines.append(f"  - {g.get('field',bg)} — {g.get('status','pending')}{mw}")
        passed = [k for k,results in data["gates"].items() if sum(r["status"] == "pass" for r in results.values()) == 3]
        lines += ["", "The gate requires our full award, not full awards for all rivals. "
                  "A timeout or evaluator error is unresolved, not a cut. "
                  + ("The 3/3 results above qualify only as 1,500 MW simulation results."
                     if passed else "No target has cleared all three checks.")]
    else:
        lines.append("No completed gate target yet.")
    lines += ["", "## Exact comparison", ""]
    if comparison:
        for f,label in (("regret","Lowest maximum matrix regret"),("maximum","Lowest worst-case bill"),
                        ("mean","Lowest unweighted average bill"),("weighted","Lowest prior-weighted average bill")):
            value = min(m[f] for m in comparison.values())
            tied = [m for m in comparison.values() if abs(m[f]-value) <= 1.0]
            picks = " / ".join(layout_text(m["layout"]) for m in tied)
            lines.append(f"- {label} — **{usd(value)}M** at {picks}. This is a matrix comparison, not a gate recommendation.")
        lines += ["", "| Layout source | Layout | Worst bill | Max regret | Mean bill | Weighted bill | Rank range |",
                  "|---|---|---:|---:|---:|---:|---|"]
        for k,m in sorted(comparison.items(), key=lambda kv:(kv[1]["regret"],kv[0])):
            ranks = m["ranks"]
            lines.append(f"| {', '.join(m['sources'])} | {layout_text(m['layout'])} | {usd(m['maximum'])} | "
                         f"{usd(m['regret'])} | {usd(m['mean'])} | {usd(m['weighted'])} | {min(ranks)}–{max(ranks)} |")
    lines += ["", f"Expected-value campaign last read: {data['expected_study'].get('phase') or 'not yet read'}. "
              f"Recorded gate winner: `{data['expected_study'].get('winner') or 'none available'}`. "
              "The head-to-head historical A/B means ($1.748B/$1.733B) used a different field mix. "
              "The exact comparison above uses one common set of retained fields.", ""]
    incomplete = [e["layout_id"] for e in matrix if e["layout_id"] not in comparison]
    if incomplete:
        lines += [f"Incomplete or not A1 in the matrix: {', '.join(incomplete)}. "
                  "Only complete A1 rows are eligible for the aggregate comparisons.", ""]
    peers = {key(A):"A",key(B):"B"}
    parent_winner = data["expected_study"].get("winner")
    if parent_winner:
        peers.setdefault(parent_winner,"Expected-value gate winner")
    else:
        for k,names in sources.items():
            if any(n.startswith("expected-value") for n in names):
                peers.setdefault(k,"Expected-value provisional")
    pairwise = []
    for winner in dict.fromkeys(data["robust_gate_targets"].values()):
        if winner not in exact:
            continue
        our = exact[winner]["cases"]
        for peer,name in peers.items():
            if peer not in exact or peer == winner:
                continue
            other = exact[peer]["cases"]
            common = [s for s in scenarios if full(our.get(s)) and full(other.get(s))]
            if not common:
                continue
            ours = sum(our[s]["bill_usd"] for s in common)/len(common)
            theirs = sum(other[s]["bill_usd"] for s in common)/len(common)
            pairwise.append(f"| `{winner}` | {name} (`{peer}`) | {len(common)}/{len(scenarios)} | "
                            f"{usd(ours)} | {usd(theirs)} | {usd(ours-theirs)} |")
    if pairwise:
        lines += ["### Matched-field comparison with A, B and expected value", "",
                  "These comparisons use the same fields for both bids. A benchmark that loses full award "
                  "or is unresolved in any field is not eligible for the all-field rankings above.", "",
                  "| Robust layout | Benchmark | Fields | Robust average ($M) | Benchmark average ($M) | Robust minus benchmark ($M) |",
                  "|---|---|---:|---:|---:|---:|", *pairwise, ""]
    lines += ["## Deterministic optima and recurrence", "",
              "| Field | K | Best exact layout found | Exact bill ($M) | Start track |",
              "|---|---:|---|---:|---|"]
    recurrent = Counter()
    for name, r in data["scenario_winners"].items():
        s,_ = name.split("/")
        recurrent.update(b for b,_ in r["layout"])
        lines.append(f"| {s} | {r['k']} | {layout_text(r['layout'])} | {usd(r['objective_usd'])} | {r['track']} |")
    if recurrent:
        recur = ", ".join(f"{bus} ({n}/{len(data['scenario_winners'])})"
                          for bus,n in sorted(recurrent.items(), key=lambda pair:(-pair[1],pair[0])))
        lines += ["", f"Bus appearances across the field × K winners: {recur}."]
    if best:
        lines += ["", "| Field | Frozen task-1 best ($M) | Final matrix reference ($M) | Final layout key |",
                  "|---|---:|---:|---|"]
        for s,(val,k) in best.items():
            lines.append(f"| {s} | {usd(data['best_s_before_robust'].get(s))} | {usd(val)} | `{k}` |")
    lines += ["", "## Scenario scope and method", "",
              "Revised A1 requires full award for Team 07 only. Rival sites are fixed at what the full course evaluator "
              "awarded against finalist B or, where that extraction did not resolve, finalist A. "
              "Changing our sites may change rival allocations in the real game. The frozen-rival calculation does not "
              "capture that response. The C2 gate separately re-runs allocation on the original bids. "
              "All fields are simulated, not instructor observations.", "",
              "| Retained field | Conditional comparison weight |", "|---|---:|"]
    for s,w in data["weights"].items():
        lines.append(f"| {s} | {w:.6f} |")
    excluded = [(s,r) for s,r in data["fields"].items() if r["status"] != "full"]
    if excluded:
        lines += ["", "Fields not yet usable or excluded because extraction or validation did not resolve:"]
        lines += [f"- `{s}` — {r.get('proof', r['status'])}" for s,r in excluded]
    validation = data.get("validation",{})
    if validation:
        lines += ["", "### Frozen-award reference validation", "",
                  "The course scales connection, generation, storage power and storage energy by each site's "
                  "exact fraction. The extraction CSVs round connection MW and only cap equipment, so the replay "
                  "reconstructs the course plan from the original bids and exact fractions. "
                  "A-run fields are compared at A since the corresponding B-run award evidence did not resolve. "
                  "The three unchanged copier fields use the independent reusable-dispatch reference.", "",
                  "| Field | Reference | Course/reference bill ($M) | Replay bill ($M) | Relative error | Class award MW | Equipment sites reconciled |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for s,r in validation.items():
            err = f"{r['error_fraction']:+.3%}" if "error_fraction" in r else "—"
            mw = r.get("class_award_mw",r.get("replay_class_award_mw"))
            lines.append(f"| {s} | {r['our_bid']} | {usd(r.get('course_bill_usd'))} | {usd(r.get('replay_bill_usd'))} | "
                         f"{err} | {mw:,.1f} | {r.get('equipment_reconciled_sites',0)} |" if mw else
                         f"| {s} | {r['our_bid']} | {usd(r.get('course_bill_usd'))} | {usd(r.get('replay_bill_usd'))} | "
                         f"{err} | — | {r.get('equipment_reconciled_sites',0)} |")
    lines += ["", "The deterministic models put all mass on their own field and use the default beta of zero. "
              "The model uses scenario-specific course batch LMPs and finite differences of full-award dispatch "
              "with rival storage redispatched. In projected fields each probe offsets its bus increase by a "
              "proportional withdrawal from the reference sites, keeping the total at 1,500 MW. "
              "The four unchanged fields retain their pure forward-difference caches. "
              "The first step is 100 MW and smaller steps are tried if infeasible. "
              "On a move of the reference, changed-area columns are refreshed. Verified physical feasibility cuts "
              "from the shared awarded study are enforced where they do not contradict any exact feasible case. "
              "The robust models impose one convex quadratic epigraph constraint per retained field, subtracting "
              "the frozen best bill for regret only. The symmetric quadratic is PSD-projected per field. "
              "Trust-region centers move only for exact improvements above $2M. On rejection the per-bus radius "
              "halves. An exactly better feasible incumbent may still be retained without moving the center. "
              "The rival-09 start has 15 sites and is a linearization center, not a K=3 or K=6 incumbent. "
              "A solver 'optimal' status applies to the surrogate and its tolerance, not to the exact bilevel problem.", ""]
    if data["trajectory"]:
        lines += ["### Exact trust-region trajectory", "",
                  "| Track | Iter. | Radius MW | Proposal | Exact objective ($M) | Improved ($M) | Center moved | Solver / gap | Hosting cap hit |",
                  "|---|---:|---:|---|---:|---:|---|---|---|"]
        for r in data["trajectory"]:
            solver = r["solver"]
            gap = f" / {solver['mip_gap']:.3%}" if "mip_gap" in solver else ""
            cap = ", ".join(solver.get("active", {}).get("hosting_grid_cap", [])) or "—"
            lines.append(f"| {r['track']} | {r['iteration']} | {r['radius']} | {r['proposal_key'] or '—'} | "
                         f"{usd(r['proposal_objective_usd'])} | {usd(r['improvement_usd'])} | "
                         f"{'yes' if r['accepted'] else 'no'} | {solver['status']}{gap} | {cap} |")
    if data["errors"]:
        lines += ["", "### Unresolved work or execution errors", "", *[f"- {x}" for x in data["errors"]]]
    if data.get("verification"):
        audit = data["verification"]
        if audit["coefficient_sets"]:
            lines += ["", f"PSD audit: {audit['sets_with_negative_eigenvalues']}/{audit['coefficient_sets']} "
                      "scenario/reference matrices had negative eigenvalues below the numerical reporting threshold "
                      f"of −1e-10. The smallest raw eigenvalue was {audit['most_negative_eigenvalue']:.3g} $M/MW²."]
        lines += ["", "The matrix was reconciled against the exact case records. "
                  "The gate-target bid CSVs passed the 1,500 MW course checker and failed the finalized 500 MW check "
                  "as expected. [Verification details](verification.json)."]
    assets = "../" if destination != DET else ""
    lines += ["", f"[Matrix](matrix.csv) · [Campaign and model references](campaign.json) · "
              f"[Reference validation CSV]({assets}reference_validation.csv) · "
              f"[Coefficient audits]({assets}coefficients/) · [Extraction log]({assets}../rival_awards/extract.log). "
              "Frozen-award exact cases use the joint-dispatch path and course scorer without reallocating; gate cases "
              "use the uncropped evaluator with allocation enabled. "
              "cache provenance is included in campaign state. Regret references include every exact-checked "
              "A1-valid layout that either met the study’s six-site constraint or was a requested comparison row.", ""]
    target = destination / "report.md"
    tmp = target.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text("\n".join(lines))
    tmp.replace(target)
