# Week 3 submission 2 • Moving load to the five buses from scenario 194

**Test 8 keeps all 43 prior first places and wins 45 of 47.** Among layouts that kept every win, the comparison prioritizes cumulative first places, then fewer finishes below third and higher mean score. The smallest positive margin in this layout is $11.08M in 173.

All bids request 1,500 MW with 1,504.20 MW / 6,016.80 MWh of storage and no new generation. Each bid faces [the same 47 simulated lineups](../live/all_fields.json) with the same nine rivals and Week 3 submission 1 carryover in each comparison. Scenario 194 keeps its original R6 entry. The final live case deliberately tests rivals with extra storage.

A win means sole first place on cumulative score, starting level with our nearest rival and keeping the previously modeled gaps to the others. Round wins compare submission 2 scores alone. Each scenario counts once. The original four losses were 168, 194, 196 and 201. A retained win is one of the other 43 specific scenarios.

| Test | Moved MW | Kept of 43 | Gained | Gave up | Wins of 47 | Round wins | Full awards | Minimum MW | Mean score change ($M) |
|---|---:|---:|---|---|---:|---:|---:|---:|---:|
| 0 | 0 | 43 | — | — | 43 | 42 | 44 | 1,497.62 | +0.00 |
| 1 | 100 | 40 | 168 | 173, 176, 209 | 41 | 40 | 38 | 1,221.65 | -307.45 |
| 2 | 200 | 39 | 168 | 173, 176, 182, 209 | 40 | 38 | 34 | 1,221.13 | -639.60 |
| 3 | 300 | 38 | 168, 194 | 173, 176, 182, 183, 209 | 40 | 36 | 32 | 1,221.55 | -1,117.23 |
| 4 | 100 | 43 | — | — | 43 | 42 | 45 | 1,497.62 | -2.34 |
| 5 | 200 | 43 | — | — | 43 | 40 | 42 | 1,375.00 | -109.33 |
| 6 | 300 | 43 | 168 | — | 44 | 42 | 42 | 1,375.00 | -191.12 |
| 7 | 300 | 32 | 168, 196, 201 | 173, 174, 182, 187, 188, 192, 195, 198, 199, 200, 209 | 35 | 28 | 25 | 1,195.19 | -1,959.84 |
| 8 | 300 | 43 | 168, 194 | — | 45 | 39 | 39 | 1,359.36 | -276.60 |
| 9 | 300 | 43 | 168, 194 | — | 45 | 39 | 38 | 1,359.96 | -395.51 |
| 10 | 300 | 42 | 168, 194 | 182 | 44 | 41 | 40 | 1,403.08 | -155.90 |

## Test 8 and the original four losses

The rival columns track the team that originally beat us in each lineup. The last column compares our new score with the highest rival score after the transfer and starting gaps. A different team can become our closest competitor.

| Scenario | Prior winner | Their MW before | Their MW after | Our MW after | Our new rank | Margin ($M) |
|---|---|---:|---:|---:|---:|---:|
| 168 | R5 | 1,500.00 | 1,100.04 | 1,500.00 | 1 | +5,084.34 |
| 194 | R6 | 1,500.00 | 1,380.48 | 1,500.00 | 1 | +821.76 |
| 196 | R9 | 1,500.00 | 1,500.00 | 1,500.00 | 2 | -239.77 |
| 201 | R8 | 1,500.00 | 1,500.00 | 1,500.00 | 2 | -205.15 |

In 194 both R6 and R2 originally scored above us. R2's new award was 1,450.13 MW. Our bill changed by $+12.68M in 168 and $+19.07M in 194.

Across the 38 scenarios where both layouts got full awards, the mean change in our bill was +9.57 million dollars. Positive means more expensive. Our mean award across all 47 changed from 1,499.88 to 1,492.00 MW. The smallest award was 1,359.36 MW in live_02_price.

Counting only W3S2 scores, this layout added first places in 168, 194 and gave up first places in 175, 182, 189, live_02_price, live_05_extra. The 43-win requirement refers to cumulative standings.

### Where test 8 received less than 1,500 MW

| Scenario | Award (MW) | Bus and cut (MW) | Cumulative rank | Round rank |
|---|---:|---|---:|---:|
| 182 | 1,392.84 | 6076 (0.246), 7390 (106.913) | 1 | 3 |
| 189 | 1,457.52 | 7390 (39.979), 2113 (2.505) | 1 | 2 |
| 190 | 1,498.33 | 2113 (1.672) | 1 | 1 |
| 204 | 1,489.41 | 2113 (10.591) | 1 | 1 |
| live_02_price | 1,359.36 | 7079 (140.645) | 1 | 2 |
| live_03_capacity | 1,447.03 | 7079 (52.970) | 1 | 1 |
| live_04_diversified | 1,490.06 | 7079 (0.372), 2113 (9.570) | 1 | 1 |
| live_05_extra | 1,489.41 | 2113 (10.593) | 1 | 2 |

### Why storage placement matters

In scenario 209 we repeated the same load move with storage following load proportionally. We received 1,436.20 MW and ranked 2. Redistributing storage within the same budget gave us 1,500.00 MW and rank 1. The proportional control is a targeted check. Only full 47-scenario runs appear in the main comparison.

### Exact settings for test 8

| Bus | Load (MW) | Storage power (MW) | Storage energy (MWh) |
|---|---:|---:|---:|
| 1047 | 200 | 200.4000 | 801.6000 |
| 6076 | 100 | 100.4000 | 401.6000 |
| 7079 | 500 | 500.7000 | 2002.8000 |
| 7390 | 125 | 126.3375 | 505.3500 |
| 8159 | 125 | 125.8800 | 503.5200 |
| 1041 | 75 | 75.2000 | 300.8000 |
| 2091 | 75 | 75.1500 | 300.6000 |
| 2113 | 300 | 300.1325 | 1200.5300 |
| **Total** | **1,500** | **1,504.20** | **6,016.80** |

## What moved

Test 0 is the [original nine-site bid](../choices/trim_1504p2/team07_week3_sub2.csv). Tests 1–3 reduce the largest site, bus 7079, by 100, 200 and 300 MW respectively. Each divides that load equally among 8126, 8060, 8112, 8127 and 2113. The storage moves in proportion to each donor's original storage-to-load ratio. Tests with extra battery changes keep the same overall storage budget.

* Test 4 moves load from 8159 (100 MW) to 2113 (100 MW).
* Test 5 moves load from 7150 (100 MW), 7390 (50 MW), 6076 (50 MW) to 2113 (200 MW).
* Test 6 moves load from 7150 (100 MW), 7390 (75 MW), 7079 (125 MW) to 2113 (300 MW). [Validated candidate CSV](../choices/transfer_300_7150x100-7390x75-7079x125_2113/team07_week3_sub2.csv)
* Test 7 moves load from 7077 (100 MW), 6076 (100 MW), 7390 (100 MW) to 2113 (300 MW). The additional storage changes are +0.3500 MW at 7150, +0.4500 MW at 7390, +0.2500 MW at 8159, -1.0500 MW at 2113.
* Test 8 moves load from 7077 (125 MW), 7150 (100 MW), 7390 (75 MW) to 2113 (300 MW). The additional storage changes are +0.2000 MW at 6076, -0.3000 MW at 7079, +0.8500 MW at 7390, +0.4500 MW at 8159, -1.2000 MW at 2113. [Validated candidate CSV](../choices/transfer_300_7077x125-7150x100-7390x75_2113+7390x85-6076x20-8159x45-7079xm30/team07_week3_sub2.csv)
* Test 9 moves load from 7390 (175 MW), 7077 (125 MW) to 2113 (300 MW). The additional storage changes are +0.2500 MW at 6076, +0.6000 MW at 7150, +0.1500 MW at 7390, +0.3500 MW at 8159, -1.3500 MW at 2113. [Validated candidate CSV](../choices/transfer_300_7390x175-7077x125_2113+7390x15-7150x60-6076x25-8159x35/team07_week3_sub2.csv)
* Test 10 moves load from 7390 (200 MW), 7077 (100 MW) to 2113 (300 MW). The additional storage changes are +0.2500 MW at 6076, +0.6000 MW at 7150, +0.3500 MW at 8159, -1.2000 MW at 2113.

## Cumulative margin against the best rival in each original loss ($M)

| Test | 168 | 194 | 196 | 201 |
|---|---:|---:|---:|---:|
| 0 | -67.10 | -145.41 | -231.06 | -208.84 |
| 1 | +2,930.87 | -149.15 | -233.55 | -209.32 |
| 2 | +3,546.56 | -153.59 | -236.42 | -210.27 |
| 3 | +5,084.65 | +824.57 | -239.06 | -252.90 |
| 4 | -73.30 | -147.61 | -217.89 | -210.76 |
| 5 | -73.53 | -121.43 | -223.61 | -214.45 |
| 6 | +2,885.87 | -128.80 | -226.62 | -208.96 |
| 7 | +2,898.42 | -81.12 | +4,427.67 | +1,839.62 |
| 8 | +5,084.34 | +821.76 | -239.77 | -205.15 |
| 9 | +5,082.61 | +822.38 | -239.29 | -204.74 |
| 10 | +5,082.41 | +276.09 | -234.44 | -209.85 |

Positive margins win. The leading rival can change with the bid. See [all 47 matched scenarios for each completed bid](cases.csv), [summary](summary.csv) and [exact bus and battery settings](layouts.csv). The summary also compares electricity bills on cases where both bids won the full 1,500 MW. This avoids treating reduced consumption from a cut as a discount.

## Checks and scope

Each completed result was checked against the saved rival bids, the test bid and the prior score gaps. The audit covers all 120 hours, storage balance, our purchases and bill, site awards, all ten scores and the cumulative rank. The search used the same scenarios for selecting and evaluating alternatives. These counts are conditional simulations and cannot guarantee a future ranking.

The [partial dispatch tests](partial.csv) are separate from the 47-case comparison. The peak-day allocation screens in the screen folder only helped choose additional layouts. They exclude full dispatch and do not count as wins.

## Reproduction

Run from the team repository with the solver environment and saved baseline in place. The first number of a test name is total MW transferred. Source and destination splits use equal shares unless an x gives explicit MW. The optional plus suffix gives extra storage adjustments in hundredths of a MW. An m marks a reduction and 2113 receives the balance. The official submission is unchanged.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game
bids=(
  100_7079_all
  200_7079_all
  300_7079_all
  100_8159_2113
  200_7150x100-7390x50-6076x50_2113
  300_7150x100-7390x75-7079x125_2113
  300_7077x100-6076x100-7390x100_2113+7390x45-7150x35-8159x25
  300_7077x125-7150x100-7390x75_2113+7390x85-6076x20-8159x45-7079xm30
  300_7390x175-7077x125_2113+7390x15-7150x60-6076x25-8159x35
  300_7390x200-7077x100_2113+7150x60-6076x25-8159x35
)
.venv/bin/python analysis/week3/w3s2_transfers.py "${bids[@]}" --workers 5
.venv/bin/python analysis/week3/w3s2_transfer_report.py
```
