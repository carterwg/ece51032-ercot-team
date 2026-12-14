# W3S2 results for cap_screen

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

7 scenarios planned. 7 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pivot_1489 | 7/7 | 6 | 0 | 0 | 3 | 125.000 | 0.857 | 0.857 to 0.857 | 1836.192 | 2053.584 | -242.246 |
| pivot_1500 | 7/7 | 6 | 0 | 0 | 3 | 125.000 | 0.857 | 0.857 to 0.857 | 1838.021 | 2068.839 | -257.609 |
| lean_1508 | 7/7 | 6 | 0 | 0 | 3 | 140.000 | 0.857 | 0.857 to 0.857 | 1828.025 | 2066.942 | -2920.890 |
| trim_1508 | 7/7 | 6 | 0 | 0 | 3 | 46.506 | 0.857 | 0.857 to 0.857 | 1853.986 | 2095.493 | -1847.420 |
| pivot_1508 | 7/7 | 6 | 0 | 0 | 4 | 125.000 | 0.857 | 0.857 to 0.857 | 1844.919 | 2085.668 | -268.908 |
| split_1508 | 7/7 | 6 | 0 | 0 | 5 | 82.175 | 0.857 | 0.857 to 0.857 | 1842.729 | 2083.766 | -2098.090 |
| balance_1508 | 7/7 | 6 | 0 | 0 | 5 | 0.992 | 0.857 | 0.857 to 0.857 | 1870.886 | 2110.801 | -264.670 |
| balance_1515 | 7/7 | 6 | 0 | 0 | 5 | 0.584 | 0.857 | 0.857 to 0.857 | 1871.768 | 2120.767 | -274.413 |

Confirmed 95% outright wins and 100% full awards in this set: none.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
