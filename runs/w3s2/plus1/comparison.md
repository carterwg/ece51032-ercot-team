# W3S2 · One extra MW at each site

We held the eight bus requests at 1,500 MW total, with no private generation. Both bids faced identical rivals, the same starting gaps and all 120 periods. The 105 cases reuse the comparison set from the original study. The ranking assumes zero prior lead over the closest rival. These are modeled outcomes.

| Bus | Requested MW | Original storage MW | Proposed storage MW | Proposed MWh |
|---|---:|---:|---:|---:|
| 1047 | 200 | 202.667 | 201 | 804 |
| 6076 | 100 | 101.333 | 101 | 404 |
| 7077 | 75 | 76.000 | 76 | 304 |
| 7080 | 675 | 684.000 | 676 | 2704 |
| 7150 | 150 | 152.000 | 151 | 604 |
| 7187 | 75 | 76.000 | 76 | 304 |
| 8159 | 125 | 126.667 | 126 | 504 |
| 1041 | 100 | 101.333 | 101 | 404 |
| **Total** | **1,500** | **1,520** | **1,508** | **6,032** |

## 105 paired scenarios

| Storage | Outright first | Fourth or worse | Full awards | Mean award | Lowest award | Wins minus twice severe losses |
|---|---:|---:|---:|---:|---:|---:|
| 1,520 MW | 96 | 1 | 90 | 1,481.70 MW | 1,104.19 MW | 94 |
| 1,508 MW | 88 | 5 | 75 | 1,450.94 MW | 825.00 MW | 78 |

Both designs received 1,500 MW in 75 cases. The +1 design saved $16.8M of capital per full award. On those matched full awards its ten-year score changed by an average of +17.43 million dollars including electricity. Across all cases the mean score change was -1021.66 million dollars. Each case gets equal weight.

Rank was unchanged in 95 cases. Awarded MW at every site matched to within 0.00001 MW in 76. The +1 design gained 0 first places and lost 8. It retained the full award in 75 of the 90 cases where the original bid received it.

In cases 048 and 078, the +1 design lost the entire 675 MW request at 7080. The other seven sites kept their full awards. The original bid received all 1,500 MW and finished first in both cases.

At 7080, storage changes from 684 to 676 MW, removing 32 MWh of the 48 MWh reduction. Bus 7080 accounts for 95.0% of gross reductions in awarded site MW across the 105 pairs, before any offsetting gains at other sites. The allocator considers multi-hour energy and network constraints, so P greater than load alone does not guarantee the same award.

## Cases where cumulative rank changed

| Case | Rival mix | Award with 1,520 MW | Award with 1,508 MW | Original rank | +1 rank |
|---|---|---:|---:|---:|---:|
| holdout_001 | storage | 1,500.000 | 1,474.377 | 1 | 2 |
| holdout_022 | storage | 1,421.122 | 1,259.793 | 1 | 2 |
| holdout_027 | optimized | 1,300.000 | 929.607 | 2 | 5 |
| holdout_034 | optimized | 1,467.183 | 1,468.705 | 3 | 2 |
| holdout_036 | storage | 1,500.000 | 1,207.449 | 1 | 3 |
| holdout_048 | optimized | 1,500.000 | 825.000 | 1 | 5 |
| holdout_050 | storage | 1,500.000 | 1,462.063 | 1 | 3 |
| holdout_057 | storage | 1,500.000 | 1,308.564 | 1 | 3 |
| holdout_076 | optimized | 1,500.000 | 838.774 | 1 | 4 |
| holdout_078 | storage | 1,500.000 | 825.000 | 1 | 5 |

## Separating total storage and placement

These diagnostic examples include the two cases from our earlier discussion and six selected cases where the rank changed, including two complete cuts at 7080. The cells show awarded MW and rank. Proportional storage keeps the same battery-to-load ratio at each bus. Equal extra storage adds the same MW per bus. None of these examples count as additional independent trials.

| Case | 1,520 proportional | 1,508 with +1 per site | 1,508 proportional | 1,520 with +2.5 per site |
|---|---:|---:|---:|---:|
| dev_006 | 1,500.00 / #1 | 1,004.49 / #5 | 1,004.21 / #5 | 1,006.92 / #5 |
| dev_018 | 1,500.00 / #1 | 1,500.00 / #1 | 1,500.00 / #1 | 1,500.00 / #1 |
| holdout_001 | 1,500.00 / #1 | 1,474.38 / #2 | 1,500.00 / #1 | 1,500.00 / #1 |
| holdout_022 | 1,421.12 / #1 | 1,259.79 / #2 | 1,187.52 / #2 | 1,423.35 / #1 |
| holdout_027 | 1,300.00 / #2 | 929.61 / #5 | 929.31 / #5 | 931.81 / #5 |
| holdout_036 | 1,500.00 / #1 | 1,207.45 / #3 | 1,500.00 / #1 | 1,206.69 / #3 |
| holdout_048 | 1,500.00 / #1 | 825.00 / #5 | 930.94 / #5 | 825.00 / #5 |
| holdout_078 | 1,500.00 / #1 | 825.00 / #5 | 1,500.00 / #1 | 1,500.00 / #1 |

## 20 additional stress tests including one control

| Storage | Outright first | Fourth or worse | Full awards | Mean award | Lowest award | Wins minus twice severe losses |
|---|---:|---:|---:|---:|---:|---:|
| 1,520 MW | 7 | 12 | 4 | 1,149.23 MW | 621.42 MW | -17 |
| 1,508 MW | 6 | 14 | 1 | 1,104.51 MW | 621.33 MW | -22 |

These variants reuse one rival background and deliberately cause collisions. They are excluded from the 105-scenario decision.

[All 105 matched cases](paired.csv) · [Site awards](paired_sites.csv) · [Starting standings](paired_standings.csv) · [Stress pairs](../plus1_stress/paired.csv) · [Original recommendation](../choices/lp_trim_1520/team07_week3_sub2.csv) · [Test CSV](../choices/plus1_1508/team07_week3_sub2.csv)
