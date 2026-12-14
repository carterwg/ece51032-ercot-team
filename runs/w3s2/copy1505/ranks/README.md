# W3S2 results when a rival copies our eight sites

We kept the [1,500 MW load and 1,505 MW battery bid](../fixed_layout.csv) fixed. In each of the 46 original lineups the closest rival copied the bid exactly and began level with us. Both teams were cut in all 46 cases. We shared first overall in 28, with no outright wins.

The W3S2 column counts only this round's score. Overall ranks include assumed prior deficits for the other rivals. Those standings are hypothetical. Each rank counts the teams strictly ahead plus one. The bundled leaderboard sorts exact ties by team ID and assigns sequential positions. A smaller numerical difference in the solver can also split an economic tie. Any real starting advantage over a copier carries through if both earn precisely the same score.

| Rivals | Trials | W3S2 ranks 1 / 2 / 3 | Overall ranks 1 / 2 / 3 | Worst overall position if ties split | Lowest MW each |
|---|---:|---:|---:|---:|---:|
| One exact copy | 46 | 21 / 12 / 13 | 28 / 15 / 3 | 4 | 1,245.43 |
| Two exact copies | 46 | 22 / 13 / 11 | 29 / 15 / 2 | 4 | 1,166.24 |
| One exact copy with eight diversified rivals, level starts | 12 | 6 / 5 / 1 | 6 / 5 / 1 | 4 | 975.96 |

## What let other teams win

All 18 overall winners who beat our pair received more MW. Of these, 14 received all 1,500 MW and 13 requested 1,500 MW of batteries. In the low-price rush, even 1,245.43 MW each was enough for shared first. Scenarios 187, 194 and 203 were our three shared thirds overall.

In scenario 194 the winner requested 300 MW and 225 MW of batteries at each of 8126, 8060, 8112, 8127 and 2113. Both leading teams received their entire request.

| Scenario 194 | Award in MW | W3S2 score in billions | Previous deficit in billions | Overall lead over us in billions |
|---|---:|---:|---:|---:|
| R6 | 1,500.00 | 51.254 | 0.250 | 5.081 |
| R3 | 1,500.00 | 50.772 | 0.750 | 4.099 |
| us | 1,356.30 | 45.923 | 0.000 | 0.000 |
| R2 (copy) | 1,356.30 | 45.923 | 0.000 | 0.000 |

## Can fifth or worse happen?

These are deliberately constructed examples based on the most constrained diversified lineup, spread_08. Everyone starts level in the table. They are separate from the main 46 and give no estimate of probability.

| Change to spread_08 | MW per copy | Teams ahead | Shared rank | Possible positions |
|---|---:|---|---:|---:|
| Original diversified lineup | 975.96 | R3 R6 | 3 | 3–4 |
| Exchange sites among four rivals | 975.96 | R3 R6 R8 R9 | 5 | 5–6 |
| Exchanges and R4 fully self-powered | 975.96 | R3 R4 R6 R8 R9 | 6 | 6–7 |
| Exchanges and R4 and R7 fully self-powered | 976.46 | R3 R4 R6 R7 R8 R9 | 7 | 7–8 |

R2 traded 187.5 MW each at 3135 and 1063 for 375 MW of R8's request at 7150. R9 traded 150 MW each at 8075 and 8078 for R5's 300 MW at 3056. Battery MW followed load MW. These trades preserved demand, storage and generation at every bus and each team's total request. Four rivals then beat us with 1,000, 1,050, 1,146.70 and 1,214.83 MW. Self-powered variants replace the specified rivals' batteries with private generation.

Two additional variants deliberately reassigned an existing lineup's starting deficits to put stronger teams closer. The exchanges yielded fifth in rank_tight5. With R4 fully self-powered and R9 backing 150 MW at 5359 with generation, we placed sixth in rank_tight6. The copy began level with us in both tests.

## Verification and data

All results use 120 hours and retain prior assets. For the 46 main tests we solved identical requests with equal allocation fractions and checked dispatch and scoring for the individual teams. In the 45 cases with a second, ungrouped solution, the copies differed by at most 0.022 MW before enforcing equality. The rank relative to all other teams was unchanged in every comparison. For supplemental results with small solver differences the tables use the mean across identical bids. The game CSV validator accepted all distinct bids in the constructed tests.

- [All 18 one-copy losses](one_copy_losses.csv) include the winning buses, battery, awarded MW and score gap in millions.
- [Every team](teams.csv) includes bids, bills, prior deficits and ranks. Each site entry lists bus, load MW, generator MW and battery MW. Rival IDs apply within a lineup.
- [All trials](ranks.csv), [summary](rank_summary.csv) and [constructed bids and prior deficits](constructed_bids.json) include the other sensitivity tests. Lineups overlap across test families and should be read separately.
