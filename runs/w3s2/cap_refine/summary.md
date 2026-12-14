# W3S2 results for cap_refine

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Holdout · 120 hours

25 scenarios planned. 25 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lp_trim_1500 | 25/25 | 22 | 0 | 0 | 16 | 333.513 | 0.880 | 0.880 to 0.880 | 1756.204 | 2006.864 | -150.626 |
| prop_1508 | 25/25 | 22 | 0 | 0 | 21 | 7.312 | 0.880 | 0.880 to 0.880 | 1842.085 | 2110.622 | -135.159 |
| plus1_1508 | 25/25 | 22 | 0 | 0 | 18 | 8.762 | 0.880 | 0.880 to 0.880 | 1840.958 | 2109.246 | -135.220 |
| shift_1515 | 25/25 | 22 | 0 | 0 | 22 | 0.617 | 0.880 | 0.880 to 0.880 | 1848.922 | 2120.902 | -148.255 |
| lp_trim_1520 | 25/25 | 22 | 0 | 0 | 22 | 0.500 | 0.880 | 0.880 to 0.880 | 1843.049 | 2127.923 | -154.163 |
| select_1489 | 25/25 | 20 | 0 | 0 | 21 | 24.851 | 0.800 | 0.800 to 0.800 | 1868.719 | 2081.790 | -444.576 |

Confirmed 95% outright wins and 100% full awards in this set: none.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
