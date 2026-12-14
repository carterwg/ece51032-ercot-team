# W3S2 results for plus1_dev

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

2 scenarios planned. 2 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lp_trim_1520 | 2/2 | 2 | 0 | 0 | 2 | 0.000 | 1.000 | 1.000 to 1.000 | 1872.148 | 2128.000 | 21.730 |
| plus1_1508 | 2/2 | 1 | 0 | 1 | 1 | 495.512 | -0.500 | -0.500 to -0.500 | 1553.626 | 1763.824 | -16450.475 |

Confirmed 95% outright wins and 100% full awards in this set: lp_trim_1520.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
