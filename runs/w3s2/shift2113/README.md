# W3S2 • Moving load from bus 2113

**Lowest effective price among the complete replays that preserved all 39 full awards** was achieved by moving 15 MW to 1041 and 40 MW to 2091. The price fell from $19.8601 to $19.8083/MWh across the same 39 lineups, worth $4.78M on the average discounted ten-year electricity bill. Across all 46 simulated lineups, this layout received 1,500 MW in 40 cases. The baseline received 1,500 MW in 39.

The lowest load-weighted LMP in that group was $19.9911/MWh (15 MW to 1041 and 40 MW to 2091). The least expensive option that also held the worst allocation at or above the baseline was 6 MW to 1041 and 40 MW to 2091, at $19.8366/MWh.

### Three affected sites for the lowest average price

| Bus | Load MW | Battery MW | Battery MWh |
|---|---:|---:|---:|
| 1041 | 90 | 91 | 364.00 |
| 2091 | 115 | 115.15 | 460.60 |
| 2113 | 245 | 245.1325 | 980.53 |

## Like-for-like price comparison

In each transfer column the first number is the MW added at 1041 and the second is the MW added at 2091. Each MW moved has one MW of four-hour storage with it. Battery investment is unchanged. All alternatives use 1,500 MW of new load, 1,505 MW of storage and no private generation.

| Added MW (1041 / 2091) | Original full awards retained | All full / 46 | Gained | Lost | Average LMP | Effective price | Price reduction | Mean bill savings | Cheaper cases |
|---|---:|---:|---|---|---:|---:|---:|---:|---:|
| 15 / 40 | 39/39 | 40 | 190 | — | 19.9911 | 19.8083 | +0.0518 | $4.78M | 29/39 |
| 12 / 42 | 39/39 | 40 | 190 | — | 20.0039 | 19.8181 | +0.0419 | $3.87M | 30/39 |
| 20 / 0 | 39/39 | 40 | 190 | — | 20.0099 | 19.8286 | +0.0315 | $2.91M | 25/39 |
| 6 / 40 | 39/39 | 40 | 190 | — | 20.0202 | 19.8366 | +0.0235 | $2.17M | 34/39 |
| 0 / 40 | 39/39 | 40 | 190 | — | 20.0375 | 19.8508 | +0.0093 | $0.86M | 26/39 |
| 0 / 0 | 39/39 | 39 | — | — | 20.0476 | 19.8601 | +0.0000 | $0.00M | 0/39 |
| 20 / 60 | 38/39 | 39 | 190 | 176 | 20.0306 | 19.8465 | +0.0183 | $1.69M | 25/38 |

For each row, the prices and bill savings use only lineups where both the baseline and the transfer served 1,500 MW. Rows that lose a baseline award have a different comparison set. All prices are in $/MWh. Average LMP weights hourly settlement prices by site load and period hours. The effective price uses actual MWh purchased, including storage charging. The bill uses the model’s discounted hours.

For the lowest-cost eligible transfer the bill fell in 29 of the 39 matched cases. Changes ranged from a $17.92M increase to a $60.32M saving. On this layout’s own 40 full awards, average LMP was $20.0015/MWh and effective price was $19.8200/MWh.

One lineup, live_01_returning, contributed the largest saving. Removing it from every comparison leaves an average saving of $3.32M on the other 38 originally full awards for 15 / 40. The highest savings on those 38 came from 12 / 42 at $3.69M. This check shows how sensitive the ordering is to one modeled lineup.

## Consistency across all 46 scenarios

| Added MW (1041 / 2091) | Mean award MW | Minimum MW | Overall first | Mean score change ($M) | Price without new rivals |
|---|---:|---:|---:|---:|---:|
| 15 / 40 | 1,492.14 | 1,350.79 | 44/46 | +7.41 | 17.9408 |
| 12 / 42 | 1,492.18 | 1,353.72 | 44/46 | +7.78 | 17.9557 |
| 20 / 0 | 1,491.93 | 1,344.61 | 44/46 | -0.50 | 17.9403 |
| 6 / 40 | 1,492.27 | 1,359.37 | 44/46 | +8.83 | 17.9904 |
| 0 / 40 | 1,492.30 | 1,360.10 | 44/46 | +8.62 | 18.0209 |
| 0 / 0 | 1,492.06 | 1,359.27 | 44/46 | +0.00 | 18.0462 |
| 20 / 60 | 1,491.71 | 1,346.57 | 44/46 | -9.57 | 17.9090 |

The worst allocation for the lowest-cost eligible transfer was live_02_price, 1,350.79 MW compared with 1,359.27 MW originally. First places retain the zero starting lead over the closest rival and the original modeled gaps for the others.

### Most consistent bill savings

Moving 6 MW to 1041 and 40 MW to 2091 lowered the bill in 34 of the 39 original full awards. Across all 46 scenarios the mean score increased by $8.83M. The smallest award was 1,359.37 MW. A higher minimum across the 46 lineups still allows small declines in individual partial awards.

| Bus | Load MW | Battery MW | Battery MWh |
|---|---:|---:|---:|
| 1041 | 81 | 82 | 328.00 |
| 2091 | 115 | 115.15 | 460.60 |
| 2113 | 254 | 254.1325 | 1,016.53 |

### Original partial awards with the lowest-cost eligible transfer

| Scenario | Original MW | After MW | Change MW | Remaining cuts by bus (MW) |
|---|---:|---:|---:|---|
| holdout_182 | 1,392.841 | 1,392.841 | -0.000 | 6076 (0.246) / 7390 (106.913) |
| holdout_189 | 1,457.966 | 1,460.094 | +2.128 | 7390 (37.848) / 2113 (2.059) |
| holdout_190 | 1,498.050 | 1,500.000 | +1.950 | None |
| holdout_204 | 1,489.409 | 1,491.350 | +1.942 | 2113 (8.650) |
| live_02_price | 1,359.267 | 1,350.795 | -8.472 | 7079 (139.432) / 1041 (9.773) |
| live_03_capacity | 1,447.019 | 1,446.807 | -0.212 | 7079 (53.193) |
| live_04_diversified | 1,490.058 | 1,496.422 | +6.364 | 7079 (0.870) / 2091 (2.708) |

### Prices paid at each affected bus on the same 39 lineups

| Layout | 1041 | 2091 | 2113 |
|---|---:|---:|---:|
| Original | 11.673 | 19.544 | 21.346 |
| 15 / 40 | 12.571 | 19.959 | 21.320 |

## Search and checks

We first screened all 136 combinations of 20 MW increments up to the full 300 MW without new rivals. We then used selected rival lineups to refine the search. A [65-point price screen](screen_totals.csv) held rival awards at their original values across all 39 original full awards. Its strongest candidate with all 39 fixed allocations feasible was 12 / 42. The screen cannot predict final awards. In the 6 completed transfer tests shown here, we recalculated every team’s allocation and the 120-hour joint dispatch for each of the 46 lineups. The results identify the best tested moves. No global optimum or outcome against new rival bids is guaranteed.

We used the original eight-site 1,505 MW profile with 76 MW at 1041 and 300.1325 MW at 2113. The five other buses remain fixed. For screening a transfer of all 300 MW, the last 0.1325 MW of battery moves to the receiving site with the larger transfer, using 1041 if tied. W3S1 assets stay connected. We excluded the previously designated extra-battery stress case. Input checks, hourly storage and bill checks, and score reconciliation passed for the completed replays. No submission was changed.

[Full comparison](summary.csv) · [All 46 replays by layout](paired.csv) · [All partial awards](shortfalls.csv) · [Site allocations](tested_layouts.csv) · [No-rival screen](alone.csv)

### Reproduce from the team repository

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game/src
.venv/bin/python analysis/week3/w3s2_shift2113.py --screen alone --step 20
.venv/bin/python analysis/week3/w3s2_shift2113_price.py
.venv/bin/python analysis/week3/w3s2_shift2113_price.py --label sensitivity --xs 0 1 3 5 8 10 12 15 18 20 22 25 30 --ys 0 20 30 40 42 --ids 168 169 170 171 172 173 174 175 176 177 178 179 180 181 183 184 185 186 187 188 191 192 193 194 195 196 197 198 199 200 201 202 203 205 206 207 208 209 210
.venv/bin/python analysis/week3/w3s2_shift2113.py --coords 15,40 12,42 20,0 6,40 0,40 20,60
.venv/bin/python analysis/week3/w3s2_shift2113_report.py
```
