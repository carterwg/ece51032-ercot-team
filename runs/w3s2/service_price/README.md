# W3S2 electricity cost for 1,500 MW

**The eight sites paid $18.046/MWh. The cheapest full-size single bus was 7204 at $18.686/MWh.** Both used 1,505 MW of four-hour storage, with no other new bids. The difference is $59.04 million on the discounted ten-year electricity bill.

## Same load and battery size

We retained W3S1 and tested each W3S2 layout separately. Every row represents 1,500 MW of load, zero new private generation and the same battery power for both alternatives. Prices are in $/MWh. The single-bus mean and median weight each feasible bus equally.

| Battery MW | Feasible single buses | Eight sites | Cheapest single | Bus | 6161 | Median single | Mean single |
|---:|---:|---:|---:|---|---:|---:|---:|
| 1,505 | 180 of 2,000 | 18.0462 | 18.6859 | 7204 | 19.1259 | 19.4557 | 21.2538 |
| 1,501 | 179 of 2,000 | 18.0464 | 18.6857 | 7204 | 19.1262 | 19.4558 | 21.2625 |
| 1,500 | 179 of 2,000 | 18.0465 | 18.6857 | 7204 | 19.1263 | 19.4559 | 21.2624 |

## How the price changes with load

The first two price columns use the requested MW at each site and the model’s hourly weights. The final column uses actual purchases, including battery charging. The difference between the last two columns shows the benefit of shifting purchases across hours.

| Layout | Before adding W3S2 load | After adding W3S2 load | Effective price paid |
|---|---:|---:|---:|
| Eight sites | 17.431 | 18.121 | 18.046 |
| 7204 | 18.205 | 18.742 | 18.686 |
| 6161 | 18.823 | 19.235 | 19.126 |

Only 2 of the eight sites can serve 1,500 MW individually. Bus 1041 serves 75 MW in this portfolio at $10.187/MWh. Relative to the best single-bus rate, that 5% portion contributes $0.425/MWh of the $0.640/MWh overall advantage. This is a breakdown of the bill. Moving that portion would itself change prices.

## Consistency when nine rivals also bid

The same 46 lineups were used for each layout, leaving out the extra-battery stress case. Each run contains just one of our alternatives and the same nine original rival bids. Allocation and dispatch are solved again. The eight sites received 1,500 MW in **39 of 46** lineups. Each row below compares prices only where both alternatives received all 1,500 MW. Rows can therefore cover different lineups.

| Single-site alternative | Single full / 46 | Both full | Single paid | Eight paid | Eight cheaper | Average eight-site bill savings |
|---|---:|---:|---:|---:|---:|---:|
| 7204, best without rivals | 7 | 5 | 19.364 | 19.332 | 2/5 | $2.96M |
| 6161 | 25 | 22 | 20.996 | 19.808 | 22/22 | $109.67M |
| Random feasible bus | 18 | 16 | 21.474 | 19.914 | 16/16 | $143.93M |
| 6161 with 1,501 MW | 13 | 11 | 20.941 | 19.752 | 11/11 | $109.76M |

The first three rows use 1,505 MW of storage. For the random row we drew 46 distinct buses uniformly without replacement from the 180 feasible buses, one per lineup (seed 51032). The last row separately checks the earlier 1,501 MW proposal against our 1,505 MW bid. The rival bids are hypothetical. We did not optimize across all 2,000 buses again for each rival lineup.

The distributed plan averaged $20.048/MWh in load-weighted LMP and $19.860/MWh in actual purchases over its 39 full awards. Its mean award across all 46 was 1,492.1 MW, versus 1,069.9 MW for 7204.

Bus 7204 was cheaper in 3 of 5 equal-service cases. Its average load-weighted LMP was slightly lower ($19.496 versus $19.521/MWh). Battery dispatch shifted purchases enough to give the eight sites a small edge on average cost. The small sample gives little evidence of a consistent price advantage for either layout in these particular lineups.

[Matched summary](matched_summary.csv) · [Standalone summary](solo_summary.csv) · [LMP before and after new load](price_breakdown.csv)

## How to reproduce the comparison

All 2,000 single buses were tested at 1,505 MW by fixing full service and solving the five representative days, stopping on a proven infeasible day. A smaller battery cannot restore feasibility with the same load, because its operating range is a subset of the larger one. All feasible buses were checked at the smaller sizes. The distributed 1,500 and 1,501 MW controls place storage in proportion to load. The main 1,505 MW plan uses 76 MW at 1041 and 300.1325 MW at 2113. The 0.10 MW redistribution has the same standalone effective price to four decimals.

The effective price is the discounted bill divided by discounted MWh purchased. We multiply each site's hourly settlement LMP by its own grid purchases and the period weight, then sum across sites and 120 hours. Full-service purchases total 92,289,861.45 discounted MWh because storage returns to its starting charge every day. Battery capital costs are excluded. Check [site prices](contributions.csv), [all buses](buses.csv), [storage controls](no_rivals.csv), [every rival lineup](matched_prices.csv) and [equal-service pairs](equal_service.csv).

Run from the team repository with the saved W3S2 inputs and previous eight-site and 6161 results.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game/src
.venv/bin/python analysis/week3/w3s2_service_price.py
.venv/bin/python analysis/week3/w3s2_service_price_breakdown.py
.venv/bin/python analysis/week3/w3s2_service_price_fields.py
.venv/bin/python analysis/week3/w3s2_service_price_report.py
```
