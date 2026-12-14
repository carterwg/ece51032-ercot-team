# Reconstructing the Week 2 Submission 2 winner

**A single rule matches all ten likely sites.** Account for the prior round's grid load, rank all 2,000 buses by how much additional demand each can host and keep the highest-ranked ten with a maximum of three per area. That gives three sites each in East, North Central and North, plus one in Far West. The [interactive comparison](compare.html) lets you vary the area limit.

The reconstruction is an inference from awarded bus totals and published scores. Neither team IDs nor the winner's decision process appear in the public CSV. We found the area limit after inspecting those results. The match cannot establish their intent or prove the rule is optimal.

## What the archive supports

Each inferred site contributes 150 MW of load with no private generation, 112.5 MW of battery power and 450 MWh of energy. The [published bus totals](../../../../../submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv) include other teams at shared sites.

| Peak rank | Area | Bus | Standalone MW | Evidence |
|---:|---|---|---:|---|
| 1 | East | 8082 Franklin | 2,884.0 | Direct 150 / 112.5 |
| 2 | East | 8155 Bremond | 2,875.3 | 650 load less 500 generation |
| 3 | North Central | 5131 Belton | 2,861.3 | Inferred 150 / 112.5 plus 400 / 400 |
| 4 | North Central | 5279 Temple | 2,858.3 | Direct 150 / 112.5 |
| 5 | North Central | 5358 Riesel | 2,847.8 | Direct 150 / 112.5 |
| 10 | East | 8043 Fairfield | 2,785.0 | 300 load less 150 generation |
| 13 | North | 2054 Wichita Falls | 2,758.5 | Direct 150 / 112.5 |
| 16 | Far West | 1079 Odessa | 2,752.3 | 650 load less 500 generation |
| 28 | North | 2127 Miami | 2,725.6 | Direct 150 / 112.5 |
| 46 | North | 2002 Savoy | 2,689.5 | 650 load less 500 generation |

Five rows directly show the proposed combination. Four more have exactly 150 MW net load and 112.5 MW of storage. For those four, separating generation from the battery-backed block is an assumption. **5131** is the only bus with more than 150 MW of new grid demand where removing a 150 / 112.5 block leaves equal positive grid load and battery power. It ranks third independently of the Submission 2 results. [Site details](likely_sites.csv)

The [Week 2 scoring setup](../../../../../configs/rounds/week2_release_1500mw.json) had no grid energy charge. Ten such blocks give 1,500 MW of load and 1,125 MW / 4,500 MWh of batteries. The score is $53.214861B. At $1.4M per MW of four-hour storage, using 375 MW less than Team 07 saves $525M. Both scores match the [reported result](../../../../../submission_archive/week_2_submission_2/result.md).

The score alone is ambiguous. A [different grouping](../../../../../submission_archive/week_2_submission_2/rival_strategies.md) also rounds to $53.215B. The ten-block explanation has two more checks. First, it matches a simple pre-bid network screen. Second, the [possible division of every bus](possible_bus_splits.csv) accounts for the load, generation and storage power on all 136 rows. The [ten resulting scores](possible_class_groups.csv) match the round's high, median ($44.762B), low ($7.467B) and the three-way tie for second ($52.690B). Those splits are one arithmetic explanation of awards. They do not recover private bids, simulate their curtailment or identify the actual teams.

## What could have motivated this choice?

The [top ten without an area limit](area_comparison.csv) include seven North Central and three East buses. Ranks 6–9 are all North Central. Skipping those four once the area has three sites explains why the next selection jumps to 8043 at rank 10. The final site at rank 46 edges out West bus 3048 at rank 47 by only about 4.8 MW. The last pick is sensitive to small changes in assumptions.

| Maximum sites per area | Likely sites matched | Largest regional position at 1,500 MW | Combined peak hosting MW |
|---|---:|---:|---:|
| 2 | 7 | 300 MW | 2,848.69 |
| 3 | 10 | 450 MW | 2,821.96 |
| 4 | 8 | 600 MW | 2,830.13 |
| No limit | 6 | 1,050 MW | 2,837.41 |

The three-site rule gives up just 0.54% of combined peak capability versus the unrestricted top ten. The two-site rule actually provides slightly more capability, so standalone hosting alone cannot establish why three was chosen. Geographic spread can limit reliance on one area, although several candidate buses are directly connected and can face common constraints.

Eight of the ten already had Submission 1 additions, five with at least 500 MW of net load. Avoiding occupied buses does not explain the pattern. With the same three-per-area limit, ranking by original Week 2 hosting before Submission 1 reproduces only two buses. Peak LMP and total incident line rating each reproduce zero. [All tested rules](rule_comparison.csv)

## How the calculations were checked

The [revised prior installations](../../../public_results/new_installations_by_bus_w2s1.csv) contribute about 12,750 MW of net grid load. The network probes hold this load fixed, leave prior batteries idle and omit competitors' new bids. Using the course DC power flow network, each [standalone limit](s1_peak.csv) maximizes extra demand at one bus in period 109. Combined limits independently maximize equal demand across the ten buses before the team cap. Never add the standalone limits. These benchmarks describe pre-bid strength rather than actual class awards.

Gurobi screened all 2,000 buses. A [second calculation in HiGHS](solver_check.csv) confirmed the order of the top 55, with maximum disagreement under 0.000021 MW. All ten selected buses had their [minimum across 120 periods](selected_hours.csv) at period 109. An unselected bus's minimum cannot exceed its period-109 result. This establishes that the greedy selection is unchanged using full-horizon minima under these assumptions. The area mapping uses the first digit of the bus ID and agrees with every named area in both rounds.

From the team root, run the [analysis](../../../w2s2_winner_evidence.py) without solver calls to check the saved results. Add `--rerun` to refresh all the network probes with Gurobi and HiGHS.

```sh
.venv/bin/python analysis/week2/w2s2_winner_evidence.py
PYTHONPATH=ercot-connection-game .venv/bin/python analysis/week2/w2s2_winner_evidence.py --rerun
```
