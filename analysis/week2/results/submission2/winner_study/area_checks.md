# Why four areas appeared in the W2S2 reconstruction

The [awards](../../../../../submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv) use eight geographic areas. The [reconstructed portfolio](likely_sites.csv) can be reproduced by picking ten sites in [descending order of individual peak hosting capacity](s1_peak.csv), with at most three per area. No advance choice of four areas is needed. The awards combine teams, so the actual selection policy is unknown.

| Area | First eligible bus | Rank among all buses | Individual peak MW | Likely picks in area |
|---|---:|---:|---:|---|
| East | 8082 | 1 | 2,884.0 | 8082, 8155, 8043 |
| North Central | 5131 | 3 | 2,861.3 | 5131, 5279, 5358 |
| North | 2054 | 13 | 2,758.5 | 2054, 2127, 2002 |
| Far West | 1079 | 16 | 2,752.3 | 1079 |
| West | 3048 | 47 | 2,684.7 | — |
| South Central | 6107 | 53 | 2,650.8 | — |
| South | 4195 | 82 | 2,200.0 | — |
| Coast | 7414 | 91 | 1,968.9 | — |

Four is the minimum number of areas that can hold ten sites under this cap. The tenth site, 2002, ranked 46th at 2,689.5 MW. Bus 3048 came next, just 4.8 MW behind. A two-site limit would give a different [five-area selection](area_comparison.csv).

## Geography and transmission

The [branch table](../../../../../ercot-connection-game/data/processed/activsg2000_representative_v1/branch_limits.csv) has 3,206 active branches. Of these, 131 link buses with different area prefixes, connecting 15 distinct pairs of areas. Each pair is one direct area interface by this counting convention. The number of independent congestion constraints depends on dispatch and loading.

Five likely picks form a continuous chain of direct connections. Starting in East, 8082 connects to 8155, which links across the boundary to 5358 in North Central. From there the chain continues to 5279 and 5131. The branch IDs in order are b03136, b01515, b01412 and b01152.

I also checked the effect of shifting 150 MW of demand from 8155 to 5358 with generation fixed. Across 54 monitored branches the largest change in MW was 0.1515 MW on b00376. The largest change as a share of a branch rating was 0.044% on b03196. Moving that demand from 8155 to 8043, both in East, changed flow on b03197 by 1.6573 MW. The two buses across the boundary had more similar effects on these lines than the two in East. Local flows elsewhere can differ.

The calculation uses [load transfer factors](../../../../../src/team_strategy/clustering/groups.py) with reference bus 7098. For each branch, take the absolute difference between the two buses' rating-normalized factors and multiply by 150 MW. The common reference cancels. Following the [Week 2 screening method](../../../w2s2_bus_ranking.py), monitor branches loaded to at least 90% in the baseline peak dispatch plus branches with a hosting gain above 0.00001 MW per MW of extra rating in the earlier [line study](../../../../../runs/week2-line-siting/limiting_lines.csv).

## Would a fifth area help?

I kept the first nine sites fixed and changed only the last bus. I used the [same joint hosting calculation](../../../w2s2_winner_evidence.py) with equal load at all ten sites, maximizing the total before applying the team limit. This is period 109 with revised W2S1 net load, idle storage and no new competing bids.

| Last bus | Area | Areas represented | Joint peak MW |
|---|---|---:|---:|
| 2002 | North | 4 | 2,822.0 |
| 3048 | West | 5 | 2,813.7 |
| 6107 | South Central | 5 | 2,845.5 |
| 4195 | South | 5 | 3,004.7 |
| 7414 | Coast | 5 | 3,008.7 |

The Coast substitution adds 186.7 MW of joint headroom in this test despite ranking 91st individually. All five combinations exceed 1,500 MW in isolation. This test cannot predict allocation or cost with competitors. It shows why a search for complementary sites should consider buses below the individual cutoff.
