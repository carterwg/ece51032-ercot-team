# W3S2 results for confirm

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

14 scenarios planned. 14 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lp_trim_1660 | 14/14 | 11 | 0 | 0 | 13 | 0.137 | 0.786 | 0.786 to 0.786 | 1840.317 | 2323.985 | -320.944 |
| coast_1655 | 14/14 | 11 | 0 | 0 | 13 | 1.342 | 0.786 | 0.786 to 0.786 | 1890.943 | 2316.852 | -354.321 |
| cross_1655 | 14/14 | 11 | 0 | 0 | 13 | 1.339 | 0.786 | 0.786 to 0.786 | 1905.160 | 2316.852 | -347.389 |
| cross_1510 | 14/14 | 11 | 0 | 1 | 13 | 904.041 | 0.643 | 0.643 to 0.643 | 1832.724 | 2022.993 | -15023.013 |
| cross_1810 | 14/14 | 8 | 0 | 0 | 14 | 0.000 | 0.571 | 0.571 to 0.571 | 1902.933 | 2534.000 | -566.664 |
| pair_1655 | 14/14 | 6 | 0 | 1 | 6 | 230.632 | 0.286 | 0.286 to 0.286 | 1799.163 | 2180.717 | -7309.919 |

Confirmed 95% outright wins and 100% full awards in this set: none.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
