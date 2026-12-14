# W3S2 | Who beats Team 07 with 1,504.20 MW of storage?

Our [nine-site bid](../choices/trim_1504p2/team07_week3_sub2.csv) wins 43 of the original 47 simulated lineups cumulatively and 42 on W3S2 alone. We ask for 1,500 MW of load and 6,016.80 MWh of storage. The R numbers identify bids within each simulated lineup. The same number in another lineup can refer to a different strategy.

## Four cumulative losses

Every winner and Team 07 received 1,500 MW with no private generation. Each winner paid more for electricity and saved more than that difference on four-hour batteries. Amounts below are millions of dollars. Subtract the extra electricity bill from battery savings for the round lead, then subtract the rival’s assumed starting deficit for the cumulative lead.

| Case | Winner | Our place | Storage MW | Battery savings | Extra bill | W3S2 lead | Starting deficit | Cumulative lead |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 168 | R5 | 2 | 1,369.85 | 188.09 | 95.99 | 92.10 | 25 | 67.10 |
| 194 | R6 | 3 | 1,125 | 530.88 | 135.47 | 395.41 | 250 | 145.41 |
| 196 | R9 | 2 | 1,275 | 320.88 | 89.82 | 231.06 | 0 | 231.06 |
| 201 | R8 | 2 | 1,275 | 320.88 | 107.04 | 213.84 | 5 | 208.84 |

* **168** used 15 sites of 100 MW. Nine had 100 MW batteries, four had 75 MW, bus 5131 had 93.18 MW and 1047 had 76.67 MW. The ratios are based on historical bus totals, capped at 100%.
* **194** used 300 MW of load and 225 MW of storage at each of 8126, 8060, 8112, 8127 and 2113. All five were among the [top 12 individual hosting limits](../diversity/geography.csv). R2 also beat us by $59.63M with 1,401.67 MW on 15 sites.
* **196** concentrated 750 MW at 8155 and 150 MW each at 5131, 5179, 6036, 6333 and 7422. It used 85% storage throughout.
* **201** spread the same 85% ratio across 25 buses, each with 60 MW of load and 51 MW of storage.

In **180** R1 beat us by $226.54M in W3S2 alone. Its $2B assumed starting deficit kept it third cumulatively. We led R8 by $78.11M overall.

[Full rival site list](rival_sites.csv) · [Score and cost breakdown](rivals_ahead.csv) · [All original standings](baseline_rankings.csv)

## Replaying the Week 2 winner

The [archive](../../../submission_archive/week_2_submission_2/result.md) reports a $53.215B top score and Team 07 tied for second at $52.690B. The [published file](../../../submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv) groups awards by bus without private team IDs. One [reconstruction](../../../analysis/week2/results/submission2/winner_study/README.md) fits the winning score and reconciles all 136 bus rows. Other groupings could fit. The inferred winner uses ten 150 MW sites, each with 112.5 MW of storage, 450 MWh and no generation. Its buses are 8082, 8155, 5131, 5279, 5358, 8043, 2054, 1079, 2127 and 2002.

| W3S2 experiment | Team 07 | Inferred W2S2 winner | Interpretation |
|---|---|---|---|
| Only two new bids | 2nd, $51.012B | 1st, $51.431B | Both receive 1,500 MW. We save $111.80M on electricity and pay $530.88M more for storage. |
| All nine rivals repeat inferred W2 awards | 1st, $50.833B | 8th, $13.731B | Our margin over second is $79.58M. The inferred winner gets 401.71 MW, including 150 MW each at 1079 and 2127. |
| Replace the closest rival in each of 47 lineups | 40 round wins, 42 cumulative wins | 1 round and cumulative win | We finish ahead of the reconstructed bid 46 times. A different rival wins the round six times. |

The class replay uses [estimated awards as requests](../../../analysis/week2/results/submission2/winner_study/possible_class_groups.csv). Three rivals therefore request less than 1,500 MW and one uses 120% storage. This sensitivity does not reconstruct unobserved curtailed requests. Standings in both single experiments start level. All experiments retain the entire W3S1 system.

In the 47 replacements the other eight rivals are fixed within each case. The inferred winner starts level with us and the others retain their original simulated gaps. Two lineups already contained this exact bid in that role. We receive all 1,500 MW in 45 cases. The inferred winner receives 1,500 MW once, has a median award of 349.34 MW and gets zero in 22 cases. It wins scenario 184 by $489.88M, receiving 1,500 MW against our 1,499.30 MW. These frequencies describe the selected scenarios, not estimated odds.

[Two-bid and class rankings](direct_and_class.csv) · [47 paired outcomes](closest_rival_47.csv) · [Every replay ranking](all_replay_rankings.csv) · [Inferred winner's bus awards](w2_replay_sites.csv)

## Separate test replacing the four winning rivals directly

Each row replaces the original winner with the reconstructed bid and starts it level with Team 07. All other bids remain fixed. Scenario 196 already used that rival slot in the previous test. These are W3S2 ranks.

| Case | Replaced | Our place | W2 winner's place | W2 winner's award MW |
|---|---|---:|---:|---:|
| 168 | R5 | 1 | 7 | 876.99 |
| 194 | R6 | 2 | 4 | 1,313.28 |
| 196 | R9 | 1 | 7 | 663.48 |
| 201 | R8 | 1 | 5 | 1,152.94 |

In 194 the two bids have identical total load and storage. The ten-site reconstruction loses 186.72 MW, mainly at 5131. R2 takes first by $58.06M. The original five-site bid kept all 1,500 MW. Across the original lineups, only one of 40 uniform 75% bids and three of 32 uniform 85% bids received all 1,500 MW. All four beat us on round score. The sample includes repeated strategies.

[Four winner replacements](replace_four_winners.csv) · [Uniform storage ratios](uniform_rivals.csv)

## Reproduction

The simulation uses five weighted days, 120 hourly periods, W3S1 carryover, joint dispatch and W3 electricity pricing. The report checks the original bid, field hashes, dispatch, awards, our bill and every team's score. Dollar columns ending in `_m` are in millions. Ranks shared by tied scores use the best occupied position. The prior standings are hypothetical.

From the team repository with the earlier W3S2 inputs and baseline results available, run

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game
.venv/bin/python analysis/week3/w3s2_rival_replay.py --workers 6
.venv/bin/python analysis/week3/w3s2_rival_report.py
```
