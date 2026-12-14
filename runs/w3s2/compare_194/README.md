# W3S2 | The five-site winner from scenario 194 versus our nine-site plan

**Keep the nine-site plan.** It wins the direct comparison 45–2. Switching to five sites would turn 39 of our 43 cumulative first places into losses and recover none of the four we lost. The comparison uses the [current nine-site candidate](../choices/trim_1504p2/team07_week3_sub2.csv) and the original R6 from scenario 194. Both request 1,500 MW without generators. The five-site bid puts 300 MW of load and 225 MW / 900 MWh of storage at each of 8126, 8060, 8112, 8127 and 2113.

## 1. Two strategies competing in the same ten-team market

We introduce the five-site bid in the closest rival's position, keeping the other eight rivals unchanged. The original 194 already has the five-site bidder at R6, so that lineup stays intact. We give the two focal bids equal starting scores and preserve the other prior gaps. W3S2 rank uses round scores alone. Head-to-head compares only the two scores, so another rival may finish first.

| Across 47 lineups | Nine sites, 1,504.20 MW storage | Five sites, 1,125 MW storage |
|---|---:|---:|
| Higher score of the two | 45 | 2 |
| First in W3S2 | 40 | 2 |
| First cumulatively | 42 | 2 |
| Fourth or worse cumulatively | 0 | 40 |
| Full award | 45 | 2 |
| Zero award | 0 | 24 |
| Mean award | 1,499.93 MW | 407.10 MW |
| Mean round score | $50.852B | $13.910B |

In 184 the five-site bid wins by $473.57M, taking all 1,500 MW while the nine-site bid receives 1,499.30 MW. In 194 both receive everything, and the smaller battery saves $530.88M while its electricity costs $135.47M more. That leaves a $395.41M round advantage. The previous $145.41M cumulative lead in 194 included a $250M starting deficit for R6. The rank is unchanged when both bids start level.

The nine-site bid won all five new lineups and 44 of the 46 direct comparisons where all other teams capped storage at their load. [All head-to-head outcomes](together.csv)

## 2. What happens if Team 07 switches?

We run each choice separately against the exact same nine rival requests and starting gaps in the [47 original fields](../live/all_fields.json). Joint allocation and dispatch are solved for each choice. This test answers which bid we should enter.

| Across 47 lineups | Nine sites | Five sites |
|---|---:|---:|
| Higher round score across the paired runs | 43 | 4 |
| First in W3S2 | 42 | 4 |
| First cumulatively | 43 | 4 |
| Fourth or worse cumulatively | 0 | 42 |
| Full award | 44 | 4 |
| Zero award | 0 | 16 |
| Mean award | 1,499.88 MW | 407.01 MW |
| Mean round score | $50.845B | $13.896B |
| Wins less twice the number of severe losses | 43 | −80 |

The five-site bid wins in 177, 184, 191 and 205. The nine-site bid wins all four too. In our four original cumulative losses, switching makes the result worse.

| Original case | Nine-site cumulative rank | Five-site cumulative rank | Five-site award |
|---|---:|---:|---:|
| 168 | 2 | 6 | 584.73 MW |
| 194 | 3 | 6 | 619.27 MW |
| 196 | 2 | 6 | 489.52 MW |
| 201 | 2 | 7 | 474.02 MW |

Switching in 194 puts two identical five-site bids in the same field because R6 is still present. The two copies get approximately 619 MW each. Their awards differ by 0.024 MW at the numerical tie-break tolerance. Excluding this case, the nine-site bid still wins 43 of 46 cumulatively and the five-site bid wins four. [All fixed-rival outcomes](switch.csv)

## 3. What role does sharing a bus play?

In 36 direct matchups, one or more of the other eight rivals requests new grid power at the five buses. The five-site bid loses all 36, averaging 262.14 MW. Without direct overlap it wins two of 11, averaging 881.50 MW. These fields differ in other ways too. We count requested load less private generation, before battery dispatch. A fully self-powered block at 2113 in 194 contributes no new grid demand.

### Controlled changes to scenario 194

R3 starts with ten 150 MW sites, each with 150 MW of storage. We keep R3's total load and storage at 1,500 MW throughout the following tests. We compare placing it at the five target buses with placing it on a different high-capacity set, 8061, 8057, 8129, 5049 and 2021. The table shows the **five-site bidder's award**. The nine-site bid receives 1,500 MW in every test.

| R3 change | Same buses | Other high-capacity buses |
|---|---:|---:|
| Move five 150 MW blocks and retain the other five | 1,500 MW | 1,500 MW |
| Concentrate all ten blocks into five 300 MW sites | 1,174.49 MW | 1,174.50 MW |

Moving just one 150 MW block from 3050 to each target bus in turn also leaves the five-site bid fully served. Consolidating R3 onto the first five or last five of its original buses yields 1,204.89 MW and 1,500 MW respectively for the five-site bid. Other locations can matter even without an exact bus match.

A separate stress test switches one fully self-powered rival to 1,500 MW of grid load with equal storage. The five-site bid receives 586.25 MW on either rival bus set. Switching two such rivals reduces it to zero on either set. With only the two focal bids added to W3S1, both get full awards and the five-site bid wins by $377.44M.

These tests show why the locations, load and equipment of the other bidders matter. The figures are conditional on the simulated lineups and cannot be read as universal congestion thresholds or win probabilities.

[Controlled tests](checks.csv) · [Summary by overlap and lineup group](summary.csv)

## Audit and reproduction

All comparisons retain W3S1 installations and use joint dispatch over 120 hourly periods. We checked the saved scenario and bid identities, awards, operational limits, Team 07's bill and all teams' scores. The largest absolute hourly-bill reconstruction difference over a full case was under $0.12. Dollar columns ending in `_m` are millions. In the output files, `nine_minus_five_m` is positive when the nine-site plan scores higher. Ranks after third count as severe. Each case has equal weight.

From the repository with the prior W3S2 inputs and nine-site baseline available, run

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game
.venv/bin/python analysis/week3/w3s2_compare_194.py --workers 6
.venv/bin/python analysis/week3/w3s2_compare_194_checks.py
.venv/bin/python analysis/week3/w3s2_compare_194_report.py
```
