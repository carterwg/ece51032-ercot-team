# W3S2 | Five rival lineups

The **1,495 MW split** wins the four capped cases but loses 200 MW at 1047 in the diversified case. The **1,509 MW comparison** adds 1 MW over load at every site, keeping 76 MW at 1041. Its minimum award across the five tests is 1,497.62 MW. Both plans request 1,500 MW at the same nine sites. No submission was changed.

## Five paired tests

All rivals request 1,500 MW. Each test retains W3S1 awards, redispatches new and carried batteries together, applies the class allocation and tie-break, then settles 120 hours. These lineups are hypothetical. The names describe strategies and do not identify real teams. The results below use W3S2 alone, with no credit for earlier standings.

| Rival lineup | Split award MW | Split bill $M | Split rank | 1,509 MW award | 1,509 MW rank | 1,515.25 MW award | 1,515.25 MW rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 · Returning bidders | 1,500 | 1,811.01 | 1 | 1,500 | 1 | 1,500 | 1 |
| 2 · Low-price rush | 1,500 | 1,906.54 | 1 | 1,500 | 1 | 1,500 | 1 |
| 3 · Capacity rush | 1,500 | 1,804.23 | 1 | 1,500 | 1 | 1,500 | 1 |
| 4 · Diversified rivals | 1,299.17 | 1,752.18 | 1 | 1,497.62 | 1 | 1,499.48 | 1 |
| 5 · Extra battery stress | 1,300 | 1,808.82 | 3 | 1,500 | 1 | 1,500 | 1 |

Bills are ten-year present values. Compare bills at identical awards. In cases 1–3, the split improves our score over 1,515.25 MW by $20.89M, $28.32M and $28.17M respectively. Case 4's cheaper bill reflects lost load. The 1,495 MW split lost the full 200 MW at 1047 and another 0.83 MW at 7079. Even though it won, the smaller award cut our score by about $6.77B against the larger plan. All five gave the split its requested 75 MW at 1041.

## Rival definitions

| Rival | Sites and equipment | Bus selection |
|---|---|---|
| R1 | 10 × 150 MW, each with 150 MW storage | Inferred previous locations, cheapest eligible buses, high-capacity buses with an area cap, or the economic diversification list |
| R2 | 3 × 500 MW, each with 500 MW storage | Returning, lower-priced, high-capacity or diversified three-bus choices |
| R3 | 5 × 300 MW, each with 300 MW storage | Returning locations at equal size, price, capacity or diversified choices |
| R4 | 10 × 150 MW with 112.5 MW each | Inferred W2S2 locations or the W3S2 capacity ranking with at most three sites per area |
| R5 | 1 or 2 sites, 100% storage | 8060 alone, then 8060 and 8112 for cases 4 and 5 |
| R6 | 2 or 3 sites, 75%, 100% or 85% | 8129 and 2113, then 8061/8129/5049, then 8129/5049/2113 |
| R7 | Flexible | 15 sites at 85% or 50%, then 10 sites at 95% or 90% |
| R8 | Flexible | 10 sites at 90%, 5 at 85%, or the same 10 electrical picks at 100% and 100.67% |
| R9 | 1,500 MW local generation at 6161, zero battery | The requested eight grid rivals leave a ninth slot in the ten-team model. This rival adds zero net grid demand and pays the full generator costs. It can place in the standings. |

The [rival register](rivals.csv) lists every site, MW and MWh. Each battery has a four-hour rating. The two capacity-focused competitors use only the [top 13 standalone peak buses](../diversity/geography.csv). Peak headroom with carried storage idle is 1,577.50 MW at 8060, 1,563.18 MW at 8129 and 1,552.99 MW at 2113. These capacities share constraints and cannot be added. The [W2S2 reconstruction](../../../analysis/week2/results/submission2/winner_study/README.md) is a hypothesis. [Prices](../diversity/lmp/buses.csv) and [diversification lists](../diversity/overlap.csv) are prior screens. Actual awards and prices are solved again for each bid.

## Why both flexible rivals matter

Case 5 holds case 4's buses and all other requests fixed. R8 increases storage from 150 to 151 MW at each of its ten sites. Facing the 1,495 MW split, R8's award rises from 1,082.67 to 1,491.16 MW. R5 also rises from 1,179.00 to 1,480.23 MW. Both beat us for W3S2. This is an allocation response specific to these bids, with no guarantee of priority.

A different stress appeared with less storage. Holding R7 at 90% and dropping R8 from 100% to 75% in case 4 gives R5 the full 1,500 MW. We receive 1,299.56 MW and drop from first to third for W3S2. The threat comes from a different rival.

| R7 storage | R8 at 75% | R8 at 100% | R8 at 100.67% |
|---|---:|---:|---:|
| 75% | 3 / 2 / 1 | 1 / 1 / 1 | 3 / 1 / 1 |
| 90% | 3 / 1 / 1 | 1 / 1 / 1 | 3 / 1 / 1 |
| 100% | 2 / 1 / 1 | 1 / 1 / 1 | 2 / 1 / 1 |

Each cell shows our W3S2 rank with 1,495 / 1,509 / 1,515.25 MW. In this [nine-combination comparison](battery_grid.csv) the three bids win 3, 8 and 9 times. Cases 4 and 5 already occur in this grid. The seven extra variants are diagnostics only.

## Combining the cases

The primary capped comparison has 42 previous scenarios plus the first four new lineups. Case 5 stays separate as an above-100% stress. These counts are equally weighted tests, not win probabilities. The original mixed scenarios have their stored starting gaps. For each new lineup I fixed the assumed gap behind us in R1 through R9 order at $1M, $2B, $250M, $0, $8.206B, $8.5B, $17B, $5B and $45.4B. R4 is the zero-lead challenger as a W2S2-inspired hypothesis. These are illustrative, not published standings. Check the round-only ranks to see what happens with all nine rivals level. Case 5 puts the split second overall under those gaps and third with everyone level.

| Battery | Cumulative wins out of 46 | Round-only wins | Full awards | Worst MW | Cumulative wins including stress |
|---|---:|---:|---:|---:|---:|
| 1,495 | 42 | 40 | 43 | 1,299.17 | 42/47 |
| 1,509 | 41 | 40 | 43 | 1,497.62 | 42/47 |
| 1,515.25 | 41 | 40 | 44 | 1,499.47 | 42/47 |

None of the three placed fourth or worse overall in the 47 cases. The 1,495 MW split retains a one-win advantage in the capped comparison. The two larger plans reduce the most severe load losses. The 1,509 MW alternative saves $8.75M in storage capital over 1,515.25 MW when fully awarded.

## Reuse and verification

- [Model-ready five](fields.json) · [Capped 46](capped_fields.json) · [All 47](all_fields.json) · [Our three original inputs](bids.json) · [Our three comparison inputs](controls/bids.json)
- [Results by plan](summary.csv) · [Five-case scorecard](scenarios.csv) · [All team scores](teams.csv) · [Bus awards](sites.csv) · [Full audit](scorecard.csv)
- The course CSV validator passed all 114 modeled input checks across six bids and twelve rival sets. All 177 stored comparisons passed input, dispatch, battery and settlement checks. Our reconstructed bills differed by less than $0.08. These checks use the solved awards and rival bills. They verify score arithmetic and do not establish real rival behavior.

From the team root, use the local environment and the existing W3S2 inputs. The following reruns the studies and rebuilds the report data.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game
.venv/bin/python analysis/week3/w3s2_live.py
.venv/bin/python analysis/week3/w3s2_live_sensitivity.py
.venv/bin/python analysis/week3/w3s2_live_report.py
```

For another bid, pass a JSON mapping from unique names to rows of [bus ID string, connection MW, generator MW, storage MW]. Choose a fresh output directory. The suite choices are `five`, `capped`, `all` and `earlier`. The following example reuses the three original bids for the 46-case capped suite.

```sh
.venv/bin/python analysis/week3/w3s2_live.py --suite capped --bids runs/w3s2/live/bids.json --output runs/w3s2/live_capped_rerun
.venv/bin/python analysis/week3/w3s2_results.py live_capped_rerun
```
