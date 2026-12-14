# W3S2 results for cap_price

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

4 scenarios planned. 4 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| split_1508 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1858.492 | 2111.200 | 2107.861 |
| trim_1500 | 4/4 | 4 | 0 | 0 | 3 | 75.335 | 1.000 | 1.000 to 1.000 | 1846.678 | 2073.633 | 2099.744 |
| bypass_1500 | 4/4 | 4 | 0 | 0 | 3 | 125.610 | 1.000 | 1.000 to 1.000 | 1839.147 | 2056.036 | 834.321 |
| balance_1515 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1872.979 | 2121.000 | 2065.120 |
| freight_1515 | 4/4 | 4 | 0 | 0 | 2 | 23.976 | 1.000 | 1.000 to 1.000 | 1855.415 | 2104.049 | 2064.113 |
| plain_1515 | 4/4 | 4 | 0 | 0 | 2 | 73.976 | 1.000 | 1.000 to 1.000 | 1854.987 | 2094.682 | 2052.251 |
| rural_1515 | 4/4 | 4 | 0 | 0 | 2 | 42.607 | 1.000 | 1.000 to 1.000 | 1879.091 | 2105.754 | 2033.086 |
| thin_1515 | 4/4 | 4 | 0 | 0 | 2 | 0.617 | 1.000 | 1.000 to 1.000 | 1900.805 | 2120.614 | 2024.789 |
| river_1515 | 4/4 | 4 | 0 | 0 | 2 | 18.883 | 1.000 | 1.000 to 1.000 | 1895.556 | 2114.107 | 2010.809 |
| split_1470 | 4/4 | 3 | 0 | 1 | 2 | 1192.477 | 0.250 | 0.250 to 0.250 | 1413.191 | 1579.611 | -35196.117 |

Confirmed 95% outright wins and 100% full awards in this set: split_1508, balance_1515.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
