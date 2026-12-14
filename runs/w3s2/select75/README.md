# W3S2 · Testing 75% battery coverage on selected sites

**The preferred choice is the full 1,505 MW bid.** The original 1,505 MW bid won 44 of 46 scenarios overall. The best win count among 19 smaller bids was 44. All 19 smaller bids reduced the mean score.

The 1041 reduction won 44 overall and secured the full 1,500 MW in 39 cases, compared with 39 for the original. Its mean score decreased by $91.83M.

[Validated 1,505 MW bid used as the baseline](original_1505/team07_week3_sub2.csv). This is a separate analysis copy. The existing file in the submission folder used the older 1,520 MW layout at the time of the comparison. No submission file was changed or uploaded.

## Compare one change at a time

| Buses at 75% | Battery MW | Overall wins | W3S2 wins | 4th or worse | Full awards | Mean MW | Higher score | Mean score change ($M) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Original** | 1,505 | 44 | 39 | 0 | 39 | 1,492.06 | — | +0.00 |
| 1041 | 1,485.25 | 44 | 39 | 0 | 39 | 1,488.53 | 42 | -91.83 |
| 1047 | 1,454.6 | 39 | 32 | 1 | 30 | 1,453.63 | 31 | -1,244.56 |
| 2091 | 1,486.1 | 33 | 26 | 0 | 17 | 1,449.81 | 18 | -1,418.78 |
| 6076 | 1,479.6 | 30 | 22 | 0 | 17 | 1,455.37 | 19 | -1,219.61 |
| 7390 | 1,472.4125 | 25 | 13 | 1 | 7 | 1,404.65 | 7 | -2,945.56 |
| 8159 | 1,472.87 | 23 | 16 | 1 | 10 | 1,399.18 | 10 | -3,131.02 |
| 7079 | 1,379.3 | 23 | 19 | 10 | 18 | 1,303.88 | 22 | -6,265.81 |
| 2113 | 1,429.8675 | 16 | 13 | 9 | 10 | 1,279.32 | 10 | -7,163.20 |

Each row uses the same 46 rival lineups. Higher score counts how often our W3S2 score increased compared with the original bid facing the same nine rivals. An overall win means sole first place after including assumed earlier score gaps. The closest rival starts level with us. A W3S2 win uses only this round. The last column gives the mean score change under equal scenario weights. Totals are from the model and do not estimate actual winning probabilities.

## What happens at 1041

Reducing the 75 MW site's battery from 76 to 56.25 MW (225 MWh) brings the portfolio to 1,485.25 MW. The other seven sites keep their original batteries. With full service on both bids, the smaller battery saves $27.65M, before changes in the power bill. Across the 39 common full awards, the mean score change including electricity is +$27.62M.

The score improved in 42 cases by an average of $28.96M. The 4 decreases averaged $1,360.09M. The overall winner status changed in 0 cases. The table includes every lower score or change in full service or overall win status.

| Scenario | MW before | MW after | Overall rank before → after | Score change ($M) |
|---|---:|---:|---:|---:|
| live_02_price | 1,359.27 | 1,284.38 | 1 → 1 | -2,539.99 |
| live_04_diversified | 1,490.06 | 1,414.80 | 1 → 1 | -2,536.48 |
| holdout_189 | 1,457.97 | 1,446.86 | 1 → 1 | -349.06 |
| holdout_190 | 1,498.05 | 1,495.32 | 1 → 1 | -14.82 |

For the 42 holdout lineups, the average score change was +$18.61M. For the four custom lineups it was −$1,251.45M. Both groups count toward the primary result. The [1041 breakdown](focus_1041.csv) separates lost load value net of site costs, battery savings and changes in electricity expense, all in millions of game dollars.

## How much does the answer depend on rival behavior?

In the low-price rush and diversified lineups, the smaller bid lost all 75 MW at bus 1041. Our overall rank stayed first both times. In the other 44 lineups the smaller bid gained an average of $19.37M. The two complete cuts cost an average of $2,538.23M. If those two cases together received 0.76% of the weight, the two bids would have equal mean scores. Equal weights across all 46 assign them 4.35%. This calculation keeps the mix within each group fixed. It is a sensitivity check based on observed damage, and gives no estimate of how likely those cuts are.

The two bids had the same number of first places under 17 of 17 [starting-score assumptions](standings_1041.csv). These include scoring W3S2 alone, changing which rival starts level with us, varying small leads and bringing more rivals close to us. These comparisons reuse the dispatch outcomes.

## Protect the four sites that had cuts

In the original 46 cases, 6076, 7079, 7390 and 2113 were the only sites that experienced cuts. We kept all four original batteries and tested every pair, triple and the full group of the four remaining sites. This selection rule leaves 1047, 8159, 1041 and 2091 eligible for reductions. Results exclude combinations that reduce a protected site along with another site.

| Buses at 75% | Battery MW | Overall wins | W3S2 wins | 4th or worse | Full awards | Mean MW | Higher score | Mean score change ($M) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Original** | 1,505 | 44 | 39 | 0 | 39 | 1,492.06 | — | +0.00 |
| 1047, 1041 | 1,434.85 | 39 | 33 | 1 | 30 | 1,448.77 | 31 | -1,382.52 |
| 1041, 2091 | 1,466.35 | 31 | 24 | 0 | 16 | 1,445.95 | 16 | -1,522.15 |
| 1047, 2091 | 1,435.7 | 30 | 23 | 1 | 15 | 1,414.56 | 15 | -2,555.37 |
| 1047, 1041, 2091 | 1,415.95 | 29 | 21 | 1 | 14 | 1,408.85 | 14 | -2,722.14 |
| 8159, 1041 | 1,453.12 | 23 | 15 | 1 | 11 | 1,395.50 | 11 | -3,228.31 |
| 1047, 8159 | 1,422.47 | 20 | 13 | 2 | 9 | 1,362.09 | 10 | -4,330.32 |
| 8159, 2091 | 1,453.97 | 20 | 15 | 2 | 8 | 1,358.43 | 8 | -4,500.59 |
| 1047, 8159, 1041 | 1,402.72 | 19 | 13 | 2 | 9 | 1,356.24 | 9 | -4,502.66 |
| 8159, 1041, 2091 | 1,434.22 | 19 | 14 | 2 | 7 | 1,354.26 | 8 | -4,614.60 |
| 1047, 8159, 2091 | 1,403.57 | 14 | 10 | 4 | 7 | 1,323.08 | 7 | -5,640.26 |
| 1047, 8159, 1041, 2091 | 1,383.82 | 14 | 10 | 4 | 6 | 1,317.01 | 7 | -5,819.58 |

## Direct contest with the original bid

In a separate experiment the closest rival submitted the original 1,505 MW bid. We submitted the version with 56.25 MW at 1041. Eight other rivals retained their original bids. Both competing bids started level. The direct comparison tests a specific copying risk and is separate from the 46 original lineups.

| Same market | Original bid | Smaller battery at 1041 |
|---|---:|---:|
| Higher score than the other bid | 37 | 9 |
| Sole first overall out of ten teams | 22 | 5 |
| Average award in MW | 1,387.11 | 1,355.68 |

The original earned a higher score every time it received more MW at 1041. The smaller bid won each time the 1041 awards were equal. Across all 46 contests the smaller bid received 31.43 MW less on average at 1041, with a mean score change of −$1,055.22M. The two bids matched to within 0.03 MW at each of the other seven sites. [Direct contest results](duel_1041.csv)

## Model and checks

- All 20 layouts request 1,500 MW at the same eight sites with no local generation and four-hour storage. At selected sites power equals 75% of that site's requested load. Each layout passed the course CSV validator and the check for unused site IDs.
- Rival batteries are capped at their grid request in the 46 original fields. This excludes the extra-storage stress case. The direct contest is the only set with a rival using our 1,505 MW bid.
- Each solve keeps the W3S1 assets connected. Only new requests are cut. The model reoptimizes allocation and checks 120 hours of dispatch with battery discharge limited to site load. The score reconciliation uses awarded batteries, the discounted electricity bill and the value of served load net of site cost. The original 46 results were reused and audited.
- Severe means fourth overall or worse. The risk comparison subtracts two wins for each such finish. The tables sort by that metric, then outright wins and mean score. We kept the selected bid unchanged.

[Summary and changes in wins](summary.csv) · [All 920 matched rows](by_scenario.csv) · [Tested site layouts](layouts.csv)
