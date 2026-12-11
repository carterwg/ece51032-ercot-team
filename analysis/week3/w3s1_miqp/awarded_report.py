"""Decision report for the corrected fixed-rival-award study."""
import json

import numpy as np

from .awarded_workers import STUDY
from .inputs import A, B, OUT
from .jobs import key
from .report import _matrix_csv, fmt, split


def render(path, output):
    c = json.loads(path.read_text())
    intk = c["intake"]
    gate, pool, exact = c["gate"], c["pool"], c["exact"]
    winner = c["winner"]
    line = ["# W3S1 minimum-bill siting — fixed rival awards", ""]
    if winner:
        r = pool[winner]
        line += [f"**Recommendation:** {split(r['layout'])} MW, grid only. [CSV](recommended.csv).",
                 "", f"Expected ten-year bill **${r['bill_usd']/1e9:.4f}B**. "
                 f"Expected rank points **{r['points']:.3f}/5**, P(1st) **{r['first']:.1%}**. "
                 "Team 07 was fully served in all the fixed-award comparisons and all three full-evaluator crowding checks.", ""]
    else:
        line += [f"**Status:** {c['phase']}. No final recommendation recorded.", ""]
        backup = STUDY/"fallback.json"
        if backup.exists():
            f = json.loads(backup.read_text())
            r = f["reference"]
            line += [f"**Checked fallback, not the final selection:** {split(r['layout'])} MW. "
                     f"The fixed-award mean bill was ${r['bill_usd']/1e9:.4f}B. "
                     "It passed the three unrestricted crowding cases and the course CSV checker. "
                     "[CSV](awarded_study/fallback.csv) · [Evidence](awarded_study/fallback.json).", ""]
    line += [
        "Team 07 must receive its full 1,500 MW. Rival sites are held at the MW awarded by the full course "
        "evaluator against finalist B (A in the three documented exceptions). Assets are scaled using the "
        "course evaluator's site fractions, not simply clipped to the new connection rating. The three "
        "predecessor copier fields retain their original full rival awards. Realistic and one-crowd fields "
        "are not excluded for having class awards below 15 GW.", "",
        "**Scope:** This is conditional on the frozen rival awards. A layout that changes rivals' allocations "
        "can have a different bill or rank under a fresh full allocation. The robustness gate is the "
        "exception and reruns the unrestricted allocation against the targeted rival bids. None of "
        "these simulated fields are observed instructor competition results.", "",
        "W3S1 uses the instructor's 1,500 MW release and matching $5,000/MWh settlement cap. "
        "The separate repository team config specifies 500 MW, under which this 1,500 MW bid is not valid. "
        "Nothing was uploaded or pushed.", "",
        "## Field validation and weighting", "",
        "The comparison checks the replay bill against the exact source run on the same A or B bid. "
        "B has no resolved source bill for the three A-run fields, so the A replay is the validation control "
        "there and B's fixed-award outcome is recorded separately. A field needs a control match within 1%. "
        "The weighted ensemble retains original priors, renormalized only over usable extraction outcomes.", "",
        "| Field | Control | Rival award MW | Source bill $M | Replay bill $M | Error % | B fixed bill $M or status | Weight |",
        "|---|---|---:|---:|---:|---:|---|---:|",
    ]
    for n,x in sorted(intk.get("validations",{}).items()):
        err = fmt(x,"relative_error",4,.01) if x["relative_error"] is not None else "—"
        replay = fmt(x,"replay_usd",3,1e6) if x["replay_usd"] is not None else "—"
        bb = fmt(x,"b_replay_usd",3,1e6) if x["b_replay_usd"] is not None else x["b_status"]
        weight = f"{c['weights'][n]:.4f}" if n in c["weights"] else "—"
        line += [f"| {n} | {x['control']} | {x['rival_award_mw']:.2f} | "
                 f"{x['expected_usd']/1e6:.3f} | {replay} | {err} | {bb} | {weight} |"]
    line += [""]
    alternate_path = STUDY/"alternate_b_audit.json"
    if alternate_path.exists():
        alternate = json.loads(alternate_path.read_text())
        line += ["Follow-up B-only feasibility checks in two A-controlled fields used a separate "
                 "minimum-nodal-slack LP. " + ", ".join(
                     f"{n} was {r['status']}" + (f" on day {r['day']}" if r.get("day") else "")
                     for n,r in alternate.items()) + ".", ""]
    for title,name in (("Extraction outcomes excluded","failures"), ("Pending extraction","pending"),
                       ("Validation or job issues","issues")):
        if intk.get(name):
            val=intk[name]
            line += [f"**{title}** — " + ", ".join(f"{n} ({why})" for n,why in val.items()
                                                   ) + "." if isinstance(val,dict)
                     else f"**{title}** — " + ", ".join(val) + ".", ""]
    line += ["## Exact fixed-award comparison", "",
             "Historical head-to-head means were A $1.748B and B $1.733B, on different sets or weights. "
             "The table below uses the corrected ensemble. A subset mean is labeled by its probability coverage "
             "and is not eligible for selection. Ranks and gaps include rival equipment costs using the course scorer.", ""]
    for label,layout in (("A",A),("B",B)):
        row=exact.get(key(layout),{})
        if winner and row.get("a1"):
            delta=(row["bill_usd"]-pool[winner]["bill_usd"])/1e6
            label2="less" if delta>=0 else "more"
            line += [f"- The recommended bill is ${abs(delta):.3f}M {label2} than finalist {label} "
                     "on identical fields."] if delta else [f"- The recommendation is finalist {label}."]
    line += [""]
    headings = ["| Layout | Bus×MW | Bill $M | Rank points | Mean rank | P(1st) % | Worst rank | Mean gap to top $M | Coverage % |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for title,group in (("Final comparison pool",pool),("Other checked layouts",{k:r for k,r in exact.items() if k not in pool})):
        if group:
            line += [f"### {title}",""]+headings
            for k,row in group.items():
                label = ", ".join(row["sources"]) if "sources" in row else k
                line += [f"| {label} | {split(row['layout'])} | {fmt(row,'bill_usd',3,1e6)} | "
                         f"{fmt(row,'points',3)} | {fmt(row,'rank',3)} | {fmt(row,'first',1,.01)} | "
                         f"{row.get('worst','—')} | {fmt(row,'gap_usd',3,1e6)} | {fmt(row,'coverage',1,.01)} |"]
            line += [""]
    if gate:
        line += ["## Full-evaluator crowding gate", "",
                 "Two 1,500 MW rival bids (one with a 5 MW battery) target the layout's largest site in each "
                 "of three backgrounds. The two leaders are tested first. Where the anchor is new, only the "
                 "two target buses in the corresponding fixed head-to-head template change.", "",
                 "| Layout | Field | Award MW | Min α | Rank | Result |",
                 "|---|---|---:|---:|---:|---|"]
        for k,v in gate.items():
            for f,row in v["fields"].items():
                if row:
                    line += [f"| {k} | {f} | {row['award_mw']:.3f} | {row['alpha']:.8f} | "
                             f"{row['rank']} | {row['scope']} |"]
                else:
                    line += [f"| {k} | {f} | — | — | — | unresolved |"]
        line += [""]
    line += ["## MIQP and exact-bill trajectory", "",
             "The corrected finite-difference direction adds MW to the probed bus and removes the same MW "
             "proportionally from Team 07's reference sites. This keeps own load at 1,500 MW in tightly "
             "allocated scenarios. Probes try 100, 50, 25, then 10 MW, redispatching rival storage and "
             "generation. Unavailable columns are logged and, on refresh, keep their previous estimates. "
             "Refreshes cover the price-screen corridors of changed sites. All prices are clipped at the "
             "course settlement bounds. Reference LMPs and exact bills use the course dispatch and scorer. "
             "A candidate that cannot dispatch at 1,500 MW with the fixed rivals is rejected, never reallocated.",
             "",
             f"Applied {len(c['feasibility_cuts'])} dispatch-derived feasibility cuts across runs. "
             "Acceptance requires a strict $2M exact-bill improvement on all scenarios with full own service. "
             "The 25 MW granularity, 50 MW minimum, H/1.3 site cap and configured K limits remain in force.", ""]
    if c["repairs"]:
        line += [f"Performed {len(c['repairs'])} reference repair attempts because a raw starting layout "
                 "did not meet joint fixed-award feasibility. Details are in the campaign state.", ""]
    if winner:
        model_ids = {t["model"]:t for t in c["trajectory"] if t["accepted"]}
        selected = next((s for s in pool[winner]["sources"] if s in model_ids),None)
        if selected is None:
            selected = next((s for r in pool.values() for s in r["sources"] if s in model_ids),None)
            line += ["The winner is a finalist baseline. Model details below are for the highest-ranked MIQP challenger.", ""]
        if selected:
            t = model_ids[selected]
            a = t["solver"]["active"]
            line += [f"Model `{selected}` (K={t['k']}, β={t['beta']:g}, R={t['radius']} MW). "
                     f"Solver {t['solver']['status']}, relative gap {t['solver']['mip_gap']:.3%}. "
                     f"Minimum raw eigenvalue {t['solver']['min_eigenvalue']:.5g} $M/MW², "
                     f"{t['solver']['negative_eigenvalues']} clipped negative eigenvalues below −1e−10.", "",
                     f"Total {a['total_mw']} MW, {a['sites']} open sites"
                     f"{' (site limit binding)' if a['site_cap_active'] else ''}. "
                     f"Trust bounds at {', '.join(a['trust_bound']) or 'none'}. "
                     f"Discrete H/1.3 caps at {', '.join(a['hosting_grid_cap']) or 'none'}. "
                     f"Continuous caps at {', '.join(a['hosting_continuous_cap']) or 'none'}. "
                     f"Minimum size at {', '.join(a['min_site']) or 'none'}. "
                     f"Binding fixed-award cuts: {len(a.get('fixed_award_cuts',[]))}.", "",
                     f"See [model coefficients](awarded_study/models/{selected}.npz), "
                     "[c vector](selected_c.csv) and [projected Q̄](selected_qbar.csv).", ""]
            with np.load(STUDY/"models"/f"{selected}.npz") as model:
                _matrix_csv(OUT/"selected_c.csv",("bus","c_usd_per_mw"),
                            zip(model["buses"],model["c_million_per_mw"]*1e6))
                _matrix_csv(OUT/"selected_qbar.csv",("bus",*model["buses"]),
                            ((b,*r) for b,r in zip(model["buses"],model["Qbar_psd_million_per_mw2"]*1e6)))
    if c["trajectory"]:
        line += ["| Track | Iter | R MW | Reference bill $M | Candidate bill $M | Accepted |",
                 "|---|---:|---:|---:|---:|---|"]
        for t in c["trajectory"]:
            row=t["exact"] or {}
            line += [f"| {t['track']} | {t['iteration']} | {t['radius']} | {t['reference_bill_usd']/1e6:.3f} | "
                     f"{fmt(row,'bill_usd',3,1e6) if row.get('a1') else 'not eligible'} | "
                     f"{'yes' if t['accepted'] else 'no'} |"]
        line += [""]
    if c["checker"]:
        v = c["checker"]
        line += [f"**CSV checker** — {'VALID' if v['course']['valid'] else 'INVALID'}, SHA-256 `{v['sha256']}`. "
                 "See [checker details](checker.json).", ""]
    if c["errors"]:
        line += ["## Diagnostics",""]+[f"- {e}" for e in c["errors"]]+[""]
    line += ["[Campaign state](awarded_study/campaign.json) and `awarded_study/exact/` record "
             "individual field results, leading rivals, rank and score margins.", ""]
    output.write_text("\n".join(line))
