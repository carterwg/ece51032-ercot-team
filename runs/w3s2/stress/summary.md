# W3S2 results for stress

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Stress · 120 hours

20 scenarios planned. 20 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| split_1655 | 20/20 | 11 | 0 | 3 | 9 | 417.185 | 0.250 | 0.250 to 0.250 | 1760.375 | 2097.423 | -13567.472 |
| lp_trim_1660 | 20/20 | 13 | 0 | 6 | 10 | 574.741 | 0.050 | 0.050 to 0.050 | 1764.894 | 2076.354 | -18891.468 |
| lp_trim_1520 | 20/20 | 7 | 0 | 12 | 4 | 878.577 | -0.850 | -0.850 to -0.850 | 1510.712 | 1630.367 | -24260.903 |

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
