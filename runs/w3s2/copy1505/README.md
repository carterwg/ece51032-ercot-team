# W3S2 • Original eight sites with 1,505 MW of storage

With one exact copy in the original 46 lineups, the lowest allocation was **1,245.4 MW**. The median was 1,397.3 MW. With one exact copy and eight other teams spreading their load across different parts of the grid, the lowest was **976.0 MW** in a separate set of 12 tests.

The lowest award in the site-limited tests was 658.5 MW when all nine rivals copied the bid. These are observed lows in hypothetical lineups. We have no guaranteed floor over arbitrary rival bids. We kept the [original request](fixed_layout.csv) fixed, including 500 MW at 7079 and 300 MW at 2113. Every test retains the W3S1 assets and covers 120 hours. No submission changed.

## Original 46 lineups

Each case has nine other teams. The first copy replaces the modeled closest rival. The second replaces the next closest by starting score. Other teams keep their original bids, and allocation and battery dispatch are solved again. The extra-battery stress lineup is excluded as in the previous analysis.

| Rival pattern | Cases | Min MW | Median MW | Max MW | Full awards |
|---|---:|---:|---:|---:|---:|
| Original rival bids | 46 | 1,359.3 | 1,500.0 | 1,500.0 | 39 |
| Same eight loads, 1,500 MW storage | 46 | 1,245.5 | 1,496.5 | 1,500.0 | 7 |
| One exact copy | 46 | 1,245.4 | 1,397.3 | 1,425.3 | 0 |
| Two exact copies | 46 | 1,166.2 | 1,262.5 | 1,276.5 | 0 |
| One rival at eight substitute buses | 46 | 1,490.5 | 1,499.7 | 1,500.0 | 23 |

The largest one-copy shortfall was in live_02_price. We lost 254.6 MW. Site cuts were 7079 (−254.57). The two-copy low occurred in holdout_174 with cuts at 7079 (−235.13), 7390 (−60.10), 8159 (−16.48), 1041 (−21.38), 2091 (−0.67).

Rotating which of nine original teams was replaced in the four custom lineups gave a one-copy minimum of 1,195.1 MW in live_03_capacity when replacing R7. This check contains 36 placements including the four original placements. See [rotation details](positions.csv).

## Similar bids and different corridors

| Rival pattern | Cases | Min MW | Median MW | Max MW | Full awards |
|---|---:|---:|---:|---:|---:|
| Substitute buses, 1,500 MW storage | 4 | 1,489.4 | 1,500.0 | 1,500.0 | 3 |
| Four original and four substitute buses | 4 | 1,472.9 | 1,489.6 | 1,500.0 | 1 |
| Same eight buses, equal split | 4 | 1,044.9 | 1,350.9 | 1,500.0 | 1 |
| Nine diversified rivals | 12 | 1,055.1 | 1,500.0 | 1,500.0 | 7 |
| One exact copy and eight diversified rivals | 12 | 976.0 | 1,383.8 | 1,420.9 | 0 |

The first three rows use the returning, low-price, high-capacity and diversified lineups. Equal split requests 187.5 MW at each original bus with 188.125 MW of storage. The alternate sites use the original MW shares. The partial copy keeps 6076, 7390, 1041 and 2113. [Alternate buses](alternative_buses.csv) have the closest available responses on 19 monitored line directions within each area, after screening for sufficient individual peak headroom. A similar response on those lines can still produce different allocations elsewhere in the network.

The last two rows use 12 additional lineups generated with seed 51032 and successive offsets. Rivals each split 1,500 MW across 3–10 buses. They favor different combinations of price and hosting capacity. Their storage ratios are 75–100%, apart from the exact copy when present. Each lineup initially uses distinct rival buses, none of ours. Within each bid and against our sites, signatures must differ by at least 3 MW on at least one of the 19 line directions for a 150 MW withdrawal. This screen does not guarantee independent paths. In the second version, R1 is replaced with our bid. [Diversified bids](spread_bids.json)

The lowest diversified result with a copy was spread_08. Our site cuts were 7079 (−98.36), 7390 (−125.00), 8159 (−0.68), 2113 (−300.00). The same lineup before the replacement awarded us 1,071.4 MW, a difference of 95.4 MW. With no copy the minimum was 1,055.1 MW in spread_00. Its cuts were 7390 (−125.00), 8159 (−19.92), 2113 (−300.00).

## How many teams copy us?

We successively replaced rivals in the four custom lineups, starting with the closest by prior score. The last column isolates the effect of copies by making all other new bidders self-powered. The most constrained lineup can change as we replace an existing competitor.

| Rival copies | Minimum across custom lineups (MW) | Maximum (MW) | Only copies add grid load (MW) |
|---:|---:|---:|---:|
| 1 | 1,245.4 | 1,393.8 | 1,499.0 |
| 2 | 1,176.2 | 1,264.6 | 1,332.7 |
| 3 | 1,010.2 | 1,151.9 | 1,249.5 |
| 4 | 891.8 | 1,050.7 | 1,147.8 |
| 5 | 836.0 | 904.7 | 1,033.4 |
| 6 | 758.3 | 884.5 | 923.9 |
| 7 | 701.1 | 821.0 | 821.1 |
| 8 | 731.6 | 731.6 | 731.6 |
| 9 | 658.5 | 658.5 | 658.5 |

## Verification

Identical site requests face the same limits under separate site discharge caps. The allocation tie-break penalizes unequal cuts, so identical sites have equal optimal fractions. We report the mean across identical bids to suppress small numerical differences. We also solved identical bids with shared fractions and replayed dispatch separately for every team. For 40 overlapping checks the maximum difference was 0.0023 MW. This also resolves numerical issues in the independent runs. [Symmetry checks](symmetry_check.csv)

The project guidance uses discharge limits by site. A separate implementation pools load by team and bus across submissions. We rechecked the 10 one-copy cases with potential overlap. The largest change in our award was 0.007 MW. The pooled implementation can treat identical rivals differently if their earlier assets differ. [Carryover checks](carryover_check.csv)

[Summary](summary.csv) · [Site awards](allocations.csv) · [Number of copies](copy_ladder.csv) · [Isolated effects](copies_only.csv) · [Modeled bids](cases.json)

### Reproduce from the team repository

Use the previous W3S2 inputs, archived baseline results and solver environment. The grouped pass fills any incomplete identical-bid cases.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game/src
.venv/bin/python analysis/week3/w3s2_copy1505.py mirror alone copy1 copy2 --workers 5
.venv/bin/python analysis/week3/w3s2_copy1505_group.py missing mirror alone positions pool
.venv/bin/python analysis/week3/w3s2_copy1505_spread.py spread spread1 nearcap partial equal near --workers 4
W3S2_RETRY=2 .venv/bin/python analysis/week3/w3s2_copy1505_group.py near_retry --workers 2
.venv/bin/python analysis/week3/w3s2_copy1505_report.py
```
