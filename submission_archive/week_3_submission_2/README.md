# Team 07 · Week 3 Submission 2

**Submitted December 13, 2026.** [Final CSV](team07_week3_sub2.csv) · [Submission record](result.md) · [Validator output](validator.json) · [Input and file hashes](SHA256SUMS)

We requested **1,500 MW at ten new sites**, with 1,505 MW of four-hour batteries and no new generators. The submission used the layout called `balance_bill_regret5`. The course outcome was unavailable at closeout. The wins, prices and awards below come from simulations.

## Decision and verification

| Question | Evidence |
|---|---|
| Why did we choose the ten-site bid? | [Final comparison](../../runs/w3s2/miqp/report.md) and [metrics by panel](../../runs/w3s2/miqp/finalists.csv) |
| What did we optimize? | [Method and replay commands](../../runs/w3s2/miqp/method.md), [model](../../analysis/week3/w3s2_miqp_model.py), [last siting constraints](../../analysis/week3/w3s2_miqp_balance.py) and [solver records](../../runs/w3s2/miqp/balance/log.json) |
| What happened in every matchup? | [408 paired results](../../runs/w3s2/miqp/all_cases.csv) and [changes to the nearest rival](../../runs/w3s2/miqp/checks.csv) |
| What could beat us? | [Rival assumptions and scenario 194](rival_strategies.md) and [copy tests](../../runs/w3s2/miqp/rival194/comparison.csv) |
| What did we test outside the search? | [First 28 lineups](../../runs/w3s2/miqp/validation_summary.csv) and [28 tie-break lineups](../../runs/w3s2/miqp/tiebreak_summary.csv) |

## Study notes

These studies follow the decisions that led to the submitted file. Earlier recommendations refer to the candidates and assumptions in each experiment. Their rankings use different lineups and should be compared within a study.

### Network and prices

- [Planning goals](../../notes/week3/W3S2_strategy_plan.md), [hourly generation headroom](../../runs/w3s2-headroom/hourly_generation_headroom.csv) and [2,000-bus siting screen](../../runs/w3s2-siting/report.md)
- [Carryover bus totals](../../analysis/week3/w3s2_carryover/official_bus_totals.csv), [inferred team assignments](../../analysis/week3/w3s2_carryover/inputs/) and [early dispatch checks](../../notes/week3/W3S2_method.md)
- [Geographic, electrical and economic diversification](../../runs/w3s2/diversity/README.md), [electrical detail](../../runs/w3s2/diversity/electrical/README.md) and [economic detail](../../runs/w3s2/diversity/economic/README.md)
- [LMP comparison](../../runs/w3s2/diversity/lmp/compare.html), [low-price site substitutions](../../runs/w3s2/low_price_swap/README.md) and [correlated corridors](../../runs/w3s2/low_price_swap/corridors/README.md)
- [West corridor around 3038](../../runs/w3s2/west_corridor/README.md), [competition near 1041](../../runs/w3s2/farwest/README.md) and [shifts from 2113](../../runs/w3s2/shift2113/README.md)
- [Effective energy cost](../../runs/w3s2/service_price/README.md) and [single-site comparisons](../../runs/w3s2/single_1501/README.md)

### Battery sizing and allocation

- [Initial 1,520 MW study](../../notes/week3/W3S2_results.md) and [interactive comparison](../../notes/week3/W3S2_comparison.html)
- [Capped rivals](../../notes/week3/W3S2_capped_rivals.md), [one additional MW per site](../../runs/w3s2/plus1/comparison.md) and [smaller batteries](../../notes/week3/W3S2_battery_threshold.md)
- [Moving storage between regions](../../runs/w3s2/placement/README.md), [1,495 MW redistribution](../../runs/w3s2/rebalance/README.md) and [nine-site sizing](../../runs/w3s2/trim/README.md)
- [1,500 versus 1,505 MW](../../runs/w3s2/battery_1500_1505/README.md) and [selective 75% coverage](../../runs/w3s2/select75/README.md)

### Rival behavior

- [Inferred Week 2 winning layout](../../analysis/week2/results/submission2/winner_study/README.md), [five constructed lineups](../../runs/w3s2/live/README.md) and [replay against the nine-site bid](../../runs/w3s2/rival_replay_1504p2/README.md)
- [Five-site rival](../../runs/w3s2/compare_194/README.md), [storage ratios](../../runs/w3s2/ratio_194/README.md), [runner-up allocations](../../runs/w3s2/ratio_194/runner_up/README.md) and [load transfers](../../runs/w3s2/transfers_194/README.md)
- [Eight-site copies](../../runs/w3s2/copy1505/README.md) and [shared ranks under copying](../../runs/w3s2/copy1505/ranks/README.md)

Open the interactive HTML files locally. The [analysis source](../../analysis/week3/) and compact evidence are tracked. Generated grid matrices, per-probe arrays and most dispatch caches remain local. Run `shasum -a 256 -c submission_archive/week_3_submission_2/SHA256SUMS` from the repository root to verify the preserved inputs, decisions and submissions.
