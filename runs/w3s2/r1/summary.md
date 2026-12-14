# W3S2 results for r1

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

7 scenarios planned. 7 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lp_trim_1660 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1851.900 | 2324.000 | 104.630 |
| coast_1655 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1884.575 | 2317.000 | 75.129 |
| cross_1655 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1895.501 | 2317.000 | 73.282 |
| pair_1655 | 7/7 | 7 | 0 | 0 | 7 | 0.000 | 1.000 | 1.000 to 1.000 | 1898.850 | 2317.000 | 71.676 |
| historical_f_1655 | 7/7 | 6 | 0 | 0 | 5 | 82.285 | 0.857 | 0.857 to 0.857 | 1936.802 | 2291.148 | -2281.778 |
| pair_1810 | 7/7 | 6 | 0 | 0 | 7 | 0.000 | 0.857 | 0.857 to 0.857 | 1895.923 | 2534.000 | -144.016 |
| historical_a_1810 | 7/7 | 6 | 0 | 0 | 7 | 0.000 | 0.857 | 0.857 to 0.857 | 2045.358 | 2534.000 | -286.396 |
| single_north_1810 | 7/7 | 5 | 0 | 0 | 5 | 50.596 | 0.714 | 0.714 to 0.714 | 2408.811 | 2511.563 | -372.509 |
| cross_1810 | 7/7 | 5 | 0 | 0 | 7 | 0.000 | 0.714 | 0.714 to 0.714 | 1896.363 | 2534.000 | -142.578 |
| lp_support_1680 | 7/7 | 4 | 0 | 0 | 0 | 18.678 | 0.571 | 0.571 to 0.571 | 1845.640 | 2329.056 | -430.772 |
| relief_coast_1510 | 7/7 | 4 | 0 | 1 | 2 | 707.790 | 0.286 | 0.286 to 0.286 | 1640.193 | 1844.949 | -23298.505 |
| cross_1510 | 7/7 | 5 | 0 | 2 | 5 | 1246.665 | 0.143 | 0.143 to 0.143 | 1569.156 | 1752.077 | -41223.677 |

Confirmed 95% outright wins and 100% full awards in this set: lp_trim_1660, coast_1655, cross_1655, pair_1655.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
