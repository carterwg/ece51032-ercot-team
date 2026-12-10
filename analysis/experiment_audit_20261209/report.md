# ERCOT Experiment Audit: How the Studies Shaped Team 7’s Plans

## Executive summary

The experiment record shows a progression from **standalone hosting-capacity screening**, through **resource sizing and congestion stress tests**, to **competitive siting under the 1,500 MW release**. The most defensible links between studies and submitted plans are:

1. **Week 1 practice, W1S1:** bus 6141 and the 97 MW generator + 99 MW / 396 MWh battery were selected from a 500 MW resource-sizing process. The plan was designed to retain at least 499.9 MW across 36 modeled fields at the lowest tested capital cost among the qualifying builds. Instructor feedback later reported a full 500 MW award, rank 3 of 9, and about $17.930B. The experiment optimized a robust admission threshold, not expected rank or score.
2. **Week 2, W2S1:** the work shifted to the verified 1,500 MW regime. Electrical-diversity screens, rival-location tests, transmission diagnostics, and a five-bus search informed a grid-only plan of five 300 MW sites at 2011, 5015, 5179, 5358, and 8155. The exact user-provided CSV matches that layout. The saved plan received 1,500 MW in all 49 qualifying cases, 3 holdouts, and 3 diagnostics; these are conditional model results, not the class outcome. The reported class result ($54.790B and tied rank 1 of 10) is user-provided, not present in the official result artifacts reviewed.
3. **Week 2, W2S2:** studies progressed from multi-site layouts to a single 1,500 MW site with a 1,500 MW / 6,000 MWh battery at bus 6161. On the saved 186-scenario set, this candidate received full allocation in all cases and placed first 141 times, outperforming the saved 3 × 500 MW comparison on full-award frequency and mean rank. The scenarios use modeled rivals and reconstructed carryover; they do not prove the actual class award or score. A candidate CSV matches the plan described by the user, but the exact uploaded S2 CSV and Team 7’s private S2 result were not found.

The strongest general lesson is **not** “batteries always help” or “the highest-hosting bus always wins.” The record shows that cost, allocation, and rank depend on the joint bids and the specific constrained periods. A one-bus hosting estimate is a screening measure, not a guarantee of feasible joint service or a team award. Conditional opponent scenarios help compare plans, but do not reveal private class submissions.

## Audit scope and evidence rules

The review began with [`CLOUD_HANDOFF.md`](../../CLOUD_HANDOFF.md), then searched the team repository and the separate 1,500 MW workspace. The team repository was at `4ba1f881d886488173a8506d065ac65798c29d25` (`main`), clean at inspection, one commit ahead and one behind `origin/main`. The instructor checkout was at `7a402e772a10d018755f866f45c4112f04b0ce3a` (`main`); its pre-existing untracked `analysis/`, `notes/`, and `test.py` were left untouched. The Week 2/3 workspace has no Git metadata. No source, submission, configuration, or prior output was changed.

Evidence labels used here:

- **Observed:** a submitted CSV or instructor-provided result/feedback. User-supplied feedback is identified as such where no official result file was available.
- **Conditional simulation:** a local evaluator result under the exact saved rival field, carryover, and rules. Synthetic rivals remain hypothetical.
- **Assumption / inference:** reconstructed plans or carryover, recollections, and proposed causal links not directly proven by a file.

### Release separation

| Study context | Release and scoring context |
|---|---|
| Team repo Week 1 work | Finalized **500 MW per team per submission** release and matching 500 MW scoring rules. Week 1 is feedback/practice; Week 1 grid-energy purchase cost is disabled. See the [release snapshot](../../configs/rounds/finalized_release_500mw.json) and [scoring snapshot](../../configs/scoring/dispatch_scoring_rules_500mw.json). |
| Team repo Week 2 studies | **1,500 MW** release and matching rules from instructor revision 2, as recorded by the Week 2 runners and 1,500 MW workspace. Week 2 energy-purchase cost is disabled. These runs must not be interpreted using the older 500 MW cap. |
| Separate Week 2/3 workspace | Verified **1,500 MW** release: Week 3 energy price capped at **$5,000/MWh**, all generators available with PMIN=0, branch ratings at **90%**, scenario revision 2, and 120/120 representative periods. Week 2 energy costs are disabled; Week 3 costs are enabled. Python 3.12.4, `ercot-game 0.3.0`, HiGHS/highspy 1.16.0 from the instructor `.venv`. |

Both regimes use 120 one-hour representative periods, but the release limit and energy-cost settings differ by release/week. Week 1 results are practice results, not part of the final score. Do not compare Week 1 and Week 2 scores as if they were scored under identical capacity limits.

## Experiment inventory

The independent, scan-friendly inventory is in [`experiment_inventory.csv`](experiment_inventory.csv). It groups repeat evaluations into experiment families and preserves the decision question, method, result, limitations, and evidence references. A separate [decision trace](decision_traceability.csv) links findings to plans without asserting causation where the record does not establish it.

The repository is large: the earlier file inventory found 519 Markdown files in `findings/`, about 3,029 files under team `analysis/`, about 29,473 under team `runs/`, and about 7,726 under the separate workspace’s `runs/`. The report uses family summaries, manifests, saved comparison tables, exact plan CSVs, and representative raw evaluator summaries; repetitive period-level JSON files are not individually narrated. No new experiments were run.

## Findings by experiment family

### 1. Hosting capacity and electrical-interaction screening

**Question.** Which buses and corridors could support candidate requests, and which locations are electrically coupled under the model?

**Method.** The 500 MW work used single-bus hosting analyses plus directional perturbations and grouping based on signed flow effects/PTDFs. The Part 1 interaction files report 101 candidates, nine valid backgrounds, 35 signed overlapping groups, 58 refined PTDF cohorts, and 96 sampled unordered pairs tested in both directions at 250 and 500 MW: 384 directional/load tests. A minimum shared generation headroom of 3,024.604 MW was reported for that study. The pair sample was deterministic and coverage-balanced, not a statistical sample of competitor behavior.

The Week 2 1,500 MW prescreen fixed a 300 MW request to make the location search tractable. Standalone bounds put 928 buses below 300 MW and 1,071 above; borderline bus 3098 passed a fresh 120-period dispatch check, leaving 1,072 eligible buses. Signed flow effects on 120 previously limiting branches were then used to group electrically similar buses and select corridor representatives. A six-probe screen of 267 candidates preceded the 15-bus pool and five-site combinations.

**What it established.** Standalone capacity and line sensitivity narrowed the candidate set and identified buses likely to share bottlenecks. The group memberships themselves overlap and vary with background loading; they do not establish independent corridors. The initial 500 MW Part 1 work also found a system-wide generation ceiling: bus-level hosting headroom cannot simply be summed.

**What it did not establish.** A single-bus hosting estimate does not equal a feasible portfolio, a guaranteed allocation, or a team-specific award. Public W1/W2 bus summaries do not disclose the private team/site bids or hourly withdrawals.

Sources: [Part 1 directional tests](../../findings/Part1_directional_tests.md), [Part 1 grouping and interactions](../../findings/Part1_groups_and_interactions.md), and [Week 2 S1 findings](../../notes/Saket%20Week%202%20S1%20Findings%201.5%20gw.md).

### 2. Week 1 Submission 1: candidate screen and competitive resource tests

**Question.** Could local batteries, generators, or diversified sites increase served load under the 500 MW cap, and which builds retained service when requests were crowded?

**Method.** The initial screen had 67 plans: 30 single-bus battery candidates, 25 diversified plans, and 12 generator candidates. Each was run once alone and once with seven copied plans, for 134 completed 120-period full-evaluator runs. In the crowded cases, seven synthetic copies changed only team/site identifiers; they were not estimates of classmates’ bids. When the original eight-team request was infeasible, the official evaluator’s allocation projection was used; 61 projected cases were completed recoveries, not failed runs.

**Results.**

- Solo: all 67 candidates served their full 500 MW request. This isolated score effects from congestion but did not discriminate among bids on capacity served.
- Family A batteries: average crowded service across five buses increased from 71.48% with no battery to 89.15% at 200 MW. The best tested crowded result was 200 MW / 800 MWh at 6141, with full service in that specific copy scenario and about $17.983B score.
- Family B diversification: mean crowded service was 75.15%; the 2054/6062 layout led this tested set at 75.61%, while every case still required projection.
- Family C generation: the best crowded generator screen was 250 MW at 6062, about $17.760B. All 250 and 500 MW generator candidates served fully in the tested copy scenario; larger capital charges reduced scores when service was already full.

**Follow-up.** A 33-plan, 72-run sweep refined single-site battery sizes (16), diversified storage (11), and generator-plus-battery hybrids (6). At 6141, 125 MW storage was the highest scoring tested size under identical copies because larger batteries did not raise service. At 6062, increasing storage from 125 to 225 MW raised crowded service from 92.84% to 96.36%, then further storage lowered score without increasing service. In matched generator cases, adding storage to an already fully serving 250 MW generator lowered score by roughly its storage capital charge.

These are controlled repetitions against identical plans, not a realistic distribution of rival strategies. Their strongest transferable lesson was that resource value depends on whether it changes the binding allocation, and that oversizing adds cost when it does not.

Sources: [initial full-evaluator sweep](../../analysis/week1_competition_sweep_report.md) and [follow-up sweep](../../analysis/week1_followup_sweep_report.md).

### 3. Week 1 S1 sizing and the submitted 6141 build

**Question.** What mix of generation and storage at bus 6141 would pass a near-full allocation test across the adversarial fields without paying for unnecessary capacity?

**Method.** An initial search used 5 MW increments and analytical filters, then exact full evaluator checks across 36 opponent fields. The final local search tested 219 under-budget generator/storage pairs on a 1 MW grid over generator sizes 85–105 MW and battery power 95–115 MW. Selected builds were checked over all 36 fields, with 120 modeled periods, four-hour batteries, and daily state-of-charge cycling. Each field had ten 500 MW applicants; many opponent bids were copied or synthetic.

**Result and choice.** The selected 97 MW generator + 99 MW / 396 MWh battery cost $332.6M. It received exactly 500 MW in 32/36 fields and at least 499.9 MW in all 36; its minimum was 499.901525 MW. The cheaper 96 MW + 100 MW / 400 MWh build cost $332.0M but reached only 499.894922 MW in the tightest tested field, just below the adopted threshold. This was a hard near-full admission criterion over the tested fields, not a search for highest expected score.

The tracked [W1S1 CSV](../../submissions/week1/team07_week1_sub1.csv) confirms the 500 MW site at 6141 with 97 MW generation and 99 MW / 396 MWh storage. Instructor feedback, summarized in [the retrospective findings](../../notes/saket_findings_after_w1s1_results.md), reports full 500 MW allocation, rank 3 of 9, and approximately $17.930B. That outcome validates the allocation target in the observed round but not the premise that the selected build was score-optimal.

The retrospective report reconstructs rival plans from public bus totals and published scores, then tests counterfactuals. It finds that a 1 MW generator at 6141 would have scored about $18.252B and ranked first in one calibrated reconstruction, despite missing the 499.9 MW cutoff by 0.158 MW. That is a conditional sensitivity result, not an actual alternative submission or a proven historical rival roster. The analysis shows that the original robust threshold traded score against a small amount of admission risk.

Sources: [1 MW local search](../../findings/Battery_S1_1MW_local_search.md), [targeted sizing](../../findings/Battery_S1_targeted_optimization.md), and [post-result reconstruction](../../notes/saket_findings_after_w1s1_results.md).

### 4. Week 1 Submission 2 and 500 MW multi-round strategy experiments

Two types of Week 1 S2 evidence should not be conflated.

**Solo carried-load candidate check.** The archived `runs/week1_s2_strategy/` bundle has four new-site candidates evaluated on a 120-period base built from a Team 7 solo-reference S1 output. Its manifest says the S2 base adds hourly net grid withdrawal and passes all 120 validation periods. Each candidate is a one-team result, not a class competition:

| Candidate | New S2 request | Evaluator score | Scope |
|---|---|---:|---|
| `connection_only_6141` | 500 MW at 6141, no resources | $18.263B | one team |
| `diversified_2054_6062` | 250 MW at each bus; 50 MW / 200 MWh battery at each | $18.123B | one team |
| `storage_6141` | 500 MW at 6141; 125 MW / 500 MWh battery | $18.088B | one team |
| `hybrid_6062` | 500 MW at 6062; 250 MW generation, 50 MW / 200 MWh battery | $17.693B | one team |

All served the full request. These results compare costs and dispatch under the saved base; they do not show competitive protection or prove that any was the uploaded W1S2 plan.

A second ignored archive, `runs/week2_strategy/`, has four one-row leaderboards for grid-only, 1 MW generation, 35 MW / 140 MWh storage, and a copy of the W1S1 build, all at 6141. Scores range from $17.931B to $18.263B and all rows show full service. No explanatory report or run-level base manifest was found in that folder, so its decision stage and comparability are uncertain; it is recorded in the inventory but not used to infer why a submission was chosen.

**Nine-rival repeated-plan reconstruction.** A separate retrospective reconstructed nine W1S1 teams from public aggregate bus totals, then repeated each reconstructed plan at new S2 sites. It found only about 99 MW of new class load admitted. The repeated W1 winner and the repeated Team 7 G97/P99 plan received zero S2 allocation in that field. A new fully generation-backed 500 MW site at 6141 served 500 MW and scored about $17.259B. Rival bids and S1 hourly withdrawals in this study are inferred; the reconstruction is not an official carryover or a prediction.

**500 MW multi-round campaigns.** A separate, older 500 MW strategy study compared 24 policy/layout summaries over 96 matched fields and 384 accepted scored rounds (four rounds per campaign); an additional matched comparison covered six S1 builds over 216 campaigns/864 scored rounds. The hosting-ranked layouts began at 1079 (then 1079/2054 and a five-bus set); the signed-PTDF layouts began at 6141 and diversified through 5395, 6342, 5451, and 6004. Grid-only, generation, storage, and equipment policies were compared over four repeated rival fields. The 97/99 hybrid was the least-cost build in its 36-field near-full category, while a 225 MW generator at 2054 led the separate campaign comparison’s mean and worst-case scores. These were scenario studies under hypothetical opponents, not the observed class result. The 500 MW campaign results are not valid evidence for interpreting actual Week 2 after the capacity limit changed to 1,500 MW; their multi-round totals are not single-submission scores.

Sources: [500 MW campaign comparison](../../findings/Ten_teams_500_MW_comparison.md), [evaluator controls](../../findings/Ten_teams_evaluator_controls.md), [matched S1 comparison](../../findings/Battery_S1_peer_campaign_comparison.md), and [post-W1 reconstruction](../../notes/saket_findings_after_w1s1_results.md).

### 5. Week 2 S1: move from equipment to portfolio location

**Question.** Under the 1,500 MW limit, could a grid-only portfolio avoid concentrated exposure to a single bus/corridor and preserve full allocation across plausible rival locations?

**Method and progression.**

1. Early 1,500 MW runs compared single-site plans, grid-only splits, generation/storage, and rival locations. A 34-evaluation staged split study used five rival scenarios. For example, two sites at 8087/3048 served 1,500 MW in the baseline; overlap at 8087 reduced the two-site award to 1,443.7 MW, while moving part of the plan to 7209 restored 1,500 MW in that field. Further layouts showed that adding sites is not automatically beneficial.
2. A 121-layout four-bus screen examined three modeled rival mixes. A four-site layout at 2011, 6254, 6141, and 1081 (375 MW each) and a single-site 5179 bid each reached 1,500 MW in all three mixes, with different class-wide service and line exposure.
3. Transmission work identified modeled sensitivities, including `b02389` (7077→7078, 198 MW), `b01222`, `b01983`, `b01796`, and local import constraints `b03134` into 8087 and `b02709` into 7209. A 50 MW shift from 6254 to 2011 restored the full class request in the shifted scenario. These are modeled physical diagnostics, not evidence that a specific line caused the actual class allocation.
4. The later 300 MW-per-site search screened all 2,000 buses, used electrical diversity to build a 15-bus pool, and evaluated five-bus portfolios. The frozen grid-only plan was 300 MW at each of 2011, 5015, 5179, 5358, and 8155. It received 1,500 MW in all 49 qualifying cases, 3 holdouts, and 3 diagnostics.

**Decision impact and caveat.** The chosen five-bus plan is consistent with the search’s controlled 300 MW sizing and corridor-diversity method. The evidence supports that the plan was validated across the saved stress set. It does not show that the earlier four-site experiments alone caused the final choice; no direct decision log ties each screen to the frozen five-bus selection. The W2S1 CSV supplied by the user exactly matches the five bus/capacity/resource fields, with `team07` instead of `our-team` as the team ID.

**Observed class outcome.** The exact user-provided file `Downloads/team07_week2_sub1.csv` confirms the plan. The user reported approximately $54.790B and tied rank 1 of 10. No official Team 7 score/rank file was located, so the score/rank remains user-reported rather than independently verified here.

Sources: [Week 2 experiment index](../week2/README.md), [Week 2 S1 findings](../../notes/Saket%20Week%202%20S1%20Findings%201.5%20gw.md), [frozen candidate](../week2/results/five_bus_search/final-5358/verified_2011_5015_5179_5358_8155.csv), and [verification record](../week2/results/five_bus_search/final-5358/verified_bid.json).

### 6. Week 2 S2: multi-site storage alternatives and the 6161 candidate

**Question.** Given S1 carryover and uncertain rival layouts, was a dispersed or concentrated S2 plan more robust?

**Method and progression.** The study began with one 1,500 MW site, then explored two/four-site grids and 15 × 100 MW plans, followed by 5 × 300 MW and 3 × 500 MW battery-backed bids. Early S2 runs used an earlier reconstructed carryover; later comparisons used a revised 12,750 MW net-grid-load carryover based on published S1 bus totals, with retained-site assets inferred and batteries dispatched across both submissions. These are modeled carryover details, not private Team 7 hourly withdrawals.

On the original 54 and expanded 100 scenario sets, 5 × 300 MW performed well but had stress shortfalls. The selected 3 × 500 MW battery plan achieved full awards in 54/54 original and 100/100 expanded cases, but then fell short in 17/32 targeted stress cases. The stress tests showed that overlap, battery backing, bus choice, and allocation tie-breaks mattered more than rival count by itself. Full-award counts, first-place counts, and score ranks are separate metrics.

A fresh ten-bus screen for one 1,500 MW / 1,500 MW / 6,000 MWh battery-backed site found only 6161 and 6197 fully served in all six common scenarios. They were compared on 12 common cases; both retained full awards and averaged rank 1.50, while 6161 finished first seven times versus six for 6197. In the combined 186 scenarios:

| Candidate | Full awards | First-place finishes | Mean rank |
|---|---:|---:|---:|
| One 1,500 MW site at 6161 | 186/186 | 141 | 1.29 |
| Three 500 MW sites | 169/186 | 138 | 1.48 |

This is the strongest saved evidence for selecting 6161 over the saved split-site alternative. It is conditional on the scenario library, reconstructed carryover, and modeled rivals. It is not a forecast of the actual award.

The candidate file [`1x1500_bus_6161.csv`](../week2/results/submission2/candidates/1x1500_bus_6161.csv) contains a 1,500 MW site with 1,500 MW battery power and 6,000 MWh energy. It matches the plan the user described, but it is a candidate, not proof of the uploaded CSV. The official S2 upload and Team 7’s private score/rank were not found.

Sources: [S2 study index and scenario details](../week2/results/submission2/README.md), [candidate progression and stress results](../../notes/Saket_Week_2_Submission_2_Findings.md), and [186-case comparison](../week2/results/submission2/single_site_186/comparison_summary.json).

### 7. Separate 1,500 MW workspace: catalog S1 and synthetic S2 analyses

The separate workspace contributes three additional families; none should be merged with the team repo’s 500 MW configuration.

**150-scenario S1 candidate catalog.** The 150 class scenarios each contained nine hypothetical rivals; the run evaluated 1,350 plan rows, with 150 Team 7 rows. The catalog covered six families: 24 battery-only, 24 generator-plus-battery, 24 generator-only, 30 grid-only multisite, 18 rival-field sensitivity, and 30 single-site placement cases. All 150 scenarios completed and all 1,350 plans passed pre-validation. Team 7’s catalog rows averaged about 0.9659 service fraction, with minimum 0.5643 and 103 first-place outcomes. Importantly, the Team 7 plan varies across rows; the mean is not the measured performance of one fixed submitted plan. The run report warns against choosing on mean score alone.

**Synthetic S1 bus reconstruction and S2 base.** A 119-bus public aggregate was deterministically distributed across synthetic teams. The aggregate totals were approximately 15,000 MW load, 2,250 MW generation, and 12,750 MW net grid load, but the source semantics for resource fields were unverified. All synthetic sites therefore used zero generation and storage. Ten generated S1 CSVs passed official validation; the S2 base validated 120/120 periods. This is a load-only reconstruction, not Team 7’s S1 plan or official carryover.

**Partial S2 resource sweep.** All 150 input CSVs validated, but only cases 01–06 of the intended 15 were evaluated. Cases 01–04 scored zero for Team 7, case 05 scored about $51.784B with full service, and case 06 scored about $26.037B with 0.4798 service. Cases 07–15 have no results. The synthetic rival and carryover assumptions prevent generalization; the report explicitly makes no recommendation for the incomplete matrix.

Sources are the separate workspace’s [`150-scenario report`](<C:/Users/RZ1M4L/OneDrive - General Motors/Documents/GitHub/ercot-week2-1500mw/runs/week2_s1_150_evaluation_2026-12-03_02/run_report.md>), [`synthetic reconstruction report`](<C:/Users/RZ1M4L/OneDrive - General Motors/Documents/GitHub/ercot-week2-1500mw/runs/week2_s1_synthetic_bus_reconstruction_2026-12-07/run_report.md>), and [`partial S2 sweep report`](<C:/Users/RZ1M4L/OneDrive - General Motors/Documents/GitHub/ercot-week2-1500mw/runs/week2_s2_team7_resource_sweep_2026-12-07_1525/reports/run_report.md>).

## Grid constraints and strategic implications

| Constraint evidence | What the modeled study found | Strategic implication | Evidence boundary |
|---|---|---|---|
| Shared generation headroom | Week 1 study reported 3,024.604 MW spare supply in its tightest native hour. Week 2 S1 studies reported about 3,114.2 MW in their tightest hour under their modeled system conditions. | A 5,000 MW or 15,000 MW aggregate request cannot be assessed from an individual bus’s headroom alone; local generation can change allocations. | Both are model outputs under specific releases and load fields, not measured class dispatch. |
| W1 candidate lines | `b02579` and `b02136` appear in modeled Part 1/grouping and resource stress results. | Bus and generator placement can share or relieve constraints; a battery/generator may change allocation and economics without making all requested load feasible. | No source ties actual W1 curtailment to either line. |
| W2 line `b02389` | A 198 MW branch from 7077 to 7078 carried 198 MW at modeled peak period 109 before new demand. In full-class rival fields, the maximum feasible own load ranged from 1,932.8 MW to 323.4 MW depending on rival mix; a 50 MW site shift restored the full class total in one shifted case. | Location and rival placement can matter more than the nominal standalone hosting number; small relocation can help one field but cannot fix every field. | Conditional with rival loads held as specified; not the cause of the actual 12.66 GW class allocation. |
| Local import paths | `b03134` into 8087 and `b02709` into 7209 constrained some modeled split layouts. | Multiple sites can diversify risk, but adding a site on a weak import corridor can reduce rather than increase service. | Specific modeled cases only. |
| Generator availability/location | Updated release makes all modeled generators available with PMIN=0; redispatch is allowed. Week 2 S1 dispatch tests showed branch relief alone could make the full request feasible in targeted cases when generation limits were fixed. | Resource sizing and bus location interact; a generator’s nameplate is not the same as dispatched MW or grid withdrawal. | Model condition, not observed unit availability in ERCOT operations. |

The actual Week 2 aggregate outcome—12.66 GW allocated (84.4%), per the user’s class feedback—confirms that class-wide requests exceeded the allocation available. It does **not** identify which Team 7 sites were curtailed, which lines bound, or what hourly withdrawals occurred.

## Decision trace and confidence

| Finding | Candidate/submission connection | Evidence status | Confidence and caveat |
|---|---|---|---|
| 6141 resource sizing: 97 MW generation + 99 MW / 396 MWh battery passed ≥499.9 MW in 36 fields at $332.6M | Exact match to the W1S1 submitted CSV | Supported decision link; plan observed | High that the plan was chosen from this sizing family. Does not show score/rank was the optimization target. |
| W1 full award, rank 3/9, ≈$17.930B | W1S1 observed result | Instructor feedback as transcribed in findings | High for reported outcome, but exact private feedback artifact not in this workspace. |
| W2 five-bus plan: five 300 MW grid-only sites; 55/55 saved conditional cases at 1,500 MW | Exact bus/capacity match to user-provided W2S1 CSV | Plan observed; stress results conditional | High that the uploaded plan matches; medium that every saved case was part of the final decision process. |
| W2S1 $54.790B, tied rank 1/10 | W2S1 user-provided outcome | User-reported, not official result artifact | Medium; no score/rank report located. |
| 6161 single-site battery candidate beat 3 × 500 MW on full-award frequency and mean rank in 186 cases | Plausible basis for the reported W2S2 plan | Conditional simulation; user-described plan matches candidate CSV | Medium that this work informed the choice; no timestamped decision record or exact uploaded S2 CSV located. |
| Week 2 class allocated 12.66 GW / 84.4% | Context for W2 strategy | User-provided instructor feedback | Observed aggregate only; no Team 7 award/site attribution. |
| Synthetic W2 S1 and S2 studies | Could inform future plans | Conditional/assumption | Low as evidence of actual Team 7 or rival class behavior; see warnings in the reports. |

## Conflicts, gaps, and limits

- **W2S2 submission/result:** no exact uploaded S2 CSV or private Team 7 S2 score/rank was found. The 6161 CSV is a matching candidate only.
- **Actual W2 outcomes:** the 5-site W2S1 plan is confirmed by the supplied CSV. Its score/rank and the 12.66 GW class total are user-reported; no official Team 7 result file was found.
- **Five-bus hash mismatch:** `verified_bid.json` records SHA-256 `4b9e…` for a run-path CSV that is no longer present. The tracked candidate hashes to `db81…`, while the supplied W2S1 CSV hashes to `7ab…`. Their five site IDs, buses, capacities, and resource values match; only the team ID/serialization differs. Thus the **plan data** match, but the historic byte-for-byte run input cannot be recovered or independently rehashed.
- **W1S2 archives:** the single-team carried-load archive has a base manifest; the separate `runs/week2_strategy/` folder lacks an explanatory report and run manifest, so its release/base/decision-stage comparability is unresolved.
- **Reconstructed rival plans/carryover:** the W1 public reconstruction and W2 synthetic S1/S2 reconstruction are not actual class submissions or official hourly carryover. Aggregate bus data cannot establish private ownership or dispatch.
- **Model outputs are not interchangeable:** connection capacity, allocated capacity, load served, generator nameplate/dispatch, battery power/energy, and net grid withdrawal are distinct quantities. Score ranks, full-award counts, service fractions, and scores answer different questions.
- **Week 3:** no plan, experiment, or result is available in the reviewed record.
- **Coverage:** raw per-period dispatch JSON and repeated solver logs were grouped rather than each narrated. The reports/manifests and decisive aggregate files were used; no vendor data were excluded as a substitute for team evidence. The 500 MW and 1,500 MW release contexts remain separate.

## Provenance and reproducibility record

See [`provenance.json`](provenance.json) for repository states, release/rules/scenario hashes, interpreter and evaluator versions, key file hashes, evidence labels, and search-coverage notes. Hashes are recorded for the primary documents and artifacts used here; they are not checksums of every raw period-level output.

No simulations, sweeps, validation commands, package installs, or source changes were performed for this audit.
