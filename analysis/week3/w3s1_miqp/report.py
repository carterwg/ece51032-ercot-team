"""Produce the compact decision report and verify the exact CSV bytes."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from .inputs import ARTIFACT, HOURS, OUT, RELEASE, TEAM_RELEASE, TEAM_RULES
from .jobs import save_json


def verify(path):
    from ercot_game.csv_validator import validate_csv_submission
    args = [str(Path(sys.executable).with_name("ercot-game-check-csv")),
            "--file", str(path), "--artifact-dir", str(ARTIFACT), "--horizon", str(HOURS), "--json"]
    process = subprocess.run(args, text=True, capture_output=True, check=False, timeout=30)
    (OUT/"checker.log").write_text(process.stdout + process.stderr)
    course = json.loads(process.stdout)
    older_release = json.loads(TEAM_RELEASE.read_text())
    older_rules = json.loads(TEAM_RULES.read_text())
    cap = older_release["max_team_connection_capacity_mw"]
    assert cap == older_rules["max_team_connection_capacity_mw"]
    historical = validate_csv_submission(path, artifact_dir=ARTIFACT, horizon=HOURS,
                                         max_team_connection_capacity_mw=cap).as_json()
    result = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), course_exit=process.returncode,
                  course=course, historical_500mw=historical, course_release=RELEASE.name)
    save_json(OUT/"checker.json", result)
    if process.returncode or not course["valid"]:
        raise RuntimeError("recommended CSV failed the instructor CLI checker")
    return result


def split(layout):
    return ", ".join(f"{bus}×{mw}" for bus, mw in sorted(layout, key=lambda x: (-x[1], x[0])))


def fmt(stats, key, decimals=2, scale=1):
    return f"{stats[key]/scale:,.{decimals}f}" if key in stats else "—"


def table_row(row):
    return (f"| {row['key']} | {split(row['layout'])} | "
            f"{fmt(row,'bill_usd',3,1e6)} | {fmt(row,'points',3)} | {fmt(row,'rank',3)} | "
            f"{fmt(row,'first',1,.01)} | {row.get('worst','—')} | {fmt(row,'gap_usd',3,1e6)} | "
            f"{fmt(row,'worst_gap_usd',3,1e6)} | {'yes' if row['a1'] else 'no'} |")


def report(campaign_json, destination):
    data = json.loads(campaign_json.read_text())
    winner = data["winner"]
    pool, exact = data["pool"], data["exact"]
    trajectory = data["trajectory"]
    line = ["# W3S1 minimum-bill siting", ""]
    if winner:
        row = pool[winner]
        line += [f"**Recommendation:** {split(row['layout'])} MW, grid only "
                 f"([recommended.csv](recommended.csv)).", "",
                 f"Conditional expected bill **${row['bill_usd']/1e9:.4f}B**, expected rank points "
                 f"**{row['points']:.3f}/5**, P(1st) **{row['first']:.1%}**. "
                 "Team 07 received its full 1,500 MW in all three robustness fields.", ""]
        for label in ("A", "B"):
            finalist = next((r for r in pool.values() if label in r["sources"]), None)
            if finalist and "bill_usd" in finalist:
                gain = (finalist["bill_usd"]-row["bill_usd"])/1e6
                line += [f"- On the same retained fields, finalist {label} cost "
                         f"${finalist['bill_usd']/1e9:.4f}B. Winner saves ${gain:,.2f}M." if gain >= 0
                         else f"- On the same retained fields, finalist {label} cost "
                              f"${finalist['bill_usd']/1e9:.4f}B. Winner costs ${-gain:,.2f}M more."]
        line += [""]
    else:
        line += [f"Status: **{data['phase']}**. No gate-verified recommendation recorded yet."
                 if data["phase"] != "finished" else
                 "**No recommendation.** No checked layout passed all gate checks.", ""]
    line += [
        "This is a conditional simulation against fixed rival CSVs, not observed instructor feedback or a "
        "forecast of the actual class. The W3S1 brief, instructor checker and representative release use "
        "1,500 MW. The distinct historical team release and its rules specify 500 MW. The bid here is "
        "not valid under that 500 MW configuration. No files were uploaded.", "",
        "## Full-award screen", "",
        "Fields were tested at finalist B by solving the course DCOPF at full award. Infeasibility on one "
        "representative day proves allocation is required. Kept priors were globally renormalized without "
        "redistributing mass to removed families. The head-to-head manifest has no copier entries, so the "
        "three explicit full-bid-copy fields came from the predecessor brute-force campaign.", "",
        "| Retained field | Prior | Conditional weight |",
        "|---|---:|---:|",
    ]
    for name, weight in data["weights"].items():
        line.append(f"| {name} | {data['prior_weights'][name]:.4f} | {weight:.4f} |")
    line += [""]
    dropped = [name for name, row in data["screening"].items() if row["status"] == "infeasible"]
    if dropped:
        line += [f"**Dropped for A1 ({len(dropped)}):** " + ", ".join(
            f"`{n}` (day {data['screening'][n]['day']})" for n in dropped) + ".", ""]
    unresolved = sorted(set(data["prior_weights"])-set(data["screening"]))
    if unresolved:
        line += ["**Unresolved screen:** " + ", ".join(unresolved) + ".", ""]
    heading = ["| Layout key | Bus×MW | Bill ($M) | Rank points | Mean rank | P(1st) % | Worst rank | Mean gap to top ($M) | Max gap ($M) | A1 |",
               "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    line += ["## Exact course-evaluator comparison", "",
             "The supplied historical head-to-head means were A $1.748B and B $1.733B. "
             "Those means use a different set of fields and weights. The table uses identical fields and weights for all layouts. "
             "Scores, ranks and bills come from the official W3S1 batch evaluator, including rival equipment costs.", ""]
    if pool:
        line += heading + [table_row(row) for row in pool.values()] + [""]
        line += ["Pool sources (one lowest-bill accepted incumbent per K and β, plus A and B):", ""]
        line += [f"- `{ident}` — " + ", ".join(row["sources"]) for ident, row in pool.items()]
        line += [""]
    other = {k: row for k, row in exact.items() if k not in pool}
    if other:
        line += ["Other exactly checked layouts (including rejected iterations):", ""] + heading
        line += [table_row(row) for row in other.values()] + [""]
    if data["gate"]:
        line += ["## Two-rival robustness gate", "",
                 "The top two layouts were checked first. If both failed, the check continued in rank order. "
                 "For each checked layout, both crowds were put on its largest site. For unseen anchors, "
                 "only the targeted bus IDs were changed in the matching head-to-head template. "
                 "Full award is required for Team 07, not for every rival.", "",
                 "| Layout | Field | Award MW | Min α | Rank | Scope |",
                 "|---|---|---:|---:|---:|---|"]
        for ident, gate in data["gate"].items():
            for name, row in gate["fields"].items():
                if row:
                    line += [f"| {ident} | {name} | {row['award_mw']:.3f} | {row['alpha']:.8f} | "
                             f"{row['rank']} | {row['scope']} |"]
                else:
                    line += [f"| {ident} | {name} | — | — | — | unresolved |"]
        line += [""]
    hosting_hits = sorted({b for step in trajectory for b in step["solver"].get("active", {}).get("hosting_grid_cap", [])})
    line += ["## MIQP and exact-bill trajectory", "",
             f"Used {len(data['candidate_buses'])} buses, 25 MW increments, a 50 MW minimum site size and "
             "H/1.3 hosting as an enforced surrogate safeguard. The design tests baseline and risk-averse variants "
             "for K = 3, 4, 6 and 15 from finalist B and the rival-09 location pattern. "
             "For K < 15 the rival-09 layout is only a linearization center until a feasible proposal is accepted.", "",
             "The surrogate uses course-batch LMPs at the reference and pure +100 MW finite differences "
             "on the equivalent reusable daily DCOPF. If +100 MW is infeasible, smaller positive steps are audited. "
             "Prices are clipped to the instructor's [$0, $5,000] settlement range. Storage is redispatched "
             "on every probe. New accepted references refresh columns for every area with a changed site. "
             "Exact scores use the separate batch solver, whose degenerate optimal duals can differ from the reusable LP. "
             "The acceptance threshold is an exact mean-bill improvement greater than $2M with all retained fields still full.", "",
             "Discrete hosting cap hit by any solved proposal: " + (", ".join(hosting_hits) if hosting_hits else "none") + ".", ""]
    if winner:
        source = next((s for s in pool[winner]["sources"] if any(t["model"] == s for t in trajectory)), None)
        baseline_won = source is None
        if baseline_won:
            line += ["The selected layout is a baseline, not an accepted new MIQP step.", ""]
            model_ids = {t["model"] for t in trajectory if t["accepted"]}
            source = next((s for row in pool.values() for s in row["sources"] if s in model_ids), None)
        chosen = next((t for t in trajectory if t["model"] == source), None)
        if chosen:
            m = chosen["solver"]
            active = m["active"]
            title = "Best-ranked MIQP challenger" if baseline_won else "Selected MIQP"
            line += [f"**{title}:** `{source}`, K={chosen['k']}, β={chosen['beta']:g}, "
                     f"R={chosen['radius']} MW. "
                     f"Solver {m['status']}, relative gap {m['mip_gap']:.3%}. "
                     f"PSD clipping removed {m['negative_eigenvalues']} negative eigenvalues below −1e−10 "
                     f"(minimum {m['min_eigenvalue']:.3g} $M/MW², correction Frobenius norm "
                     f"{m['psd_correction_frobenius']:.3g} $M/MW²).", "",
                     f"Active constraints — total {active['total_mw']} MW, site count {active['sites']}"
                     f"{' (binding)' if active['site_cap_active'] else ''}, trust bounds at "
                     f"{', '.join(active['trust_bound']) or 'none'}, 50 MW floor at "
                     f"{', '.join(active['min_site']) or 'none'}, discrete hosting at "
                     f"{', '.join(active['hosting_grid_cap']) or 'none'}, continuous hosting at "
                     f"{', '.join(active['hosting_continuous_cap']) or 'none'}.", "",
                     f"The chosen [model archive](models/{source}.npz) gives the ordered bus list, "
                     "c, raw and projected Q̄, per-scenario CVaR affine terms, weights, reference, and bounds. "
                     f"Human-readable [c vector](selected_c.csv) and [Q̄ matrix](selected_qbar.csv) use USD units.", ""]
            with np.load(OUT/"models"/f"{source}.npz") as coeff:
                _matrix_csv(OUT/"selected_c.csv", ("bus_id", "c_usd_per_mw"),
                            zip(coeff["buses"], coeff["c_million_per_mw"]*1e6))
                _matrix_csv(OUT/"selected_qbar.csv", ("bus_id", *coeff["buses"]),
                            ((b, *row) for b, row in zip(coeff["buses"], coeff["Qbar_psd_million_per_mw2"]*1e6)))
    if trajectory:
        line += ["| Track | Iter | R MW | Ref bill ($M) | Proposed bill ($M) | Proposal key | Solver | Acceptance |",
                 "|---|---:|---:|---:|---:|---|---|---|"]
        for t in trajectory:
            s = t["exact"] or {}
            line += [f"| {t['track']} | {t['iteration']} | {t['radius']} | {t['reference_bill_usd']/1e6:.3f} | "
                     f"{fmt(s,'bill_usd',3,1e6)} | {s.get('key','—')} | {t['solver']['status']} | "
                     f"{'accepted' if t['accepted'] else 'rejected'} |"]
        line += [""]
    if data["checker"]:
        c = data["checker"]
        line += ["## CSV verification", "", f"Course checker: **{'VALID' if c['course']['valid'] else 'INVALID'}**. "
                 f"SHA-256 `{c['sha256']}`. The separate 500 MW validation is "
                 f"**{'VALID' if c['historical_500mw']['valid'] else 'INVALID'}**. "
                 "See [checker.json](checker.json) and [checker.log](checker.log).", ""]
    if data["errors"]:
        line += ["## Incomplete checks and diagnostics", ""] + [f"- {e}" for e in data["errors"]] + [""]
    line += ["[Campaign state](campaign.json) records every proposed layout. Per-field scoring, "
             "rival identity and margins are in `exact/<layout key>/<field>.json`. "
             "Full-award proofs and numerical finite differences are in `screen/` and `sensitivities/`.", ""]
    destination.write_text("\n".join(line))


def _matrix_csv(path, header, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)
