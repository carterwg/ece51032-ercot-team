# W3S2 results for cap_shock

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Stress · 120 hours

7 scenarios planned. 7 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| split_1508 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1841.262 | 2111.200 | 446.208 |
| lp_trim_1520 | 7/7 | 7 | 0 | 0 | 3 | 0.472 | 1.000 | 1.000 to 1.000 | 1861.103 | 2127.633 | 405.365 |
| flex_1489 | 7/7 | 6 | 0 | 0 | 3 | 14.175 | 0.857 | 0.857 to 0.857 | 1841.390 | 2078.069 | -20.552 |
| bypass_1515 | 7/7 | 6 | 0 | 1 | 3 | 673.648 | 0.571 | 0.571 to 0.571 | 1752.371 | 1984.595 | -22268.358 |
| split_1500 | 7/7 | 0 | 0 | 3 | 0 | 681.396 | -0.857 | -0.857 to -0.857 | 1398.945 | 1613.300 | -22391.186 |
| w2_ten_1125 | 7/7 | 0 | 0 | 7 | 0 | 1500.000 | -2.000 | -2.000 to -2.000 | 52.242 | 42.153 | -50398.795 |

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
