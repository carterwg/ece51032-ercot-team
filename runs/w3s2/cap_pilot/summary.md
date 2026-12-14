# W3S2 results for cap_pilot

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

7 scenarios planned. 7 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| split_1500 | 7/7 | 7 | 0 | 0 | 5 | 148.138 | 1.000 | 1.000 to 1.000 | 1802.667 | 2059.646 | 81.480 |
| plus1_1508 | 7/7 | 7 | 0 | 0 | 5 | 5.418 | 1.000 | 1.000 to 1.000 | 1847.368 | 2109.471 | 346.208 |
| lp_trim_1520 | 7/7 | 7 | 0 | 0 | 5 | 7.398 | 1.000 | 1.000 to 1.000 | 1846.950 | 2126.411 | 329.506 |
| split_1515 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1843.625 | 2121.000 | 321.142 |
| cross_1500 | 7/7 | 7 | 0 | 0 | 6 | 74.259 | 1.000 | 1.000 to 1.000 | 1884.651 | 2085.148 | 287.662 |
| spread_1500 | 7/7 | 5 | 0 | 0 | 3 | 288.558 | 0.714 | 0.714 to 0.714 | 1765.095 | 1946.319 | -5610.491 |
| lp_trim_1500 | 7/7 | 5 | 0 | 0 | 4 | 258.559 | 0.714 | 0.714 to 0.714 | 1745.568 | 1987.078 | -2620.308 |
| lp_trim_1350 | 7/7 | 4 | 0 | 2 | 3 | 1253.209 | 0.000 | 0.000 to 0.000 | 1415.256 | 1461.295 | -37271.905 |
| lp_trim_1125 | 7/7 | 0 | 0 | 4 | 0 | 1394.067 | -1.143 | -1.143 to -1.143 | 980.862 | 859.584 | -42043.117 |
| split_1125 | 7/7 | 0 | 0 | 4 | 0 | 1352.678 | -1.143 | -1.143 to -1.143 | 974.994 | 859.151 | -41875.300 |
| cross_1125 | 7/7 | 0 | 0 | 4 | 0 | 1295.160 | -1.143 | -1.143 to -1.143 | 940.229 | 791.778 | -43634.969 |
| spread_1125 | 7/7 | 0 | 0 | 5 | 0 | 1442.748 | -1.429 | -1.429 to -1.429 | 760.644 | 647.273 | -48061.694 |

Confirmed 95% outright wins and 100% full awards in this set: split_1515.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
