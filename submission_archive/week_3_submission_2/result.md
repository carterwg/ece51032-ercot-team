# Week 3 Submission 2 record

Team 07 confirmed submission of the [ten-site CSV](team07_week3_sub2.csv) on December 13, 2026. The [course checker](validator.json) accepted all ten sites for the 120-hour, 1,500 MW configuration. The [working copy](../../submissions/week3/team07_week3_sub2.csv) is byte-for-byte identical. The CSV contains only the new sites. All use four-hour batteries and zero private generation.

**Official award, rank and score were unavailable at closeout.** The table below records the tested strategy. No simulated result has been entered as a course result.

| Bus | Connection MW | Battery MW | Energy MWh |
|---|---:|---:|---:|
| 1047 | 300 | 300.33306 | 1201.33224 |
| 7079 | 350 | 350.58285 | 1402.33140 |
| 8159 | 100 | 100.73272 | 402.93088 |
| 1041 | 100 | 100.83263 | 403.33052 |
| 2091 | 75 | 75.1249 | 300.4996 |
| 8155 | 75 | 75.31224 | 301.24896 |
| 1053 | 175 | 175.72856 | 702.91424 |
| 8126 | 100 | 100.41632 | 401.66528 |
| 8060 | 50 | 50.20816 | 200.83264 |
| 1081 | 175 | 175.72856 | 702.91424 |
| **Total** | **1,500** | **1,505** | **6,020** |

## Selection evidence

We used a mixed-integer quadratic model to propose sites and load sizes. For each finalist, the replay recalculated allocations and energy prices for all ten teams. The 46 original lineups guided the search. The next 56 used fresh seeds with the bids fixed.

| Bid | First overall in original 46 | First overall in fresh 56 | Full awards in 102 | Minimum MW |
|---|---:|---:|---:|---:|
| Original eight sites | 44 | 51 | 87 | 1,359.27 |
| Revised eight sites | 45 | 56 | 89 | 1,355.26 |
| **Submitted ten sites** | **45** | **56** | **87** | **1,417.83** |
| Eleven sites | 46 | 55 | 88 | 1,390.89 |

All three finalists won 101 of 102 simulated overall standings. The ten-site bid had the highest minimum award and won every fresh comparison. It won 95 rounds when all teams started level. Its average allocation was 1,497.53 MW. In the 76 cases where the original and submitted bids received all requested load, the ten-site bid paid $20.25/MWh versus $19.95/MWh for the original. Changes in allocations helped protect rank despite the higher bill.

See the [decision report](../../runs/w3s2/miqp/report.md), [rival analysis](rival_strategies.md) and [study index](README.md) for the scenarios and limitations.
