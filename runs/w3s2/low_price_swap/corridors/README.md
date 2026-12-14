# W3S2 · Which buses share 1041’s discount?

**Keep the 75 MW site at 1041.** Eight buses below $13/MWh get most of their discount from other lines. Moving all 75 MW from 2091 to any of the eight lowered the average score in the matched simulations.

A low marginal price measures the next increment of demand at the original dispatch. Adding load can use up local surplus generation and raise the price on every MWh purchased at the site.

**3137 merits further testing for a full 75 MW.** It started at $17.44/MWh in the 39-case screen. Its average score gain of $3.08M came mostly from smaller cuts at 1041 in two scenarios. The gain averaged just $0.04M when both bids received the full 1,500 MW. Each bid finished first in 12 of 14 cases.

Moving 5 MW of load and 5 MW of battery to 3038 improved the score in 8/14 cases, by $0.73M on average across all 14. Moving 0.8 MW of each to 3056 gained $1.04M on average. The 3056 paid rate went from $0.00/MWh at 0.8 MW to $20.32/MWh at 1 MW. Neither smaller move increased first-place finishes.

## Sources of the discount

The 2,000-bus mean settlement price was $20.80/MWh. Each of the 23 buses below $13/MWh had a consistent main source of its discount across the 39 simulations where the original nine sites received all 1,500 MW. The groups below describe the binding lines in those simulations.

| Constrained line | Buses below $13/MWh | Price range ($/MWh) |
|---|---|---:|
| 1025–1020 | 1005, 1006, 1025, 1026, 1034, 1035, 1041, 1042, 1043, 1061, 1062, 1063, 1065, 1066, 1067 | 0.93–12.19 |
| 3038–3037 | 3022, 3038, 3080, 3085, 3086, 3087, 3128 | 9.92–11.69 |
| 3056–3053 | 3056 | 0.00 |

These three lines also account for all 39 buses below $17/MWh. The next distinct line, 3083–3082, appears at bus 3137 ($17.44/MWh). That bus also shares some of 3038’s discount.

To isolate the electrical overlap, I balanced 75 MW of demand with generation spread equally across all buses before redispatch. At 1041, that demand reduces exports over 1025–1020 by 21.62 MW. At 1061, the reduction is 21.65 MW. At 3038, the change is only 0.02 MW in magnitude. The 1041 and 1061 sites use the same local surplus.

## Matched allocation and dispatch tests

Each variant moves demand out of 2091 while keeping 75 MW and a 55.75 MW battery at 1041. The original plan requests 1,500 MW with 1,495 MW of batteries. The 75 MW replacements use 76 MW of battery at the new site. For smaller moves we transfer the same MW of storage with the load, adding 1 MW only where shown. All nine modeled rivals have storage power capped at each site’s grid load.

Prices are in $/MWh. Each row uses the same scenarios before and after the change where both portfolios earned 1,500 MW. LMPs are weighted by the 120 scoring periods. The paid rate reflects actual purchases after storage dispatch. The last four columns cover all 14 scenarios, including cuts. First place assumes a zero lead over the closest rival. A higher score beats the original plan in that scenario, regardless of rank.

| Site | Load / battery (MW) | Matched | Site LMP before → after | Paid at site | 1041 LMP before → after | Full | First | Higher score | Mean score change ($M) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2091 | 75 / 75.75 | 12 | 19.86 → 19.86 | 19.67 | 11.67 → 11.67 | 12 | 12 | 0 | +0.00 |
| 1061 | 75 / 76 | 4 | 11.79 → 19.43 | 19.28 | 11.72 → 19.49 | 4 | 8 | 0 | -818.03 |
| 1065 | 75 / 76 | 3 | 12.73 → 19.03 | 18.95 | 12.21 → 18.91 | 3 | 8 | 0 | -797.48 |
| 3022 | 75 / 76 | 12 | 12.56 → 21.04 | 20.87 | 11.67 → 11.87 | 12 | 12 | 0 | -7.33 |
| 3038 | 75 / 76 | 12 | 10.94 → 21.00 | 20.82 | 11.67 → 11.85 | 12 | 12 | 0 | -6.89 |
| 3056 | 75 / 76 | 9 | 0.00 → 21.82 | 21.62 | 11.45 → 11.19 | 10 | 11 | 2 | -455.77 |
| 3080 | 75 / 76 | 1 | 16.87 → 79.60 | 79.60 | 10.23 → 10.44 | 1 | 7 | 0 | -597.94 |
| 3085 | 75 / 76 | 12 | 11.16 → 21.05 | 20.88 | 11.67 → 11.87 | 12 | 12 | 0 | -7.59 |
| 3086 | 75 / 76 | 12 | 11.16 → 21.05 | 20.88 | 11.67 → 11.87 | 12 | 12 | 0 | -7.59 |
| 3087 | 75 / 76 | 12 | 11.16 → 21.05 | 20.88 | 11.67 → 11.87 | 12 | 12 | 0 | -7.59 |
| 3128 | 75 / 76 | 12 | 12.23 → 21.08 | 20.92 | 11.67 → 11.87 | 12 | 12 | 0 | -7.74 |
| 3137 | 75 / 76 | 12 | 18.17 → 19.98 | 19.82 | 11.67 → 11.41 | 12 | 12 | 9 | +3.08 |
| 3022 | 20 / 20 | 12 | 12.56 → 18.52 | 18.26 | 11.67 → 11.76 | 12 | 12 | 3 | -2.22 |
| 3085 | 15 / 15 | 12 | 11.16 → 17.42 | 17.14 | 11.67 → 11.74 | 12 | 12 | 3 | -1.64 |
| 3038 | 5 / 5 | 12 | 10.94 → 13.61 | 13.35 | 11.67 → 11.62 | 12 | 12 | 8 | +0.73 |
| 3038 | 5 / 6 | 12 | 10.94 → 13.73 | 13.45 | 11.67 → 11.62 | 12 | 12 | 4 | -0.98 |
| 3056 | 1 / 1 | 12 | 0.00 → 20.32 | 20.32 | 11.67 → 11.67 | 12 | 12 | 5 | +0.05 |
| 3056 | 0.8 / 0.8 | 12 | 0.00 → 0.00 | 0.00 | 11.67 → 11.67 | 12 | 12 | 14 | +1.04 |
| 3056 | 0.5 / 1.5 | 12 | 0.00 → 0.00 | 0.00 | 11.67 → 11.67 | 12 | 12 | 0 | -0.74 |

## Checks and limitations

For each line, I multiplied its signed dispatch shadow price by each bus’s sensitivity to that line relative to the average bus. I then averaged the contributions using the course period weights. Their sum reproduced the raw LMP difference from the grid mean. I used settlement prices clipped to $0–5,000/MWh to select the buses. The line effect explains the raw price, so it can exceed the settlement discount.

At 3056 a 183.88 MW zero-cost generator has a single 180 MW export path. With 3.048 MW of carryover load and no native demand, only 0.832 MW of nominal surplus remains before storage or new rival demand. A zero price at the original dispatch is sensitive to small changes in demand.

The 14 scenarios reuse earlier rival assumptions. None of the nine other teams placed new demand directly at these test sites or 1041. Direct competition could eliminate the small savings. The static sweep holds storage idle and uses one fixed background. Use the matched tests above for decisions.

[Line contributions](groups.csv) · [Matched results](comparisons.csv) · [Individual cases](../independent_cases.csv) · [Static sweep](static.csv) · [Analysis code](../../../../analysis/week3/w3s2_cheap_pockets.py)
