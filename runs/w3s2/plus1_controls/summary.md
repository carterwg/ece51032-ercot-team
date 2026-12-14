# W3S2 results for plus1_controls

Synthetic nine-rival scenarios. Starting gaps are assumptions. Dollar quantities are ten-year present values. An outright overall win earns +1, fourth or worse earns −2. J is their mean over solved cases. The interval covers missing cases and possible third-place tie outcomes. Score differences within $0.01 count as numerical ties. A tie for first earns zero.

## Development · 120 hours

2 scenarios planned. 2 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| proportional_1508 | 2/2 | 1 | 0 | 1 | 1 | 495.788 | -0.500 | -0.500 to -0.500 | 1553.241 | 1762.297 | -16456.829 |
| equal_extra_1520 | 2/2 | 1 | 0 | 1 | 1 | 493.078 | -0.500 | -0.500 to -0.500 | 1555.085 | 1781.567 | -16383.250 |

Confirmed 95% outright wins and 100% full awards in this set: none.

## Holdout · 120 hours

4 scenarios planned. 4 resolved for every bid. Order uses J on that common subset when available. Counts below cover all solved cases per bid. Stress tests are diagnostic.

| Bid | Solved | First | Tied first | 4th+ | Full | Worst cut MW | J paired | J bounds | Mean bill $M | Mean equipment + fuel $M | Worst decile margin $M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| proportional_1508 | 4/4 | 2 | 0 | 1 | 2 | 570.695 | 0.000 | 0.000 to 0.000 | 1633.515 | 1800.439 | -18689.032 |
| equal_extra_1520 | 4/4 | 2 | 0 | 1 | 1 | 568.191 | 0.000 | 0.000 to 0.000 | 1625.858 | 1797.580 | -18644.090 |

Confirmed 95% outright wins and 100% full awards in this set: none.

[Cases](cases.csv) · [Summary](summary.csv) · [Alternative standings](sensitivity.csv)

Rivals are numbered 1–9 in fields.json order. Margins equal our score minus theirs plus our prior lead. Nearest swaps the indicated rival with the zero-gap rival. Close varies the number within $1B. Lead assumes at least the stated gap to each rival. W3S2 only sets every gap to zero. These are repeated views of the same cases. Tail metrics average the worst 10% rounded up. Rank loss uses rank points plus podium bonuses, counting tied ranks at their worst boundary.
