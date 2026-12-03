# Week 2 Submission 1 Results: Interpretation and Conditional Strategy

**Prepared:** 2026-12-03  
**Scope:** Existing official evaluation of 150 Week 2 Submission 1 catalog cases; no new simulation or Submission 2 workflow.

## Executive summary

- The completed run contains **150/150 successful cases**, **1,350/1,350 valid and feasible team results**, and **1,350/1,350 plans passing the official validator**. Every case includes Teams 1–9.
- Team 7 was competitive against the catalog's hypothetical plans: it ranked first in **103/150 (68.7%)** cases and had the best mean rank (**2.93**). Its mean official score was **$52.44B** (median **$54.55B**), mean official service fraction **96.59%** (median **100%**), and mean allocated connection capacity **1,448.8 MW**. These are descriptive averages over deliberately designed conditional cases, not one forecast competition score.
- The result is not uniformly robust: Team 7 finished in ranks 7–9 in **32/150** cases. Its lowest service fraction was **56.43%**, lowest allocation **846.4 MW**, and lowest score **$30.92B**. A plan choice should account for this downside, not just the large number of first-place cases.
- In the 30 simple single-site tests, the strongest supported conditional outcomes were at buses **5015, 5018, 5047, 5083, and 5260**: each averaged full allocation and service across three rival profiles. Buses **5049** and **5236** were notably vulnerable in those same limited tests. This is a shortlist for controlled follow-up, not a universal bus ranking.
- In the grid-only multisite block, 3–5-site designs generally outperformed the 2-site designs, but there was no clear 3-versus-4-versus-5-site winner. Site count changed together with site locations and capacity shares, so these results do not isolate a causal site-count effect.
- Within the tested technology ladders, small batteries (25–100 MW) retained near-full service and the largest mean scores; 200–500 MW battery cases had lower service and scores. Generator-only score declined as generator capacity increased, while service improved only slightly. Neither family has a matched no-resource control, so the results do not prove that a particular technology is beneficial or optimal.
- If all nine teams each request the release maximum in Submission 2, the aggregate **new connection-capacity request** is **13,500 MW**. That is not 13.5 GW of simultaneous demand. Across these Submission 1 cases, the derived annual-weighted mean net withdrawal across all nine teams was **11,043.9 MW** (median **10,793.7 MW**); the largest sampled hourly total among the 120 modeled periods was **13,126.4 MW**. Those are conditional Submission 1 outputs, not a forecast of Submission 2.

### Cautious recommendations and confidence

| Recommendation | Confidence | Evidence boundary |
|---|---|---|
| Treat Team 7's performance as promising against these catalog cases, while explicitly stress-testing its weak-tail outcomes. | **High** for the measured catalog results; **low** as a forecast of actual competition. | 150 official cases; all rivals in the catalog are hypothetical and constructed. |
| Carry buses 5015, 5018, 5047, 5083, and 5260 forward as candidates for a matched single-site test; investigate 5049 and 5236 carefully before selecting them. | **Medium** for these tested configurations; **low** beyond them. | Three cases per bus, with three designed rival profiles; only shortlist ranks 4–13 were tested as simple single sites. |
| Do not choose a site count based on the observed 3–5-site averages alone. | **Medium**. | The 2-site group was weaker, but bus combinations and capacity allocations also changed. |
| Avoid assuming that larger batteries or generators automatically improve the plan. Evaluate smaller sizes first in controlled Week 3 tests, with the correct Week 3 scoring rules. | **Medium** as a test priority; **low** as a final resource recommendation. | Resource sizes and costs were varied in designed families; Week 2 energy cost is disabled and no no-resource plan is perfectly matched to each case. |
| Before a real Submission 2 evaluation, build the official base load from the actual accepted Submission 1 submissions and their net withdrawals; use only new, unused site IDs in the Submission 2 plans. | **High**. | This follows the verified release contract; no base load was built for this report. |

## Scope, provenance, and definitions

### What was analyzed

This report analyzes exactly the **150 completed Week 2 Submission 1 scenarios** in the prepared catalog. Each scenario is one nine-team competition case. The catalog's rival plans are **hypothetical inputs**, not observed submissions; no private rival plans are inferred or claimed. The catalog is designed and conditional, not a random sample of actual future competitors.

No Submission 2 input or output was inspected. No base-load builder, new evaluator run, or simulation was used. The team repository's [CLOUD_HANDOFF.md](../../../ece51032-ercot-team/CLOUD_HANDOFF.md) was read as requested; it belongs to a separate project and describes a 500 MW configuration. That limit and its configuration were not used here. The verified 1,500 MW project snapshots below govern this analysis.

### Verified source and run

- Instructor checkout revision: `7a402e772a10d018755f866f45c4112f04b0ce3a`.
- Evaluator: `ercot-game 0.3.0`, imported from the instructor checkout.
- Environment: Python `3.12.4` at `C:\Users\RZ1M4L\Documents\ercot-connection-planning-instructor\.venv\Scripts\python.exe`; `highspy`/HiGHS `1.16.0`.
- Scenario package: `activsg2000-representative-v1`, revision 2; 120/120 periods validated; branch ratings at 90%; all generators available with PMIN=0.
- Release: 1,500 MW maximum connection capacity per team per submission. Release snapshot SHA-256: `bed17553af01fc7076a673e3a0737faa356c42444db41d26278c19b52ae10d88`.
- Matching scoring snapshot SHA-256: `28ced866a85be8c0b1cf16fb4c34d6d2cb6750da79ef03e598bec27dd28b0bfa`.
- Scenario-package manifest SHA-256: `82546de5ea971d3b65ff739712040c201e829ce6bd34a55a49c691202a908b05`.
- Catalog scenario design SHA-256: `2c18960bc36bcaa814d40d5907e3fb0f72977528685c87480594a09d2cfec807`.
- Completed evaluation runtime: **28,363.75 seconds** (about 7 hours 52 minutes 44 seconds).
- All scenarios were run sequentially with one worker and one solver thread, using the official Week 2, Submission 1 evaluator and the representative scenario package.

The official result fields `rank`, `score`, `feasible`, `served_load_mwh`, `service_fraction`, and `allocated_connection_capacity_mw` are reported as emitted or preserved by the official evaluator. Allocation MW was taken from the evaluator's projection diagnostic. `average_served_load_mw_derived` is a derived average, calculated as official `served_load_mwh / 8,760`; it is not an instantaneous MW measurement. Scores and ranks across different conditional cases are descriptive summaries, not a single competition outcome.

The rules disable Week 2 energy cost. Generator operating cost, generator capital cost, site cost, storage capital cost, and served IT value remain represented in the evaluator outputs. The Week 3 energy price cap is **$5,000/MWh**; it is not a Week 2 price and must not be retroactively applied to these results. If Submission 2 is scored under Week 3 rules, use those applicable rules for any new evaluation.

### Data-quality and completeness checks

| Check | Result |
|---|---:|
| Unique catalog scenarios and scenario-design rows | 150 / 150 |
| Family counts | 30 single-site; 30 grid-only multisite; 24 battery-only; 24 generator-only; 24 combined; 18 rival-field sensitivity |
| Team plans per scenario | 9 (Teams 1–9) |
| Catalog team CSVs and current official validations | 1,350; 1,350 passed |
| Evaluation status rows | 150 completed; 150 exit code 0; 150 output-integrity checks passed |
| Valid and feasible official team results | 1,350 / 1,350 |
| Unique official scenario/team keys | 1,350 / 1,350 |
| Team 7 official results and feasible results | 150 / 150 |
| Input-hash records | 1,354 unique paths, including all 1,350 plan CSVs and design/configuration provenance |

The catalog manifest records zero duplicate full cases versus the prior 11-case pilot. Its pre-evaluation manifest recorded no prior evaluation outputs; this report uses only the distinct completed run listed below. No source, catalog input, configuration snapshot, or evaluation output was changed to produce this interpretation.

### Metric and withdrawal definitions

- **Allocated connection capacity** is the official evaluator's projected capacity allocation. It is not proof of actual net imports, a bus hosting-capacity guarantee, or energy consumed.
- **Served-load energy** is reported in MWh for the evaluator's represented year. Service fraction is the official evaluator field; no alternative formula is substituted here.
- **Net withdrawal** is taken from each official `site_net_withdrawal.csv` output. For the aggregate calculations below, hourly site net withdrawals were summed and weighted by the rules' 120 `period_day_weights` (which represent 8,760 annual hours), then divided by 8,760 to express an annual-weighted average MW. In formula form:  
  `weighted average MW = Σ_t (Σ_sites net_withdrawal_mw[t, site] × period_day_weight[t]) / 8,760`.
- **Sampled peak** means the maximum aggregate net withdrawal among the 120 modeled periods in a scenario. It is not a full-year observed peak.
- Hosting-capacity screening values in the catalog are standalone screening results only. They are not used here as evidence of joint feasibility or as evaluator results.

## 1. Overall results and robustness

### Team 7 across all 150 cases

| Official/derived measure | Mean | Median | 10th percentile | 90th percentile | Minimum |
|---|---:|---:|---:|---:|---:|
| Official score | $52.44B | $54.55B | $46.42B | $54.79B | $30.92B |
| Official service fraction | 96.59% | 100.00% | 84.71% | 100.00% | 56.43% |
| Allocated connection capacity | 1,448.8 MW | 1,500.0 MW | 1,270.7 MW | 1,500.0 MW | 846.4 MW |
| Served-load energy | 12.692 million MWh | 13.140 million MWh | 11.132 million MWh | 13.140 million MWh | 7.415 million MWh |

Team 7 was feasible in all 150 cases. Its rank distribution was:

| Rank | Cases |
|---:|---:|
| 1 | 103 |
| 4 | 1 |
| 5 | 10 |
| 6 | 4 |
| 7 | 7 |
| 8 | 15 |
| 9 | 10 |

Thus, Team 7 was in the top three in 103 cases, but also finished in the bottom three in 32 cases. The observed downside is material: the minimum service fraction was 56.43%, and the minimum allocated capacity was 846.4 MW. These tails argue for evaluating robust performance rather than selecting on mean or best-case score alone.

### Comparison with Teams 1–9

| Team | Mean rank | First place | Top three | Median score | Mean service | Minimum service |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3.15 | 38 | 104 | $42.35B | 81.80% | 60.61% |
| 2 | 3.56 | 2 | 100 | $42.35B | 81.80% | 60.61% |
| 3 | 4.49 | 6 | 55 | $42.43B | 82.53% | 69.11% |
| 4 | 5.52 | 0 | 30 | $41.56B | 72.32% | 13.52% |
| 5 | 5.43 | 0 | 30 | $42.35B | 81.68% | 60.40% |
| 6 | 5.95 | 1 | 14 | $41.88B | 79.27% | 13.86% |
| **7** | **2.93** | **103** | **103** | **$54.55B** | **96.59%** | **56.43%** |
| 8 | 6.66 | 0 | 8 | $42.26B | 79.61% | 0.01% |
| 9 | 7.31 | 0 | 6 | $42.41B | 81.87% | 0.02% |

Team 7 had the best mean rank and highest median score/service in this constructed field. Team 1 had one more top-three result, while Team 7 had substantially more first-place results. The cross-team comparison is valid for these official cases, but not a representative estimate of actual class competitors: the catalog uses hypothetical rival plans and deliberately varies Team 7's plans and scenario factors.

### Scenario-family results for Team 7

| Family | n | Mean rank | Median rank | Firsts | Mean score | Mean service | Minimum service | Mean allocation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single-site bus placement | 30 | 4.73 | 5 | 10 | $51.96B | 94.84% | 56.43% | 1,422.6 MW |
| Grid-only multisite | 30 | 3.97 | 3 | 15 | $52.51B | 95.85% | 67.74% | 1,437.7 MW |
| Battery-only | 24 | 2.00 | 1 | 21 | $52.67B | 96.60% | 72.85% | 1,449.0 MW |
| Generator-only | 24 | 1.00 | 1 | 24 | $52.85B | 98.00% | 91.50% | 1,470.1 MW |
| Generator + battery | 24 | 1.33 | 1 | 23 | $52.83B | 98.98% | 75.65% | 1,484.7 MW |
| Rival-field sensitivity | 18 | 4.17 | 1 | 10 | $51.75B | 95.63% | 75.14% | 1,434.5 MW |

Generator-only and combined cases have the strongest mean ranks here, but these are not head-to-head resource ablations: family, rival field, site layouts, and resource sizes differ. The rival-sensitivity family also has a bimodal-looking rank summary (median rank 1, mean rank 4.17), a reminder to inspect individual conditional cases rather than only the mean.

### Submission 1 net withdrawal: context for, not a forecast of, Submission 2

Each catalog case has 13,500 MW of aggregate requested connection capacity (nine teams × 1,500 MW). The official site outputs show that connection capacity is not identical to annual-weighted net withdrawal:

| Derived aggregate, all nine teams in each S1 case | Mean | Median | 10th percentile | 90th percentile | Range |
|---|---:|---:|---:|---:|---:|
| Annual-weighted average net withdrawal | 11,043.9 MW | 10,793.7 MW | 10,155.6 MW | 12,410.6 MW | 9,792.8–13,126.4 MW |
| Maximum of 120 modeled hourly periods (per-case peak; distribution) | 11,076.7 MW | 10,801.9 MW | 10,203.5 MW | 12,418.0 MW | 9,817.8–13,126.4 MW |

These are derived from the official per-site output and the scoring rules' annual weights. The cases differ in plans and hypothetical rival fields, so the distribution is not an estimate of actual future base load. It does show why 13.5 GW of submitted connection capacity must not be described as 13.5 GW of simultaneous demand or net withdrawal.

## 2. Site buses and number of sites

### Single-site bus tests

The catalog's single-site family tested one 1,500 MW grid-only Team 7 site at each of ten shortlist buses (ranks 4–13), against three designed rival profiles per bus. These cases have no Team 7 generator or battery.

| Bus | Cases | Mean allocation | Mean service | Minimum service | Mean score | Mean rank | Firsts |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5015 | 3 | 1,500.0 MW | 100.00% | 100.00% | $54.790B | 4.00 | 1 |
| 5018 | 3 | 1,500.0 MW | 100.00% | 100.00% | $54.790B | 4.00 | 1 |
| 5033 | 3 | 1,499.8 MW | 99.99% | 99.98% | $54.784B | 5.33 | 1 |
| 5047 | 3 | 1,500.0 MW | 100.00% | 100.00% | $54.790B | 4.00 | 1 |
| 5049 | 3 | 1,136.4 MW | 75.76% | 56.43% | $41.508B | 6.00 | 1 |
| 5083 | 3 | 1,500.0 MW | 100.00% | 100.00% | $54.790B | 4.00 | 1 |
| 5236 | 3 | 1,160.8 MW | 77.38% | 60.40% | $42.399B | 6.33 | 1 |
| 5260 | 3 | 1,500.0 MW | 100.00% | 100.00% | $54.790B | 4.00 | 1 |
| 5358 | 3 | 1,448.1 MW | 96.54% | 89.62% | $52.893B | 5.00 | 1 |
| 6107 | 3 | 1,481.1 MW | 98.74% | 96.22% | $54.100B | 4.67 | 1 |

Within these tested cases, 5015, 5018, 5047, 5083, and 5260 are the best-supported simple single-site candidates; 5049 and 5236 show the clearest downside. The three observations per bus are small and conditional. Rival mappings in the overlap profile depend on the target bus, so the results are not a clean universal ranking. Buses 3048, 5045, and 5179 led the standalone screening list, but they were not part of this simple single-site comparison; screening ranks alone do not establish joint dispatch performance.

The next bus comparison should hold the rival field, requested capacity, resource mix, and other teams' plans fixed while changing only Team 7's bus. It should include the leading screening buses and the vulnerable buses above, with multiple matched congestion/rival profiles.

### Grid-only multisite counts

| Team 7 sites | Cases | Mean rank | Median rank | Firsts | Mean score | Mean service | Minimum service | Mean allocation |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 6 | 4.17 | 4 | 3 | $49.715B | 90.74% | 67.74% | 1,361.1 MW |
| 3 | 8 | 3.75 | 3 | 4 | $53.023B | 96.77% | 74.22% | 1,451.6 MW |
| 4 | 8 | 4.00 | 3 | 4 | $53.339B | 97.35% | 85.37% | 1,460.3 MW |
| 5 | 8 | 4.00 | 3 | 4 | $53.281B | 97.25% | 82.81% | 1,458.7 MW |

Two-site plans were weaker on average in this block. Three-, four-, and five-site plans were relatively close, and 4/5 sites did not beat 3 sites consistently. This is not a causal site-count result: bus sets, per-site capacity allocations, and rival field varied with the design. A controlled follow-up should use identical bus candidates and rival plans across site counts, hold total requested capacity at 1,500 MW, and separately test equal versus front-loaded shares.

Connection capacity remains distinct from consumption and net withdrawal. For example, a 1,500 MW requested site can receive less than 1,500 MW of allocation; the official `site_net_withdrawal.csv` records the resulting hourly load, generation, storage charge/discharge, and net withdrawal. Neither the requested nor allocated MW alone describes annual energy consumed.

## 3. Generators and batteries

The tables below summarize Team 7's designed technology families. Scores and costs are official output fields; means are across the listed cases. Resource-size comparisons are within each family, not causal estimates versus a perfectly matched no-resource alternative.

### Battery-only size ladder

Each level has four site layouts and a four-hour battery. Costs below are the evaluator-reported mean storage capital costs across those cases.

| Battery power | Cases | Mean score | Mean service | Mean allocation | Mean storage capital cost |
|---:|---:|---:|---:|---:|---:|
| 25 MW | 4 | $54.751B | 99.99% | 1,499.9 MW | $35.0M |
| 50 MW | 4 | $54.717B | 99.99% | 1,499.9 MW | $70.0M |
| 100 MW | 4 | $54.646B | 99.99% | 1,499.9 MW | $140.0M |
| 200 MW | 4 | $50.810B | 93.21% | 1,398.2 MW | $261.0M |
| 300 MW | 4 | $50.679B | 93.21% | 1,398.2 MW | $391.5M |
| 500 MW | 4 | $50.418B | 93.21% | 1,398.2 MW | $652.5M |

The 25–100 MW cases had near-full service and score; the 200–500 MW cases had materially lower mean allocation/service and lower score. This supports testing modest batteries before larger ones, not a conclusion that batteries outperform no battery. The catalog does not isolate all battery effects from site layouts, allocation, and rival conditions.

### Generator-only size ladder

Each generator size was tested in four site layouts. All four cases at each size ranked first within their particular hypothetical competition cases.

| Generator capacity | Cases | Mean score | Mean service | Mean allocation | Mean generator capital cost | Mean generator operating cost |
|---:|---:|---:|---:|---:|---:|---:|
| 50 MW | 4 | $53.527B | 97.87% | 1,468.1 MW | $97.9M | $0.049M |
| 100 MW | 4 | $53.438B | 97.89% | 1,468.4 MW | $195.8M | $0.102M |
| 200 MW | 4 | $53.261B | 97.92% | 1,468.9 MW | $391.7M | $0.208M |
| 500 MW | 4 | $52.728B | 98.03% | 1,470.4 MW | $980.3M | $0.774M |
| 750 MW | 4 | $52.283B | 98.11% | 1,471.7 MW | $1,471.7M | $1.444M |
| 1,000 MW | 4 | $51.837B | 98.20% | 1,473.0 MW | $1,964.0M | $2.295M |

Across this ladder, service rose by only about 0.33 percentage points from 50 MW to 1,000 MW, while mean score fell by about $1.69B and generator capital cost rose substantially. Week 2 energy purchase cost is disabled, but generator capital/operating terms remain in the score. The observed conditional results do not support assuming that a larger generator is automatically worthwhile.

### Combined generator and battery cases

| Generator / battery power | Cases | Mean score | Mean service | First-place results |
|---|---:|---:|---:|---:|
| 50 / 25 MW | 4 | $54.640B | 99.99% | 4/4 |
| 100 / 50 MW | 4 | $54.392B | 100.00% | 4/4 |
| 200 / 50 MW | 4 | $53.916B | 100.00% | 4/4 |
| 200 / 100 MW | 4 | $53.726B | 99.99% | 4/4 |
| 500 / 100 MW | 4 | $51.809B | 99.99% | 4/4 |
| 500 / 200 MW | 4 | $48.519B | 93.91% | 3/4 |

The first five pairs all ranked first in their four designed cases, but their conditional scores differ with installed capacity and costs; the 500/200 MW pair had the clearest downside. These are not a matched comparison against the same sites with neither technology.

### Dispatch versus nameplate

As a derived diagnostic, weighting each official `site_net_withdrawal.csv` output by the same 8,760-hour period weights and averaging by scenario gives Team 7 approximately **0.1 MW** of generation in the generator-only family and **89.3 MW** in the combined family. Battery-only cases averaged about **32.4 MW** of discharge and the same annual-weighted average charge; combined cases averaged about **19.2 MW** of each. These are annual-weighted averages of dispatch output, not nameplate ratings or official score fields. They reinforce that installed capacity is not the same as actual energy produced/charged/discharged. The Week 2 dispatch pattern should not be assumed to persist under Week 3 energy prices or Submission 2 base-load conditions.

## 4. Submission 2 implications at 13,500 MW requested capacity

### What 13,500 MW means

The verified release caps each team at 1,500 MW of connection capacity per submission. If all nine teams request that maximum in Submission 2, the aggregate **new requested connection capacity** is 9 × 1,500 = **13,500 MW**. The catalog uses the same aggregate requested capacity for its nine-team Submission 1 cases.

That figure is not a guarantee of 13,500 MW of allocated capacity, simultaneous site load, served energy, or net withdrawal. Official allocation, dispatch, site load, local generation, storage charging/discharging, and network constraints determine the resulting hourly net withdrawal. The Submission 1 derived result above—mean annual-weighted aggregate withdrawal of 11.04 GW across these conditional cases—illustrates the distinction, but it does not predict Submission 2.

### Carryover base load and site IDs

The verified release says Submission 2's base load includes representative load plus hourly net grid withdrawal from every team's Submission 1 sites. Submission 1 sites are fixed and are not re-evaluated as new Submission 2 sites. Therefore:

1. A real Submission 2 evaluation must use the official base-load workflow and actual accepted Submission 1 plans/results, not this catalog's hypothetical rival plans.
2. Submission 2 CSVs should contain only new sites, with site IDs unused by that same team's Submission 1 submission.
3. Do not count the prior Submission 1 net withdrawals again as new Submission 2 site requests; they are already represented in the base load.
4. The 13.5 GW aggregate request, prior base-load withdrawals, and eventual allocated/served demand are different quantities. Do not add them into a single claimed demand number.

### Conditional strategic implications

- **Congestion and concentration:** 1,500 MW concentrated at one bus produced much larger downside at buses 5049 and 5236 than at several other tested buses. This is a reason to stress-test concentration and bus sensitivity, not proof that one bus is universally best.
- **Diversification:** Several 3–5-site grid-only plans performed better than the tested 2-site plans, but because locations and shares changed too, diversification is a testable hypothesis rather than a proven causal benefit. A matched comparison should hold the same total request and candidate network footprint.
- **Service risk:** The Team 7 single-site and multisite blocks both contain meaningful low-service cases. Submission 2 planning should optimize a low-tail service measure as well as mean score and rank.
- **Resource choice:** Modest battery and generator capacities appear more promising than the largest tested sizes in their respective ladders, but Week 2's disabled energy cost makes technology economics especially non-transferable to a Week 3-scored Submission 2.
- **Week 3 pricing:** If Submission 2 is evaluated under Week 3 rules, use the matching Week 3 scoring configuration, including its energy-price treatment and the verified $5,000/MWh cap. Do not use the Week 2 zero-energy-cost result as a proxy for Week 3 operating economics.

### Controlled official work to do later (not run for this report)

1. **Establish the real baseline:** verify the official Submission 1 files, site IDs, accepted plans, release/rules hashes, source revision, and environment; run the official Submission 2 base-load builder on the actual Submission 1 inputs only; validate the resulting base-load artifact and record hashes. Confirm that every team's Submission 1 net withdrawal is included exactly once.
2. **Run an official Submission 2 baseline:** use all nine new team plans with each team's capacity within 1,500 MW, new site IDs only, the official Submission 2 evaluator, the correct Week 3 rules if applicable, and the same validated base load. Record official status, score, service, allocation, costs, and raw per-site/period outputs.
3. **Isolate bus placement:** hold all plans, capacities, technology, and rival cases fixed; change only the selected bus. Include buses supported by this catalog and leading screening candidates, and test both concentrated and dispersed rival fields.
4. **Isolate site count:** compare 2, 3, 4, and 5 sites at the same 1,500 MW total request, with controlled bus sets and equal/front-loaded capacity shares as separate factors.
5. **Isolate technologies:** for the same bus/site layout and total request, compare grid-only, modest and larger generator, battery, and combined plans. Keep the release and scoring rules fixed; report installed costs and actual weighted dispatch separately.
6. **Stress-test competitors and load:** use a documented set of plausible joint rival scenarios and, if permitted by the official rules, matched sensitivity cases for base-load/congestion conditions. Label them hypothetical; do not present them as observed private submissions.
7. **Choose on robustness:** compare median, lower-tail service/score, feasibility, and rank distribution in addition to mean and best case. Revalidate the exact final submission CSVs through the official validator before upload.

## Limitations and final assessment

- The 150 scenarios were deliberately designed to vary buses, site counts, technology sizes, and hypothetical rival fields; they are not random and do not estimate the probability of future competition patterns.
- Comparisons between families or technologies can be confounded by site locations, capacity shares, and rival mappings. Where the catalog did not hold those factors fixed, no causal resource or bus effect is claimed.
- Three cases per bus and four cases per resource-size level are useful screening evidence but small samples.
- Week 2 energy cost is disabled, while Submission 2 may be scored under Week 3 rules. Generator and storage economics may therefore change.
- Allocated MW, hosting-capacity screens, and bus-level allocated totals are not interchangeable with actual net withdrawal, served energy, or joint feasibility.
- This report does not select a final Submission 2 plan. It supports a cautious test order: preserve bus/site alternatives with good observed service, avoid treating the weakest tested buses as safe without further study, compare modest resource sizes under the correct Week 3 rules, and base the official Submission 2 evaluation on the actual S1 carryover.

**Bottom line:** Team 7's catalog performance is encouraging but has nontrivial downside. The strongest immediate practical output is a shortlist and a controlled experiment plan—not a definitive best bus, site count, or resource mix. No Submission 2 inputs were inspected, no base load was built, and no new evaluator run or simulation was performed.

## Source files and outputs

Paths below are relative to the project root unless marked otherwise.

### Project, release, and scenario design

- [README.md](../../README.md)
- [manifest.json](../../manifest.json)
- [game_release_representative_v1_1500mw.json](../../configs/game_release_representative_v1_1500mw.json)
- [dispatch_scoring_rules_representative_v1_1500mw.json](../../configs/dispatch_scoring_rules_representative_v1_1500mw.json)
- [catalog_report.md](../../runs/week2_s1_150_scenario_catalog_2026-12-03/catalog_report.md)
- [catalog_manifest.json](../../runs/week2_s1_150_scenario_catalog_2026-12-03/catalog_manifest.json)
- [scenario_design.csv](../../runs/week2_s1_150_scenario_catalog_2026-12-03/scenario_design.csv)
- [hosting_capacity_top20.csv](../../runs/week2_s1_150_scenario_catalog_2026-12-03/hosting_capacity_top20.csv)

### Completed official evaluation

- [run_report.md](../../runs/week2_s1_150_evaluation_2026-12-03_02/run_report.md)
- [run_manifest.json](../../runs/week2_s1_150_evaluation_2026-12-03_02/run_manifest.json)
- [evaluation_status.csv](../../runs/week2_s1_150_evaluation_2026-12-03_02/evaluation_status.csv)
- [official_results_all_teams.csv](../../runs/week2_s1_150_evaluation_2026-12-03_02/official_results_all_teams.csv)
- [team7_comparison.csv](../../runs/week2_s1_150_evaluation_2026-12-03_02/team7_comparison.csv)
- [validation_status.csv](../../runs/week2_s1_150_evaluation_2026-12-03_02/validation_status.csv)
- [input_hashes.csv](../../runs/week2_s1_150_evaluation_2026-12-03_02/input_hashes.csv)
- [Raw official output directory](../../runs/week2_s1_150_evaluation_2026-12-03_02/official_runs/)
- Example per-site hourly output: [site_net_withdrawal.csv](../../runs/week2_s1_150_evaluation_2026-12-03_02/official_runs/grid_n2_p2a_cluster_3048/site_net_withdrawal.csv)

### Principal reproducibility hashes

| File | SHA-256 |
|---|---|
| Project `manifest.json` | `8a3d543dbe532f8f398022314b2adf08cb6827770dd4ab9cbaacdf6579757635` |
| Release snapshot | `bed17553af01fc7076a673e3a0737faa356c42444db41d26278c19b52ae10d88` |
| Scoring snapshot | `28ced866a85be8c0b1cf16fb4c34d6d2cb6750da79ef03e598bec27dd28b0bfa` |
| Scenario package manifest | `82546de5ea971d3b65ff739712040c201e829ce6bd34a55a49c691202a908b05` |
| Catalog manifest | `904770f5585a18ca785c9c0ba8e9be67ea3b6f45d10b58a9611295798c74b0939` |
| Scenario design | `2c18960bc36bcaa814d40d5907e3fb0f72977528685c87480594a09d2cfec807` |
| Evaluation run manifest | `235bcb06d951fd50551d7e380d37cac456d39fecc7fd4d55ef3569c919bff0a5` |
| Official all-team results | `0f5ef2780651287be21659b145e45a8ded5acd3d45a18c9d03241f91ec87be2f` |
