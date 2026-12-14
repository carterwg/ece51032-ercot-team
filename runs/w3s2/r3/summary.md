# W3S2 results for r3

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

8 scenarios planned. 8 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| moved_1655 | 8/8 | 5 | 0 | 0 | 6 | 1.496 | 0.625 | 0.625 to 0.625 | 1863.489 | 2316.685 | -461.684 |
| lp_trim_1655 | 8/8 | 5 | 0 | 0 | 6 | 1.476 | 0.625 | 0.625 to 0.625 | 1866.643 | 2316.688 | -461.772 |
| edge_1655 | 8/8 | 5 | 0 | 0 | 5 | 1.558 | 0.625 | 0.625 to 0.625 | 1874.086 | 2316.373 | -472.808 |
| split_1655 | 8/8 | 5 | 0 | 0 | 8 | 0.000 | 0.625 | 0.625 to 0.625 | 1869.707 | 2317.000 | -464.757 |
| lp_trim_1675 | 8/8 | 5 | 0 | 0 | 7 | 0.133 | 0.625 | 0.625 to 0.625 | 1866.805 | 2344.974 | -489.606 |
| cross_shift | 8/8 | 4 | 0 | 0 | 7 | 87.753 | 0.500 | 0.500 to 0.500 | 1902.561 | 2300.056 | -2530.165 |
| lp_trim_1520 | 8/8 | 5 | 0 | 2 | 4 | 940.018 | 0.125 | 0.125 to 0.125 | 1592.593 | 1804.244 | -31148.794 |
| edge_1520 | 8/8 | 5 | 0 | 2 | 4 | 842.134 | 0.125 | 0.125 to 0.125 | 1607.538 | 1837.606 | -28002.816 |
| lp_trim_1550 | 8/8 | 4 | 0 | 2 | 5 | 877.933 | 0.000 | 0.000 to 0.000 | 1610.662 | 1885.372 | -29064.043 |
| protect_big | 8/8 | 3 | 0 | 2 | 5 | 525.000 | -0.125 | -0.125 to -0.125 | 1714.743 | 2105.500 | -17235.834 |
| cross_move | 8/8 | 3 | 0 | 2 | 6 | 600.000 | -0.125 | -0.125 to -0.125 | 1748.845 | 2125.353 | -19834.715 |
| tilt | 8/8 | 3 | 0 | 2 | 5 | 675.000 | -0.125 | -0.125 to -0.125 | 1647.624 | 2061.647 | -22303.087 |
| lp_trim_1505 | 8/8 | 4 | 0 | 3 | 3 | 938.696 | -0.250 | -0.250 to -0.250 | 1521.972 | 1691.982 | -31096.251 |
| lean_small | 8/8 | 2 | 0 | 2 | 3 | 525.000 | -0.250 | -0.250 to -0.250 | 1683.649 | 2008.560 | -17181.592 |

Confirmed 95% outright wins and 100% full awards in this set: none.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
