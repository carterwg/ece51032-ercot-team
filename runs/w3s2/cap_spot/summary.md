# W3S2 results for cap_spot

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

4 scenarios planned. 4 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| balance_zero | 4/4 | 4 | 0 | 0 | 2 | 16.796 | 1.000 | 1.000 to 1.000 | 1855.403 | 1979.600 | 2204.040 |
| flex_dual | 4/4 | 4 | 0 | 0 | 3 | 150.000 | 1.000 | 1.000 to 1.000 | 1826.858 | 1990.625 | 26.682 |
| lean_dual | 4/4 | 4 | 0 | 0 | 3 | 150.000 | 1.000 | 1.000 to 1.000 | 1827.268 | 1990.625 | 26.558 |
| balance_50 | 4/4 | 4 | 0 | 0 | 3 | 7.659 | 1.000 | 1.000 to 1.000 | 1870.331 | 2048.260 | 2136.365 |
| lean_50 | 4/4 | 4 | 0 | 0 | 3 | 6.178 | 1.000 | 1.000 to 1.000 | 1872.610 | 2048.519 | 2139.390 |
| flex_50 | 4/4 | 4 | 0 | 0 | 3 | 6.181 | 1.000 | 1.000 to 1.000 | 1874.211 | 2048.518 | 2133.514 |
| balance_75 | 4/4 | 4 | 0 | 0 | 3 | 4.466 | 1.000 | 1.000 to 1.000 | 1870.072 | 2083.428 | 2101.397 |
| lean_75 | 4/4 | 4 | 0 | 0 | 3 | 2.934 | 1.000 | 1.000 to 1.000 | 1872.099 | 2083.830 | 2104.609 |
| flex_75 | 4/4 | 4 | 0 | 0 | 3 | 2.937 | 1.000 | 1.000 to 1.000 | 1873.305 | 2083.829 | 2099.110 |
| balance_100 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1873.015 | 2119.600 | 2066.520 |
| flex_100 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1874.078 | 2119.600 | 2064.111 |
| lean_100 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1875.058 | 2119.600 | 2060.915 |

Confirmed 95% outright wins and 100% full awards in this set: balance_100, flex_100, lean_100.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
