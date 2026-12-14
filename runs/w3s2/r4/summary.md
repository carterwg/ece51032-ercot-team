# W3S2 results for r4

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

14 scenarios planned. 14 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lp_trim_1520 | 14/14 | 14 | 0 | 0 | 13 | 17.460 | 1.000 | 1.000 to 1.000 | 1861.821 | 2126.231 | 101.014 |
| split_1520 | 14/14 | 14 | 0 | 0 | 13 | 82.180 | 1.000 | 1.000 to 1.000 | 1858.443 | 2119.672 | 48.179 |
| lp_trim_1660 | 14/14 | 12 | 0 | 0 | 13 | 31.320 | 0.857 | 0.857 to 0.857 | 1859.955 | 2320.534 | -91.154 |
| cross_1655 | 14/14 | 12 | 0 | 0 | 14 | 0.000 | 0.857 | 0.857 to 0.857 | 1935.574 | 2317.000 | -129.762 |
| split_1655 | 14/14 | 11 | 0 | 0 | 14 | 0.000 | 0.786 | 0.786 to 0.786 | 1875.640 | 2317.000 | -153.812 |
| split_1665 | 14/14 | 11 | 0 | 0 | 14 | 0.000 | 0.786 | 0.786 to 0.786 | 1875.404 | 2331.000 | -167.877 |

Confirmed 95% outright wins and 100% full awards in this set: none.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
