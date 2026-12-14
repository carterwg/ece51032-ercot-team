# W3S2 results for r2

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

7 scenarios planned. 7 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cross_1655 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1895.501 | 2317.000 | 73.282 |
| cross_1675 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1895.269 | 2345.000 | 45.451 |
| cross_1650 | 7/7 | 6 | 0 | 0 | 6 | 46.214 | 0.857 | 0.857 to 0.857 | 1886.438 | 2299.833 | -1123.349 |
| cross_1805 | 7/7 | 5 | 0 | 0 | 7 | 0.000 | 0.714 | 0.714 to 0.714 | 1896.405 | 2527.000 | -135.620 |
| cross_1600 | 7/7 | 6 | 0 | 1 | 6 | 950.155 | 0.571 | 0.571 to 0.571 | 1726.840 | 2037.300 | -31588.567 |
| cross_1625 | 7/7 | 6 | 0 | 1 | 6 | 948.853 | 0.571 | 0.571 to 0.571 | 1726.848 | 2069.415 | -31557.540 |
| distributed_150 | 7/7 | 3 | 0 | 0 | 7 | 0.000 | 0.429 | 0.429 to 0.429 | 1704.911 | 3851.465 | -1270.839 |
| block_150 | 7/7 | 3 | 0 | 0 | 7 | 0.000 | 0.429 | 0.429 to 0.429 | 1704.911 | 3851.465 | -1270.839 |
| cross_1500 | 7/7 | 5 | 0 | 2 | 5 | 1290.134 | 0.143 | 0.143 to 0.143 | 1565.592 | 1731.593 | -42380.413 |
| block_300 | 7/7 | 1 | 0 | 0 | 7 | 0.000 | 0.143 | 0.143 to 0.143 | 1513.096 | 5371.931 | -2600.728 |
| distributed_300 | 7/7 | 1 | 0 | 0 | 7 | 0.000 | 0.143 | 0.143 to 0.143 | 1513.096 | 5371.931 | -2600.728 |
| cross_1250 | 7/7 | 3 | 0 | 3 | 3 | 1300.000 | -0.429 | -0.429 to -0.429 | 1166.581 | 1090.671 | -43445.969 |
| guaranteed | 7/7 | 0 | 0 | 4 | 7 | 0.000 | -1.143 | -1.143 to -1.143 | 0.000 | 17535.653 | -13283.407 |
| cross_1125 | 7/7 | 0 | 0 | 4 | 0 | 1300.000 | -1.143 | -1.143 to -1.143 | 957.210 | 808.432 | -43529.531 |
| cross_1000 | 7/7 | 0 | 0 | 5 | 0 | 1300.000 | -1.429 | -1.429 to -1.429 | 679.062 | 513.978 | -43501.281 |
| cross_0 | 7/7 | 0 | 0 | 7 | 0 | 1500.000 | -2.000 | -2.000 to -2.000 | 277.918 | 0.000 | -50517.002 |
| cross_750 | 7/7 | 0 | 0 | 7 | 0 | 1500.000 | -2.000 | -2.000 to -2.000 | 521.004 | 296.329 | -50066.099 |

Confirmed 95% outright wins and 100% full awards in this set: cross_1655, cross_1675.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
