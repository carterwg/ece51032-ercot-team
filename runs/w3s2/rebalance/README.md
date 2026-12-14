# W3S2 battery placement at 1,495 MW

Use the [nine-site trial CSV](../choices/rebalance_1495/team07_week3_sub2.csv) if pursuing first place at the fixed budget. The working submission was left alone.

| Bus | Requested load (MW) | Protected battery (MW) | Cut (MW) | Trial battery (MW) | Energy (MWh) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1041 | 75 | 76 | 0 | 76 | 304 |
| 1047 | 200 | 202 | 18.25 | 183.75 | 735 |
| 7079 | 500 | 505 | 2 | 503 | 2,012 |
| Other six unchanged | 725 | 732.25 | 0 | 732.25 | 2,929 |
| **Total** | **1,500** | **1,515.25** | **20.25** | **1,495** | **5,980** |

The other eight sites initially carry a combined 14.25 MW above their requested load. With 1041 fixed at 76 MW, those sites must end 6 MW below their combined load. The trial keeps seven of them above their load, including a 3 MW cushion at 7079. Only 1047 is below 1:1, at 91.875%. That is where both mixed-scenario shortfalls occurred.

## What changed

All cases use synthetic rivals, the W3S1 carryover, the same nine load requests, 120 hours of dispatch, and a zero starting lead over the closest rival. Each rival's battery is capped at its net load at every site. Wins are outright first places after adding assumed starting gaps to rival score differences. The mixed tests combine the 28 prior cases with 14 more. Those cases informed selection. The counts are conditional comparisons and do not estimate actual winning probabilities.

| Plan over 42 mixed cases | Wins | Fourth or worse | Exactly 1,500 MW | Mean MW | Worst MW |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original 1,495 MW with 55.75 MW at 1041 | 38 | 0 | 39 | 1,499.66 | 1,491.40 |
| Protected 1,515.25 MW | 37 | 0 | 41 | 1,499.99 | 1,499.47 |
| Cut 20.25 MW at 1047 alone | 38 | 0 | 40 | 1,496.07 | 1,363.42 |
| **Split across 1047 and 7079** | **38** | **0** | **40** | **1,496.10** | **1,364.29** |

The split kept every protected win and turned case 173 from second to first. Its first-place margin was $13.62 million after a $12.09 million deficit with the larger battery. In the 40 cases where both plans were fully awarded, $28.35 million in storage savings outweighed a mean $0.041 million increase in the electricity bill. The average score gain was $28.31 million.

Both losses of load occurred in storage-heavy fields. In case 190 we received 1,472.07 MW and lost $868.36 million in score relative to the protected plan. In case 204 we received 1,364.29 MW and lost $4.57 billion. We still won both because competitors were also constrained. Across all 42 equally weighted cases the split's mean score was $102.52 million lower. The larger plan is preferable for minimizing the size of shortfalls.

## Crowding tests

Each row reuses the same 14 rival backgrounds. One rival moves an existing request and equal battery capacity to the specified location, preserving total load and storage. The nearby test distributes 75 MW across 14 other low-price buses in the 1000 series. These are sensitivities, so avoid pooling them as independent observations.

| Rival move | Protected wins / full | Cut only at 1047 wins / full | Split wins / full | Split within 1 MW | Split worst MW |
| --- | ---: | ---: | ---: | ---: | ---: |
| 35 MW to 1041 | 12 / 13 | 11 / 11 | 12 / 12 | 13 | 1,299.17 |
| 75 MW to 1041 | 12 / 13 | 11 / 9 | 12 / 10 | 12 | 1,299.17 |
| 75 MW nearby | 12 / 13 | 11 / 9 | 12 / 10 | 12 | 1,299.17 |
| 150 MW to 1047 | 12 / 13 | 12 / 13 | 12 / 13 | 13 | 1,299.17 |

The original 1,495 MW plan won 7 of 14 and received the full 1,500 MW once when rivals moved 75 MW directly onto 1041. The split served 1041's 75 MW in all 98 tests. In case 198 the 2 MW shift back to 1047 recovered first place in each of the three 1041-area stress sets. The 75 MW direct test improved from 1,423.38 to 1,500 MW. Two direct-test shortfalls were just 0.089 and 0.048 MW. The other two were material. Case 209 delivered 1,370.67 MW and case 204 lost all of 1047 plus about 0.83 MW from 7079. The same hard backgrounds recur across the stress sets.

## Evidence and scope

- [Summary by complete comparison set](summary.csv) and [individual cases with site awards](cases.csv). Dollar columns ending in `_m` are millions in the game's ten-year score. Deltas use the protected bid as the reference.
- [Battery ratings](batteries.csv). The selected plan is `pair2`. The 14 mixed fields compare all eight single-site cuts. Only 1047 kept 13 full awards and 12 wins. Other single-site cuts kept at most 10 full awards. Even and proportional cuts gave only 762.89 and 275.67 MW respectively in case 204. Some alternatives have pilot cases only.
- The optional peak-day screen covered 58 reallocations plus the protected plan across ten backgrounds. It estimates possible awards before the tie-break. The table above uses full simulations. The two-bus alternatives were added after screening. The preferred bid is the strongest fully evaluated split here, with no claim of global optimality.
- [CSV checker](../choices/rebalance_1495/team07_week3_sub2.csv.check.json) and [98 score checks](score_checks.csv). The second calculation used the course scoring inputs, solved awards and rival bills. Our bill was recalculated from hourly purchases and prices to within $0.09 in every case. A separate full instructor-solver replay was stopped for runtime. This verifies settlement arithmetic at the simulated awards and does not independently certify the allocations.

The scripts in `analysis/week3` use the existing diversity and farwest cases. From the team root with the project environment active, the main comparisons can be repeated with the commands below.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game
.venv/bin/python analysis/week3/w3s2_rebalance.py mixed singles
.venv/bin/python analysis/week3/w3s2_rebalance.py mixed pair2
for group in development donor
do
  .venv/bin/python analysis/week3/w3s2_rebalance.py "$group" protected cut1047 pair2
done
for group in light direct near
do
  .venv/bin/python analysis/week3/w3s2_rebalance.py "$group" cut1047 pair2
done
.venv/bin/python analysis/week3/w3s2_rebalance_report.py pair2
file=runs/w3s2/choices/rebalance_1495/team07_week3_sub2.csv
.venv/bin/ercot-game-check-csv --file "$file" --artifact-dir ercot-connection-game/data/processed/activsg2000_representative_v1 --horizon 120 --json > "$file.check.json"
.venv/bin/python analysis/week3/w3s2_rebalance_check.py
```
