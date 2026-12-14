# W3S2 · Team 07 bid decision

**Team 07 submitted the [10-site bid](../../../submission_archive/week_3_submission_2/team07_week3_sub2.csv) to protect first place.** It won 101 of 102 modeled overall standings, including all 56 fresh lineups, versus 95 and 51 for the current bid. It had the highest minimum award of any of the three finalists. It requests 1,500 MW of new demand, 1,505 MW of battery power and 6,020 MWh of energy. The [course validator](balance_bill_regret5/validator.json) accepted the exact file. The earlier [eight-site reference](../select75/original_1505/team07_week3_sub2.csv) is preserved separately. All rankings here are simulations.

All three MIQP finalists won 101 times and placed second once. None finished fourth or lower, so counting each severe loss as two lost wins left them tied. I favored performance on fresh lineups, then protection against a large cut. The [11-site bid](balance_bill_regret1/team07_week3_sub2.csv) is the choice for the highest mean score and most round wins. The [new eight-site bid](pivot_regret3/team07_week3_sub2.csv) received the most full awards but also the largest cut.

## Results used for the decision

These are simulated results against nine synthetic rivals per lineup. Overall standings assume zero lead over the closest rival and estimated deficits for the rest. Round standings treat every team as starting level. A full award means every site received its entire request. Score changes are mean differences from the original in millions of discounted game dollars.

### All 102 lineups

| Bid | Overall firsts | Round firsts | Full awards | Mean MW | Minimum MW | Mean score change ($M) | Worst rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Original 8](../select75/original_1505/team07_week3_sub2.csv) | 95 / 102 | 86 / 102 | 87 / 102 | 1494.2 | 1359.3 | — | 3 |
| [New 8](pivot_regret3/team07_week3_sub2.csv) | 101 / 102 | 93 / 102 | 89 / 102 | 1496.7 | 1355.3 | +63.7 | 2 |
| [New 10](balance_bill_regret5/team07_week3_sub2.csv) | 101 / 102 | 95 / 102 | 87 / 102 | 1497.5 | 1417.8 | +75.8 | 2 |
| [New 11](balance_bill_regret1/team07_week3_sub2.csv) | 101 / 102 | 96 / 102 | 88 / 102 | 1497.7 | 1390.9 | +91.7 | 2 |

### The 56 lineups excluded from optimization

| Bid | Overall firsts | Round firsts | Full awards | Mean MW | Minimum MW | Mean score change ($M) | Worst rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Original 8](../select75/original_1505/team07_week3_sub2.csv) | 51 / 56 | 47 / 56 | 48 / 56 | 1496.0 | 1412.0 | — | 3 |
| [New 8](pivot_regret3/team07_week3_sub2.csv) | 56 / 56 | 51 / 56 | 49 / 56 | 1496.4 | 1355.3 | -11.4 | 1 |
| [New 10](balance_bill_regret5/team07_week3_sub2.csv) | 56 / 56 | 51 / 56 | 48 / 56 | 1497.2 | 1425.0 | -2.4 | 1 |
| [New 11](balance_bill_regret1/team07_week3_sub2.csv) | 55 / 56 | 51 / 56 | 48 / 56 | 1497.9 | 1400.0 | +35.5 | 2 |

The first 28 fresh lineups brought the three finalists to a tie at 73 wins across the first 74 comparisons. We kept the exact bids fixed for one more set of 28. All three won all 28. The combined total treats every lineup equally and includes the original training cases. Neither the combined nor the fresh result guarantees an outcome in class.

### The 46 original lineups used to guide the search

| Bid | Overall firsts | Round firsts | Full awards | Mean MW | Minimum MW | Mean score change ($M) | Worst rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Original 8](../select75/original_1505/team07_week3_sub2.csv) | 44 / 46 | 39 / 46 | 39 / 46 | 1492.1 | 1359.3 | — | 2 |
| [New 8](pivot_regret3/team07_week3_sub2.csv) | 45 / 46 | 42 / 46 | 40 / 46 | 1497.1 | 1421.2 | +155.1 | 2 |
| [New 10](balance_bill_regret5/team07_week3_sub2.csv) | 45 / 46 | 44 / 46 | 39 / 46 | 1498.0 | 1417.8 | +170.9 | 2 |
| [New 11](balance_bill_regret1/team07_week3_sub2.csv) | 46 / 46 | 45 / 46 | 40 / 46 | 1497.4 | 1390.9 | +160.0 | 1 |

## Why the team chose 10 sites

| Bus | Load MW | Battery MW |
|---|---:|---:|
| 1047 | 300 | 300.33306 |
| 7079 | 350 | 350.58285 |
| 8159 | 100 | 100.73272 |
| 1041 | 100 | 100.83263 |
| 2091 | 75 | 75.12490 |
| 8155 | 75 | 75.31224 |
| 1053 | 175 | 175.72856 |
| 8126 | 100 | 100.41632 |
| 8060 | 50 | 50.20816 |
| 1081 | 175 | 175.72856 |
| **Total** | **1,500** | **1,505** |

- **Standings risk.** Swapping the starting tie with each of the nine rivals gave the 10-site bid 910 overall firsts across 918 standings calculations, the new eight-site bid 908, the 11-site bid 904 and the original 859. These calculations reuse the same 102 physical lineups. The tiny differences among the finalists could change under other rival assumptions.
- **Service.** The ten-site bid and the original each received full awards 87 times. Average service rose by 3.29 MW. The largest cut shrank from 140.73 to 82.17 MW. The worst ten-site case was the live price-crowding scenario 211, where 7079 lost 53.95 MW and 1041 lost 28.22 MW.
- **Price.** The ten-site bid and the original both received full service 76 times. In those matched cases the ten-site bid paid $20.25/MWh against $19.95/MWh for the original, an extra $27.30M per game on average. Its load-weighted LMP was $0.31/MWh higher. The higher win count came from allocation changes.
- **Score.** The ten-site bid raised our average score by $75.77M across all 102 lineups. It raised our own score in only 32 of them. Average gains of $120.02M from serving more load outweighed $39.61M of additional electricity costs and $4.63M of extra capital charged on awarded storage. On the 56 fresh lineups its average score was $2.40M below the original even though it won five more times.

### Electricity on a common set of 73 full awards

| Bid | Effective price paid ($/MWh) | Load-weighted LMP ($/MWh) |
|---|---:|---:|
| Original 8 | 19.95 | 20.15 |
| New 8 | 20.15 | 20.37 |
| New 10 | 20.24 | 20.45 |
| New 11 | 20.15 | 20.36 |

All four bids received the entire 1,500 MW in these lineups. The effective price uses purchases after battery scheduling. The LMP column weights hourly bus prices by flat site loads. The 11-site option saved about $0.09/MWh relative to the 10-site option here and won one more round across all 102.

## What changed the rankings

### How the finalists recovered 196 and 201

On both original losses the three alternatives kept all 1,500 MW. The change in rival awards made the difference. Each row is a separate full simulation against the same nine rival bids.

| Bid | R9 award in 196 | R8 award in 201 | Our overall margin in 173 |
|---|---:|---:|---:|
| Original 8 | 1,500 MW | 1,500 MW | +$9.96M |
| New 8 | 1,241.71 MW | 1,443.65 MW | −$17.73M |
| New 10 | 1,244.69 MW | 1,440 MW | −$8.22M |
| New 11 | 1,260.77 MW | 1,440 MW | +$3.02M |

The new eight-site layout kept 2113 at 300 MW. It removed 6076 and 7390, added 8155 and 1053, and reduced 7079 to 350 MW. Both the ten- and eleven-site alternatives left 2113 as well as 6076 and 7390. These are coordinated changes. The simulations do not establish that any one bus caused the outcome by itself.

Case 173 explains why our own bill alone can be misleading. The new eight-site layout saved us $5.58M and saved R9 $33.27M. With both sides fully served, that $27.69M relative swing flipped a $9.96M advantage into a $17.73M deficit.

### A risk shared by all three new bids

In fresh case 35 the original served the entire request. The new 8, 10 and 11 lost 144.74, 75 and 100 MW respectively at 8155. They each still won overall. This example shows why I count first places and full awards separately. It also identifies a concrete risk if the real field resembles this lineup.

For the ten-site bid, 173 was the only overall loss. Both sides were fully served. We saved $7.07M relative to the original bid while R9 saved $25.25M, enough to reverse the result. In contrast, the 11-site bid cleared all 46 original comparisons. Its only overall loss was fresh case 15 by $9.35M.

## Scenario 194 follow-up

In the original lineup, the ten-site bid finished first and R6 received 1,342.11 MW. Replacing a second rival with a copy of the ten-site bid reversed the outcome. R6 received 1,500 MW and won, while the two copies each received 1,472.70 MW and tied for third. These additional tests are outside the 102 comparisons. See the [rival analysis](../../../submission_archive/week_3_submission_2/rival_strategies.md) and [paired cases](rival194/comparison.csv).

## Evidence

[Method and rerun instructions](method.md) · [Finalist metrics](finalists.csv) · [All 408 paired rows](all_cases.csv) · [Original panel](final_summary.csv) · [First fresh panel](validation_summary.csv) · [Tie-break panel](tiebreak_summary.csv) · [Standings checks](checks.csv)

The result is conditional on the reconstructed network carryover, the modeled competition and the assumed prior standings. Rival battery power was capped at the grid-dependent load of each site. The optimizer fixed our total battery budget and searched for a better distribution of load. The full dispatch simulations determined the reported awards, prices and rankings.
