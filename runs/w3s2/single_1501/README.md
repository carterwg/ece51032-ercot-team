# W3S2 • One 1,501 MW battery at bus 6161 vs eight sites

**The eight-site bid won the direct comparison 32–15.** In 14 of its 15 wins, 6161 served more load. It won 1 of the 21 matchups where both bids got all 1,500 MW.

We used [our archived Week 2 bid](../../../submission_archive/week_2_submission_2/team07_week2_sub2.csv) at 6161 with storage increased from 1,500 MW / 6,000 MWh to 1,501 MW / 6,004 MWh. Both W3S2 alternatives request 1,500 MW of new load with no generation. The 1,505 MW eight-site plan uses 76 MW at 1041. Its 1,504.20 MW variant uses 75.2 MW there. [All site settings](layouts.csv)

## Direct competition

The single site replaces the nearest modeled rival and starts level with our eight sites. Eight other rival bids remain in the market. The comparison shows who outscored the other in that same market. Overall first places also account for the remaining eight competitors and their modeled prior gaps.

| Bids and lineups | Single beats eight | Eight beats single | Single first overall | Eight first overall | Single full | Eight full |
|---|---:|---:|---:|---:|---:|---:|
| All 47 | 15 | 32 | 15 | 31 | 36 | 28 |
| Earlier 42 | 10 | 32 | 10 | 31 | 31 | 27 |
| Custom 5 | 5 | 0 | 5 | 0 | 5 | 1 |
| 46 excluding extra-battery stress | 14 | 32 | 14 | 31 | 35 | 28 |
| 1500 control vs 1505 | 13 | 34 | 13 | 33 | 31 | 28 |
| 1501 vs 1504.20 | 15 | 32 | 15 | 31 | 36 | 28 |

With only these two new bids and the W3S1 carryover, both got full awards. The single site paid $88.61M more for electricity and saved $5.60M on storage. The eight-site bid led by $83.01M.

When both were fully served in the ten-team markets, the average effective price was $20.972/MWh at 6161 and $19.991/MWh across the eight sites. At full service, 4 MW less storage saves $5.60M, offsetting a price disadvantage of only $0.0607/MWh. The average single-site electricity premium was $90.51M. Prices are discounted bills per discounted MWh purchased.

The single site beat the eight sites in 168, 172, 175, 178, 189, 191, 192, 199, 202, 208, live_01_returning, live_02_price, live_03_capacity, live_04_diversified, live_05_extra.

## What adding the extra 1 MW changed

With the eight-site plan unchanged at 1,505 MW, increasing the battery at 6161 from 1,500 to 1,501 MW moved its direct wins from 13 to 15. It gained 2 and gave up 0. The market reallocated every bid and recalculated electricity prices for each change.

| Scenario that flipped | 6161 award with 1,500 | 6161 award with 1,501 | Eight-site award after change | Single-site lead after change ($M) |
|---|---:|---:|---:|---:|
| live_04_diversified | 902.17 | 1,500.00 | 1,489.41 | +422.15 |
| live_05_extra | 784.77 | 1,500.00 | 1,489.41 | +498.43 |

## Five custom lineups

The main test placed 6161 in the same slot, R4, in all five custom lineups. We also let it replace each of the other eight bids, one at a time, swapping starting gaps so the new rival always starts level with us. It beat us in 43 of the 45 placements, including the original five. These placements are related sensitivity checks and are excluded from the main 47 counts.

| Lineup | Single MW | Eight MW | Single lead ($M) | Single wins across 9 possible placements |
|---|---:|---:|---:|---:|
| Returning bidders | 1,500.00 | 1,088.22 | +13,774.81 | 9/9 |
| Low-price rush | 1,500.00 | 1,500.00 | +15.30 | 7/9 |
| Capacity rush | 1,500.00 | 1,386.90 | +3,790.89 | 9/9 |
| Diversified rivals | 1,500.00 | 1,489.41 | +422.15 | 9/9 |
| Extra battery stress | 1,500.00 | 1,489.41 | +498.43 | 9/9 |

## If we switch our own bid

Here we submitted each strategy to the simulation separately against the same nine rival bids. The rivals and their starting gaps are fixed. Their awards and prices can change. Week 3 charges for grid purchases, which were free in Week 2.

| Strategy | Cumulative wins | Round wins | Full awards | Fourth or worse | Mean award (MW) | Lowest award (MW) | Mean score ($B) |
|---|---:|---:|---:|---:|---:|---:|
| 6161 with 1,501 MW | 29 | 25 | 13 | 6 | 1,265.69 | 16.50 | 42.821 |
| Eight with 1,505 MW | 45 | 39 | 39 | 0 | 1,492.00 | 1,359.27 | 50.567 |
| Eight with 1,504.20 MW | 45 | 39 | 39 | 0 | 1,492.00 | 1,359.36 | 50.568 |

Switching from eight sites at 1,505 MW to 6161 gained 2 first places and gave up 18. Our own score increased in 4 of 47 comparisons. The biggest cut at 6161 was in scenario 190, with 16.50 MW awarded versus 1,498.05 MW for the eight sites.

A separate check on the 10 original lineups with an existing 1,500 MW single-site rival at 1:1 raised that rival's battery by 1 MW at its own bus. The rival outscored our 1,505 MW plan in 0 of these cases. The tested buses were 2021, 8060, 8112, 8126, 8129, 8130.

## Moving 0.10 MW within the 1,505 MW bid

The two flips above both involved a 10.59 MW cut at bus 2113. We moved 0.10 MW of four-hour storage from 1047 (200.40 to 200.30 MW) to 2113 (300.1325 to 300.2325 MW). At 2113 the battery-to-load ratio went from 100.0442% to 100.0775%, crossing 6161’s 100.0667%. The other seven sites stayed above that ratio. The allocation depends on all network constraints, so a higher ratio alone cannot guarantee service.

| Eight-site outcome across 47 scenarios | Original | Adjusted | Gained | Lost |
|---|---:|---:|---:|---:|
| Outscored 6161 in direct competition | 32 | 34 | 2 | 0 |
| First overall in direct competition | 31 | 33 | 2 | 0 |
| First overall against original rivals | 45 | 45 | 0 | 0 |
| Round win against original rivals | 39 | 39 | 0 | 0 |
| Full 1,500 MW against original rivals | 39 | 40 | 1 | 0 |

The table below includes every direct comparison where the winner changed. Positive margins favor the eight sites.

| Scenario | Eight-site lead before ($M) | Eight-site lead after ($M) | Eight MW after | 6161 MW after |
|---|---:|---:|---:|---:|
| live_04_diversified | -422.15 | +177.74 | 1,500.00 | 1,492.85 |
| live_05_extra | -498.43 | +101.75 | 1,500.00 | 1,492.85 |

Against the original rivals, the mean score change was $+16.454M, ranging from $-0.001M to $+244.026M. We chose this change after seeing the two losses, so the 47 replays are an in-sample comparison.

[Adjusted direct results](move_01.csv) · [Adjusted results against original rivals](move_01_fixed.csv)

## Evidence

All simulations retain the W3S1 assets and cover 120 representative hours. Results depend on the hypothetical bids in the [original 47 lineups](../live/all_fields.json). They give no guarantee of the actual result. All five layouts in layouts.csv passed the course input checker. The audit checks awards, hourly storage balance and the bill for the focal bid, and reconciles all team scores. No official submission was changed.

[Head-to-head](direct.csv) · [Original 1:1 control](control.csv) · [1,504.20 MW comparison](lean.csv) · [Two new bids only](two_bids.csv) · [Slot changes](slot_checks.csv) · [Unchanged rivals](unchanged_rivals.csv) · [Other single sites](other_sites.csv)

Run from the team repository with the existing W3S2 inputs, eight-site results and solver environment.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game/src
.venv/bin/python analysis/week3/w3s2_single_1501.py
.venv/bin/python analysis/week3/w3s2_single_1501_slots.py
.venv/bin/python analysis/week3/w3s2_single_1501_others.py
.venv/bin/python analysis/week3/w3s2_single_1501_move.py
.venv/bin/python analysis/week3/w3s2_single_1501_report.py
```
