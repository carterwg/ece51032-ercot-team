# Team 07 · Week 3 submission 2

> **Earlier W3S2 study.** Team 07 later submitted the [ten-site, 1,505 MW battery bid](../../submission_archive/week_3_submission_2). This note records the decisions and assumptions at this stage of testing.

**Initial [eight-site candidate](../../runs/w3s2/choices/lp_trim_1520/team07_week3_sub2.csv).** The plan requested 1,500 MW on eight new buses with 1,520 MW / 6,080 MWh of storage and no private generation. Both the revised and bundled CSV checkers accepted this exact file. This was an intermediate candidate.

[Interactive comparison](W3S2_comparison.html) · [Method and reproduction](W3S2_method.md) · [Every shortfall by site](../../runs/w3s2/holdout/cuts.csv) · [More protective alternative](../../runs/w3s2/choices/split_1655/team07_week3_sub2.csv)

## Why this bid

With a zero lead over our nearest rival, the eight-site bid won **96 of 105** unseen scenarios. The ten-site alternative won 83. Choosing the cheaper bid bought **13 extra outright wins for one additional finish below third**. It gained wins in 18 paired cases and gave up wins in five. We accepted that trade under the agreed two-for-one rule.

No bid reached both targets. The recommendation fell four wins short of the 100 needed for 95% and missed full service in 15 scenarios. It still won eight of those 15. The model tests rival behavior. It cannot guarantee first place or allocate 1,500 MW in advance.

| Bid, battery power | Outright first | Tied first | Fourth or worse | Full award | Worst cut | Decision score |
|---|---:|---:|---:|---:|---:|---:|
| **8 sites, 1,520 MW** | **96 (91.4%)** | 0 | 1 | 90 (85.7%) | 395.812 MW | **94/105** |
| 10 sites, 1,655 MW | 83 (79.0%) | 0 | 0 | 101 (96.2%) | 225.736 MW | 83/105 |
| [8 sites, 1,660 MW](../../runs/w3s2/choices/lp_trim_1660/team07_week3_sub2.csv) | 82 (78.1%) | 0 | 1 | 95 (90.5%) | 400.915 MW | 80/105 |

All three bids faced the same 105 groups of nine rivals. All 315 evaluations resolved across 120 periods. One numerical failure was resolved on retry. The decision score equals outright firsts minus twice the number of finishes below third, divided by 105. The counts depend on the chosen mix of rival bids.

| Bid | Mean award | Storage cost at full award | Mean grid bill when full | Mean ten-year score across all cases | Mean cumulative margin in worst 11 cases |
|---|---:|---:|---:|---:|---:|
| 8 sites, 1,520 MW | 1,481.70 MW | $2.128B | $1.844B | $50.189B | −$4.441B |
| 10 sites, 1,655 MW | 1,496.88 MW | $2.317B | $1.856B | $50.507B | −$0.906B |
| 8 sites, 1,660 MW | 1,494.33 MW | $2.324B | $1.851B | $50.420B | −$1.503B |

The ten-site bid has a higher mean dollar score and much smaller losses in bad cases. On the 90 cases where both bids received all 1,500 MW, the cheaper bid earned an average **$188.47M more**. Its advantage came mostly from saving $189M in battery capital. The cheaper bid finished second five times, third three times and fourth once. [Full results](../../runs/w3s2/holdout/cases.csv) include each rival margin and the price of curtailed equipment.

## Where we buy power

| Bus | New load MW | Battery MW | Effective purchase price at full service |
|---|---:|---:|---:|
| 1047 | 200 | 202.667 | $20.26/MWh |
| 6076 | 100 | 101.333 | $20.62/MWh |
| 7077 | 75 | 76.000 | $20.41/MWh |
| 7080 | 675 | 684.000 | $20.49/MWh |
| 7150 | 150 | 152.000 | $20.17/MWh |
| 7187 | 75 | 76.000 | $20.44/MWh |
| 8159 | 125 | 126.667 | $20.47/MWh |
| 1041 | 100 | 101.333 | **$13.79/MWh** |

The price is each site's mean bill over the 90 full awards divided by its discounted MWh, including charging. The CSV retains six decimal places where needed. Storage power above the site's load buys extra energy duration. Discharge still cannot exceed our remaining load. Bus 1041 was cheap at 100 MW and became expensive in larger probes. Bus 7080 provided space for a large block, with substantial exposure to a single corridor.

## When to prefer the ten-site option

**Switch to the ten-site fallback if there is credible evidence of several optimized rivals targeting our corridors.** It reduces 7080 from 675 MW to 500 MW. When optimized fields alone are given more than roughly 38.5% of the weight, with the other six families sharing the rest equally, the ten-site option overtakes the cheaper bid. The base comparison weights each family at 1/7. This threshold describes how the recommendation depends on the chosen mix.

| Unseen family, 15 cases each | 1,520 MW wins / full | 1,655 MW wins / full | 1,660 MW wins / full |
|---|---:|---:|---:|
| Historical mix | 15 / 15 | 9 / 15 | 9 / 15 |
| Heavy storage | 14 / 10 | 15 / 14 | 15 / 13 |
| Low-price competition | 14 / 11 | 13 / 14 | 13 / 10 |
| Public hosting buses | 15 / 15 | 14 / 15 | 14 / 15 |
| Dispersed sites | 14 / 15 | 10 / 15 | 11 / 15 |
| Private generation | 14 / 15 | 10 / 15 | 9 / 15 |
| Optimized rivals | 10 / 9 | 12 / 13 | 11 / 12 |

**The biggest loss was natural crowding in case 020.** Rivals requested 500 and 150 MW at 7080 and 300 MW at 7076. Our 675 MW site fell to 279.188 MW. We finished fourth with 1,104.188 MW. Forcing full service reduced the maximum weighted class allocation by 9.930 MW. The [allocation constraints](../../runs/w3s2/holdout/lp_trim_1520__holdout_020.duals.csv) show why the peak hour alone is misleading. The 7080–7076 line mattered in periods 96–103 and 115–119, while the system energy constraint mattered in 104–119. Across all 15 shortfalls, 7080 was affected 12 times. Three small cuts in 015, 071 and 085 were consistent with the allocation tie-break.

**Deliberate stress is separate.** Among 20 tests including a common control, the cheaper bid won seven, finished fourth or worse 12 times and received four full awards. The ten-site bid won 11, finished fourth or worse three times and received nine full awards. With one rival on the ten-site footprint, raising its battery from 1,515 to 1,525 MW took our cheaper bid from 1,499.02 MW and first to 1,000.75 MW and fourth. Both larger designs retained 1,500 MW. A rival at 7076 with 1,665 MW of storage cut the three bids to 823.48, 1,082.81 and 925.26 MW respectively. These [linked stress variants](../../runs/w3s2/stress/review.csv) reuse one background, including some equivalent shocks. Clone ranks may depend on which equally optimal charging schedule each team receives.

## How much the starting lead matters

The 1,520 MW bid led on decision score under all [17 standings assumptions](../../runs/w3s2/holdout/sensitivity.csv). Increasing the nearest lead to $100,000, $500,000 or $1M left all three baseline counts unchanged. Rotating the closest rival gave the selected bid 95–97 outright firsts. With every team tied at the start, the same bid won W3S2 outright 87 times and finished below third five times. Its decision score was 77/105 versus 45/105 for the ten-site design and 44/105 for the battery repair.

The prior standings and private bids are inferred. A separate [seven-field check](../../runs/w3s2/site/summary.md) with stricter discharge limits preserved all 21 ranks and full-award indicators. The largest absolute score movement was about $50,308. All finalist settlements reconciled within $0.16 from rounded hourly records. Independent course dispatch reproduced one full and one partial bill within a cent. The separate course allocator matched a small 17-site case. The [model checks and limitations](W3S2_method.md) explain what was verified.

The [earlier checker record](../../runs/w3s2/choices/lp_trim_1520/team07_week3_sub2.csv.check.json) applies to the 1,520 MW candidate. See the [submission record](../../submission_archive/week_3_submission_2/result.md) for the final bid.
