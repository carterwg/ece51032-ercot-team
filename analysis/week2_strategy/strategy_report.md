# Team 7 Week 2 Strategy and Experiment Plan

**Prepared:** 2026-11-30  
**Target:** Week 2 Submission 1 first; Submission 2 after the real S1 outcome/base is available.  
**Team:** 7  
**Current status:** No Week 2 submission has been selected or uploaded.

## Executive recommendation

Use **500 MW at bus 6141 with 1 MW generation and no storage** as the current working candidate for Week 2 Submission 1, subject to a final check against the actual class instructions and the exact upload CSV. This is a **provisional, scenario-informed recommendation**, not a prediction or a plan already selected for submission.

Why this is the provisional choice:

- The new Week 2 solo full-evaluator run validates it under the current Week 2 rules and yields $18.2613B, only $2M below the grid-only solo score. In the solo case the generator was not dispatched, so it did not recover its capital charge there.
- In one calibrated but non-unique reconstruction of Week 1, the same 1 MW generation counterfactual at bus 6141 scored about $18.252B and received 499.742 MW, while the actual-like Team 7 plan was modeled at $17.930B and grid-only was modeled at 418.914 MW. The model reproduced the published aggregate to close tolerance, but it is still inferred and its generator operating cost differs from instructor feedback. Treat it as a useful sensitivity, not a class result.
- The candidate commits only $2M to generation, versus $332.6M of generator/storage capital in the Week 1 plan copy. It is a low-cost hedge to test against grid congestion.

If prioritizing solo score only, the grid-only plan scores $2M more in the new test. If prioritizing extra support under severe congestion, the 35 MW / 140 MWh battery is a reasonable alternative: its $49M capital charge is much lower than repeating the Week 1 equipment, and previous **synthetic** full-evaluator stress cases showed full admission for this equipment size in selected fields. There is not enough evidence to declare the battery alternative more robust in the real Week 2 field.

**Working CSV (validated and evaluated under actual Week 2 S1 rules for a solo-team scenario; not validated against the actual class competition):**

```csv
team_id,site_id,bus_id,connection_capacity_mw,generator_capacity_mw,storage_power_mw,storage_energy_mwh
7,w2s1-g1-6141,6141,500,1,0,0
```

Do not upload this automatically. Confirm the current portal's required team ID spelling, filename, and any instructor updates; the historical CSV uses `7`, but handoff notes warn that the portal may request a `team07` label.

## Timing and actionable rounds

The user supplied these deadlines: Week 2 Submission 1 on **December 3, 2026**, and Submission 2 on **December 6, 2026**. They were not verified in the repository; confirm them in the course portal.

Submission 1 is actionable now: the released Week 2 evaluator accepts a plan against the official representative base and does not require class or Week 1 carryover. Submission 2 is not ready for an actual class-wide evaluation. It requires the **Week 2 S1 hourly net-withdrawal carryover** (or a compatible official derived base-load artifact) and Team 7's selected W2S1 plan. Neither a selected Week 2 CSV nor the class-wide W2S1 output/base was present at inspection.

Week 1 is practice-only and is excluded from the final score. The four graded scores are W2S1 + W2S2 + W3S1 + W3S2. Every week starts from representative base load; Week 1 assets, dispatch, and score do not carry into Week 2. Within Week 2, S1 sites become fixed base-load additions for S2 and are not rescored or redispatched. S2 contains only new sites, with site IDs not reused from that team's Week 2 S1 file.

## What the repository does and the Week 2 workflow

This repository contains the team strategy tooling and the tracked instructor game subtree. The official pipeline is:

1. Make a seven-column, one-row-per-site CSV.
2. Validate it against the current scenario package and release.
3. Run the official batch evaluator jointly across submitted plans.
4. The evaluator validates plans, dispatches all 120 one-hour representative periods, allocates capacities if joint requests do not fit, and scores the teams.
5. For S2, first add Week 2 S1 hourly net withdrawals to the representative base and validate the derived base across all 120 periods.

Relevant paths:

- Active 500 MW release: `configs/rounds/finalized_release_500mw.json`
- Matching costs/allocation rules: `configs/scoring/dispatch_scoring_rules_500mw.json`
- Official workflow: `ercot-connection-game/docs/OFFICIAL_EVALUATION.md`
- Course evaluator: `ercot-connection-game/src/ercot_game/`
- Representative input: `ercot-connection-game/data/processed/activsg2000_representative_v1/`
- Team strategy framework: `src/team_strategy/`
- Prior competitive studies: `analysis/week1/week1_competition_sweep_report.md`, `analysis/week1/week1_followup_sweep_report.md`, `findings/Ten_teams_500_MW_comparison.md`, and the battery findings in `findings/`
- Archived real Team 7 W1S1 submission: `submissions/week1/team07_week1_sub1.csv`
- Current Week 2 submission folder: `submissions/week2/` contains only a placeholder note, no selected CSV.

The current finalized release—not old references in imported tutorial material or stale project notes—is authoritative. Some older material still states a 1,000 MW cap; the active team release and scoring rules specify **500 MW per team per submission**.

## Verified Week 2 rules and constraints

Verified from the released team configuration and scoring rules:

- 500 MW maximum total connection capacity per team per submission.
- 120 representative hourly periods; Week 2 energy purchases are not charged.
- Generator capacity may not exceed its site's connection capacity (`G <= C`).
- Storage power and energy must both be zero or both positive; positive storage must have `energy = 4 × power` (four hours).
- No separate maximum site count or distinct team-wide generator/storage capacity cap was found in the active release; each site must use a valid source bus ID and a unique, well-formed `site_id` within its CSV.
- When joint requests exceed what the grid can serve, site capacities (including assets) are scaled by allocation factors. The evaluator seeks maximum total served connection capacity and uses a fairness tie-break.
- Site capital cost: $25M/MW. Generator capital: $2M/MW. Generator operating cost uses the released piecewise $80/$150/$250 per MWh curve over 25%/50%/25% of capacity. Storage capital: $0.4M/MW plus $0.25M/MWh. Week 2 grid energy cost is disabled; generator operating charges are not the same as grid-energy charges. Storage has no operating charge and uses a daily exact-cycle boundary.
- Full evaluation uses the canonical 120-period representative package. The student preview is not a substitute for full storage dispatch or official scoring.

Week 2 S1 command pattern from the team repository root:

```powershell
python -m ercot_game.csv_validator --file <candidate.csv> --artifact-dir .\ercot-connection-game\data\processed\activsg2000_representative_v1 --json
python -m ercot_game.batch_cli run --submissions-dir <one-folder-per-team> --artifact-dir .\ercot-connection-game\data\processed\activsg2000_representative_v1 --rules .\configs\scoring\dispatch_scoring_rules_500mw.json --week 2 --submission-number 1 --workers 1 --solver-backend highs --output-mode full --output-dir <new-results-folder>
```

`team-strategy propose` can generate and validate a team candidate, but does not evaluate or upload it. S2 must use the official compatible `--base-load-from` result/artifact, not Week 1 output or a bus-capacity aggregate.

## Week 1 evidence and what is known about opponents

### Officially reported / directly observed

- Instructor-reported W1S1: 9 of 10 teams submitted; each requested 500 MW; 4,355.4 of 4,500 MW was allocated.
- Team 7's actual CSV was one 500 MW site at bus 6141 with 97 MW generation and 99 MW / 396 MWh storage.
- Team 7's instructor-reported result was rank 3 of 9, about $17.930B, with all 500 MW allocated.
- The public bus-level installation file has aggregate post-allocation capacities and no ownership, site IDs, or hourly generation/storage dispatch.

The most repeatable patterns in the aggregate—99 buses with 4.548 MW load/no assets, 23 with 19.998 MW and 1 MW generator, and large shared totals at 5131/6197—can inform scenarios, but cannot identify which team chose which bus. An older aggregate audit in `analysis/week1/aggregate_week1_s1_hosting/` predates clarification of column meanings; use the later professor-confirmed interpretation recorded in `notes/week1/saket_findings_after_w1s1_results.md` and `CLOUD_HANDOFF.md`. Even with that clarification, post-allocation capacities do not reveal hourly withdrawal.

### Inferred and synthetic opponent evidence

- The W1 public reconstruction in `analysis/w1s1_public_reconstruction/` fits the aggregate closely and reproduces reported score ordering, but its rival CSVs are inferred, not recovered. It is not uniquely identifying; its modeled Team 7 generator operating cost also differs from instructor feedback.
- The calibrated W1 counterfactual in `s1_36_case_audit.json` finds that a 1 MW generator at Team 7's 6141 site could have scored about $18.252B and placed first in that reconstructed field. The model gives only 499.742 MW, so this is a score/rank tradeoff under a scenario, not proof of actual performance.
- The W1 competition sweep used Team 7 plus seven copies of each tested plan. The follow-up sweep and ten-team campaigns use defined repeated-plan opponent fields. They are full-evaluator simulations, not actual submissions by classmates.
- No individual other-team W1 submission, actual opponent dispatch schedule, or Week 2 opponent plan is in the reviewed inputs. **No opponent CSVs were fabricated for this study.**

### Evidence category summary

| Category | What is available | How it is used |
|---|---|---|
| Instructor-reported | W1 class allocation totals and Team 7 rank/award | High-confidence historical facts, not forecasts |
| Team 7 measured | Actual W1S1 CSV and reported outcome; four new W2S1 solo tests | Direct results for stated plan and input scope |
| Reconstructed | One aggregate-calibrated W1 opponent field | Low-confidence sensitivity; no actual-roster claims |
| Synthetic | Copy-plan and defined rival stress studies | Helps choose sensitivity cases; cannot estimate opponent probabilities |
| Unknown | Individual rival plans/ownership/dispatch; all Week 2 opponent inputs/results | Prevents actual class-wide W2S1/S2 prediction |

## New Week 2 S1 experiments

### Method and validation

Four candidates were run independently through the official full evaluator with Week 2 rules, the released representative base, HiGHS, full output, and all 120 periods. Each candidate was first accepted by the canonical CSV validator. Every run accepted one team, rejected none, was valid and feasible, reported 100% service, and wrote 120 period dispatch records. No submission had to be projected in these single-team cases. Each full output (including input manifest/hash, leaderboard, diagnostics, evaluation JSON, dispatch, and `site_net_withdrawal.csv`) is preserved under `runs/week2_strategy/cases/`.

These are **solo reference runs**, not competitive allocation tests. Full precision, input hashes, dispatch totals, and paths are in `analysis/week2_strategy/candidate_results.csv`.

| Candidate | Assets | Score | Service | Site cost | Gen capex | Storage capex | Gen operating / grid-energy cost |
|---|---|---:|---:|---:|---:|---:|---:|
| Grid only at 6141 | none | $18.263287B | 100% | $12.5B | $0 | $0 | $0 / $0 |
| G1 at 6141 | 1 MW generator | $18.261287B | 100% | $12.5B | $2M | $0 | $0 / $0 |
| Battery35 at 6141 | 35 MW / 140 MWh battery | $18.214287B | 100% | $12.5B | $0 | $49M | $0 / $0 |
| Week 1 S1 plan copied to a new Week 2 site | 97 MW generator; 99 MW / 396 MWh battery | $17.930687B | 100% | $12.5B | $194M | $138.6M | $0 / $0 |

Each reported 4,380,000 MWh is the evaluator's served-load metric per represented year (500 MW × 8,760 hours), as defined in the scoring rules. These results have identical IT value; the solo score differences are exactly the capital costs shown. The 1 MW generator and the 97 MW generator both dispatched zero in these solo runs. The 35 MW battery charged and discharged 875 unweighted MWh-equivalent each, with SOC 0–140 MWh (mean 72.333 MWh); the 99 MW battery charged and discharged 2,382.057 unweighted MWh-equivalent each, with SOC approximately 0–396 MWh (mean 209.577 MWh). These representative-block sums are **not annualized**.

The Week 1 plan-copy result is not the actual Week 1 score: its W2 solo dispatch has zero generator operating cost, whereas the reported W1 result had a small generator charge. The copy was included only to measure Week 2 solo capital economics against alternatives.

### What the runs establish

- On the representative base with one team, all four 500 MW plans are valid, feasible, fully served, and yield no allocation/curtailment.
- In this solo scenario, connection-only maximizes score because the assets do not increase service; G1 costs $2M, the small battery $49M, and the copied W1 package $332.6M in capital.
- They do **not** establish crowd performance, actual class rank, actual allocation alpha, the best bus under unknown competition, or S2 outcome.

The earlier failed constant gross-load scenario derived from aggregate connection capacity is not used as a base or result. No hosting-capacity calculation was run on it.

## Recommendation and risks

For the deadline on December 3, use G1 at bus 6141 as a **working candidate** because it preserves nearly the grid-only solo score while offering a very low-cost generation hedge, and its inferred-field counterfactual is promising. Keep these alternatives in view:

1. **Grid-only at 6141** if the team decides to optimize the measured solo reference and accepts greater uncertainty under congestion.
2. **35 MW / 140 MWh battery at 6141** if allocation protection is prioritized and the team accepts the larger capex; support is only from prior selected synthetic stress fields.

Avoid automatically copying the Week 1 G97/P99 plan: it earned a full award in W1, but the W2 solo experiment shows $332.6M capital for no solo service increase, and the reconstructed field suggests a much cheaper plan may have scored better. Conversely, do not infer from one synthetic G1 result that 1 MW always protects 500 MW.

The recommendation is intentionally provisional because the real Week 2 opponent mix is unknown. If the class repeats the W1 high-load/congestion pattern, the decision could shift toward a modest asset hedge; if the actual evaluation is uncongested, grid-only is best in the measured solo case.

## Week 2 Submission 2 plan

Do not use the Week 1 public bus aggregate or any of the new solo S1 outputs as the actual Week 2 S2 base. W2S2 needs the actual Week 2 S1 `site_net_withdrawal.csv` or an official, compatible class-wide derived base and a validated 120-period artifact. None existed at inspection.

After W2S1:

1. Preserve the exact submitted Team 7 CSV and official W2S1 evaluator output.
2. Ask for the official S2 base-load artifact or sufficient per-period class-wide base data. Per-bus installation totals alone are not sufficient.
3. Build/validate the W2S2 base with the official workflow; require all 120 periods to pass.
4. Then test no more than three or four new-site W2S2 candidates against that official base. Ensure new S2 site IDs do not duplicate Team 7's W2S1 IDs. If no official compatible class base is available, mark actual-class S2 testing blocked rather than substituting a solo or Week 1 base.

No Week 2 S2 evaluator run was made. The S1 solo outputs' own `site_net_withdrawal.csv` files are not treated as actual class carryover.

## Reproducibility and worktree notes

- New experiment inputs: `runs/week2_strategy/inputs/`
- Full evaluator cases: `runs/week2_strategy/cases/{grid_only_6141,g1_6141,battery35_6141,w1s1_copy_6141}/results/`
- All runs used the finalized Week 2 rules, Week 2 Submission 1, representative package, HiGHS, full output, and 120 periods.
- No files in `submissions/` were changed. No synthetic opponent plan was run in this new experiment set. `analysis/run_database.csv` was not modified.
- Before this work, the Git worktree was clean on branch `main`. The repository handoff says `Saket` and still describes W1S2 as the next deadline, so that section is stale relative to today's Week 2 request. The pre-existing `analysis/week2_s2_strategy/` directory was empty and left untouched; new results use the distinct `analysis/week2_strategy/` and `runs/week2_strategy/` paths.
- `runs/` is ignored by Git; the run artifacts exist in this workspace but are not committed by the report files alone.
