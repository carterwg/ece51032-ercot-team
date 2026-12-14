# W3S2 results for cap_geo

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

4 scenarios planned. 4 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pool_1515 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1870.804 | 2121.000 | 2079.099 |
| trim_1515 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1871.605 | 2121.000 | 2070.036 |
| bypass_1515 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1878.526 | 2121.000 | 2046.885 |
| quiet_1515 | 4/4 | 4 | 0 | 0 | 3 | 1.353 | 1.000 | 1.000 to 1.000 | 1870.962 | 2120.522 | 2017.221 |
| w2_ten_1515 | 4/4 | 4 | 0 | 0 | 4 | 0.000 | 1.000 | 1.000 to 1.000 | 1973.603 | 2121.000 | 1957.807 |
| six_1515 | 4/4 | 2 | 0 | 0 | 1 | 592.840 | 0.500 | 0.500 to 0.500 | 1568.292 | 1796.137 | -17981.202 |
| pool_1125 | 4/4 | 0 | 0 | 2 | 0 | 1394.067 | -1.000 | -1.000 to -1.000 | 714.545 | 626.936 | -43597.150 |
| w2_ten_1125 | 4/4 | 1 | 0 | 3 | 1 | 1500.000 | -1.250 | -1.250 to -1.250 | 626.098 | 507.154 | -50654.093 |
| bypass_1125 | 4/4 | 1 | 0 | 3 | 0 | 1386.646 | -1.250 | -1.250 to -1.250 | 640.276 | 559.488 | -46665.849 |
| quiet_1125 | 4/4 | 0 | 0 | 3 | 0 | 1394.067 | -1.500 | -1.500 to -1.500 | 648.011 | 567.044 | -42043.117 |
| trim_1125 | 4/4 | 0 | 0 | 3 | 0 | 1394.067 | -1.500 | -1.500 to -1.500 | 721.989 | 630.961 | -42043.117 |
| six_1125 | 4/4 | 0 | 0 | 4 | 0 | 1400.000 | -2.000 | -2.000 to -2.000 | 556.530 | 496.205 | -42246.222 |

Confirmed 95% outright wins and 100% full awards in this set: pool_1515, trim_1515, bypass_1515, w2_ten_1515.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
