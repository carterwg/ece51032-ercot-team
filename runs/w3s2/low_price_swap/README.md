# W3S2 · Can a cheap bus pay for extra battery capacity?

**Keep 2091 in the nine-site plan under the mixed-rival assumption.** Giving 1061 a 76 MW battery for a 75 MW request helped with direct competition, but the other cheap site, 1041, lost service. The four replacement locations each scored below the original in every one of the 14 mixed scenarios.

[Interactive comparison](compare.html) · [Original nine-site plan](../choices/diversity_north_1495/team07_week3_sub2.csv) · [Paired tests](../../../analysis/week3/w3s2_price_swap.py)

## Economics

The scoring weights sum to 61,526.5743 discounted hours. A $1/MWh saving on a fully served 100 MW load saves $6.153M in the score. The undiscounted ten-year figure is $8.76M. One extra MW of battery power with four MWh of storage costs $1.4M. At 75 MW the required price saving is $0.303/MWh if all other purchases and awards stay fixed.

The starting plan has 75 MW at 2091 backed by 75.75 MW of batteries, and another 75 MW at 1041 backed by 55.75 MW. Each direct replacement uses 76 MW of battery, adding just $0.35M of capital to the original at full award. To isolate the storage effect, I separately tested 75, 75.75 and 76 MW at 1061. All bids request 1,500 MW with zero private generation.

## Matched mixed-rival comparison

These are the same 14 fields used to check the nine-site plan, two per rival family. The nine rivals at each field have battery power capped at each site's grid load. No new rival directly requested load at the four proposed sites. This comparison reuses the earlier validation fields and is exploratory. Each win assumes a zero lead over our nearest competitor and the same modeled gaps for everyone else.

| Change | Mean score | Difference from original | Full | First |
|---|---:|---:|---:|---:|
| Keep 2091 and existing batteries | $50.8415B | — | 12 | 12 |
| Move to 1061, 76 MW battery | $50.0234B | −$818.03M | 4 | 8 |
| Move to 1065, 76 MW battery | $50.0440B | −$797.48M | 3 | 8 |
| Move to 3022, 76 MW battery | $50.8341B | −$7.33M | 12 | 12 |
| Move to 3128, 76 MW battery | $50.8337B | −$7.74M | 12 | 12 |
| Move to 1061 and put 76 MW at both 1061 and 1041 | $50.7966B | −$44.90M | 13 | 12 |
| Keep 2091 and put 76 MW at both 2091 and 1041 | $50.8348B | −$6.69M | 13 | 12 |

The $11.57/MWh estimate for 1061 came from [the dispatch before the swap](../diversity/lmp/buses.csv). In the four common full awards, 1061 cost $19.28/MWh effective and 1041 climbed by $7.72/MWh to $19.37. This raised the whole bill by $40.78M on average. The replacement got all 75 MW in every field, but 1041 was cut in ten. The mean loss across all 14 includes lost service. Comparing 75 with 76 MW at 1061 raised our mean score by $1.30M, with no additional wins. That small improvement did not offset the cost of the location change.

Moving only 12 MW to 1065 with a 13 MW battery, leaving 63 MW with 63.75 MW of battery at 2091, improved the score in 9 of 14 cases. It saved $2.91M in electricity and earned $1.51M after capital on the 12 shared full awards. Two larger cuts at 1041 lowered the average score by $52.07M across all cases. The 10 MW move to 1061 with an 11 MW battery lowered the average by $45.74M.

[All mixed results](mixed_summary.csv) · [Cases and cuts](mixed_cases.csv) · [Head-to-head results](mixed_pairs.csv)

## Direct competition

In each of two existing backgrounds, the closest rival shifted 75, 300 or 500 MW to 1061 with equal battery power. The rival still requested 1,500 MW with 1,500 MW of batteries. These are six linked stress cases. Keep them separate from the primary comparison.

With that rival requesting 300 MW in background 197, going from 75 to 76 MW of battery took our award at 1061 from 30.01 to 75 MW. Our 1041 award remained close to 28.17 MW either way. Across the six cases, the extra MW increased average total awards by 20.32 MW and mean score by $685.90M versus 75 MW at 1061. Both won three times. The modeled allocation maximizes class service, so this is a conditional advantage. It cannot guarantee priority.

With 76 MW at both sites, the original locations and the 1061 swap each received all 1,500 MW in all six tests. Keeping 2091 won six, moving to 1061 won five. The same-budget original locations averaged $2.46M more. These backgrounds were constructed to test crowding, so those frequencies do not estimate the probability of encountering it.

[Stress results](meeting_summary.csv) · [Rival awards and our cuts](meeting_cases.csv) · [Paired tests](meeting_pairs.csv)

## Checks

The analysis verified 212 results covering 120 periods each, including 14 previously saved controls. It checked the input hashes, battery state and power, load awards, settlement and ranks. Recalculated bills matched saved bills to within $0.10. The comparison includes the value of curtailed load and scales capital with the awarded equipment. Prices in the dashboard are effective purchase prices. The case files also contain time-weighted settlement LMPs.

Run `.venv/bin/python analysis/week3/w3s2_price_swap.py` from the team root to reconcile saved results and rebuild the dashboard. Add `--run` to compute missing cases using the existing campaign, W3S1 carryover and matched rival inputs.
