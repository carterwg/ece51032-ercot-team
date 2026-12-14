# W3S2 • What the extra 5 MW buys

The latest eight-site layout won nine more cumulative first places with 1,505 MW than with 1,500 MW. All nine improvements came with more load served. We paid more per MWh in 7 of the nine. In the 26 cases with a full award at both sizes, the 1,500 MW bid had the higher score every time.

**Keep the eight-site 1,504.20 MW version for this comparison.** Adding 0.80 MW at 1041 changed no first places and reduced the mean score by $1.07 million. It raised the score in 1 of 47 scenarios. The location of that last 0.8 MW is an assumption.

## One bid at a time, nine fixed rivals

Each test requests the same 1,500 MW of load with no private generation. We hold each bus and its requested load fixed within a layout, then reallocate and dispatch the market for all 120 representative hours. Overall wins use the same modeled prior gaps with no starting lead over the closest rival. Round wins use only W3S2 scores. Each of the 47 scenarios counts once, including one live stress case with rival storage above 100%.

| Sites | Battery (MW) | Overall wins | Round wins | Full awards | 4th or worse overall | Mean MW served | Mean score ($B) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Five | 1,500.00 | 24 | 13 | 24 | 6 | 1,272.08 | 42.976 |
| Five | 1,504.20 | 36 | 22 | 32 | 0 | 1,458.74 | 49.276 |
| Five | 1,505.00 | 38 | 22 | 34 | 0 | 1,464.73 | 49.477 |
| Eight | 1,500.00 | 36 | 27 | 26 | 1 | 1,418.09 | 48.075 |
| Eight | 1,504.20 | 45 | 39 | 39 | 0 | 1,492.00 | 50.568 |
| Eight | 1,505.00 | 45 | 39 | 39 | 0 | 1,492.00 | 50.567 |
| Nine | 1,500.00 | 35 | 33 | 32 | 1 | 1,430.90 | 48.519 |
| Nine | 1,504.20 | 43 | 42 | 44 | 0 | 1,499.88 | 50.845 |
| Nine | 1,505.00 | 43 | 42 | 44 | 0 | 1,499.88 | 50.844 |

The five sites are the scenario 194 buses with 300 MW of load apiece. They use 300, 300.84 or 301 MW of storage per site. The eight sites are the transfer study’s test 8. The nine sites are the earlier plan. On the eight- and nine-site layouts, 1,500 MW matches each site's load, 1,504.20 MW keeps the existing placement, and 1,505 MW brings 1041 from 75.20 to 76 MW of storage. See [all site settings](bids.csv).

## Where the change in score comes from

These are means over all 47 comparisons for each layout. Each row subtracts 1,500 MW from 1,505 MW. Added value is the ten-year IT value less the site charge. The score change equals added value less the two cost changes. Equipment costs rise with the amount actually awarded, including storage attached to newly served MW.

| Sites | Added MW served | Added value ($M) | Battery cost change ($M) | Bill change ($M) | Score change ($M) | Higher scores | Gained / lost firsts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Five | +192.64 | +7,036.61 | +276.54 | +259.09 | +6,500.98 | 22/47 | 14 / 0 |
| Eight | +73.91 | +2,699.62 | +110.42 | +97.71 | +2,491.49 | 21/47 | 9 / 0 |
| Nine | +68.98 | +2,519.51 | +103.57 | +90.98 | +2,324.96 | 15/47 | 8 / 0 |

### Price check with 1,500 MW served in both runs

A four-hour battery costs $1.4M per MW. An extra 5 MW costs $7M at full service. Covering that through the electricity bill alone requires a $0.0758/MWh drop in effective price. Effective price is the discounted bill divided by discounted grid purchases. This captures hourly purchase timing as well as nodal prices. Lower bills on a smaller award can be misleading.

| Sites | Both full | Mean paid at 1,500 ($/MWh) | Mean paid at 1,505 ($/MWh) | Mean bill change ($M) | Mean score change ($M) | Larger bid scored higher |
|---|---:|---:|---:|---:|---:|---:|
| Five | 24 | 21.67245 | 21.67705 | +0.425 | -7.425 | 0 |
| Eight | 26 | 19.76763 | 19.76968 | +0.189 | -7.189 | 0 |
| Nine | 32 | 19.66060 | 19.65878 | -0.168 | -6.832 | 0 |

In the eight-site cases with full awards, 22 bills were lower with 1,505 MW. The largest saving was $0.66M. The mean contribution to the bill from hourly LMP changes was +0.250 million dollars. Changes in when and where we bought power contributed -0.062 million dollars. We use average purchases across the two bids to value the price change and average prices to value the purchase change. Together they reproduce the actual bill difference.

## Why the awards change

The allocation maximizes the new net load that fits within operating limits, then resolves near ties by minimizing weighted squared cuts. There is no explicit priority rule for a higher battery ratio. Extra usable energy can help cover several constrained hours even where hourly discharge is capped at site load. A small change in total feasible MW can reassign much larger volumes between teams. Electricity settlement follows allocation.

In scenario 209 on eight sites, the 1,500 MW battery got us 1,271.80 MW. The 1,505 MW battery got 1,500.00 MW. The effective price went from $19.718 to $19.927/MWh. The score rose by $7.713B, changing our cumulative rank from 2 to 1.

The maximum new net load across the market in that case rose by just 0.54 MW. Our award rose by 228.20 MW because the optimizer changed how the available capacity was shared. Gross awards can also include load served by private generation. The combined change in rivals' gross awards was -395.41 MW.

### Separating charging power from usable energy

In each new cumulative win on the five and eight sites, we kept the larger bid’s capital charges and limited either our charging rate or our usable energy window to the size of the 1,500 MW bid. The market reallocated and dispatched all 120 hours. These are diagnostic constraints only. A valid bid always has four hours of energy. At full service the extra 5 MW provides 20 MWh more energy capacity. Discharge still cannot exceed the load at each site.

| Sites | New firsts tested | Mean award at 1,500 (MW) | Extra charge rate only (MW) | Extra energy only (MW) | Both at 1,505 (MW) |
|---|---:|---:|---:|---:|---:|
| Eight | 9 | 1,267.55 | 1,267.52 | 1,497.50 | 1,497.50 |
| Five | 14 | 919.68 | 949.24 | 1,445.27 | 1,445.31 |

On eight sites, restoring extra energy alone retained 9 of 9 new wins. Restoring only extra charging power retained 0. On five sites, restoring extra energy alone retained 14 of 14 new wins. Restoring only extra charging power retained 2. See [individual diagnostic results](diagnostic_ranks.csv).

## Direct head-to-head in one market

For each field, the 1,505 MW bid plays as Team 07 and a 1,500 MW bid on the same buses replaces the nearest rival, starting level. The eight other rivals stay in place. This changes the lineup and creates direct overlap at every selected bus. Beating the other bid can still leave us behind a third team. This is a stress test, separate from the nine-rival comparison.

| Sites | 1,505 outscores 1,500 | 1,500 outscores 1,505 | Both full | Larger bid wins when both full | 1,505 first overall | 1,500 first overall |
|---|---:|---:|---:|---:|---:|---:|
| Five | 43 | 4 | 4 | 0 | 36 | 4 |
| Eight | 41 | 6 | 0 | 0 | 38 | 3 |

## Audit and files

The [47 simulated lineups](../live/all_fields.json) are the same ones used during bid development. Counts are conditional on these bids and modeled standing gaps. They are not forecasts. We verified the original inputs and checked awards, the stored hourly purchase and price data for our bid, storage balance, and all ten scores. Existing runs were reused where the inputs matched. No submission files were changed.

[Standings](standings.csv) · [Changes by battery pair](differences.csv) · [Scenario details](scenarios.csv) · [Direct comparison](same_market.csv) · [Charging and energy tests](mechanism.csv)

In the CSVs, monetary columns ending in _m are in millions of dollars. Power and awards are MW. Paid prices are dollars per MWh. Changes are measured from the smaller battery to the larger battery. Mean scores use the course’s discounted ten-year weights. The price and volume terms in the detail file are two ways of explaining the same bill change and should be used separately.

Reproduce from the team repository with the existing study data and solver environment.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game/src
.venv/bin/python analysis/week3/w3s2_battery_effect.py
.venv/bin/python analysis/week3/w3s2_battery_mechanism.py
.venv/bin/python analysis/week3/w3s2_battery_effect_report.py
```
