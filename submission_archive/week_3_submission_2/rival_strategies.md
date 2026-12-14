# W3S2 rival strategies and failure cases

The rival bids are hypothetical. Each of nine rivals requested 1,500 MW in the main comparison. We capped each rival site's battery power at its connection capacity less private generation. We modeled a tie with the nearest rival and varied the deficits of the rest. Round ranks ignore those deficits. [Lineup generator](../../analysis/week3/w3s2_fields.py) · [Standings sensitivity](../../runs/w3s2/miqp/checks.csv)

## Five-site rival

In scenario 194, R6 requested 300 MW of load and 225 MW of battery power at each of 8126, 8060, 8112, 8127 and 2113. With both bids fully served, R6 saves $532M on storage relative to Team 07. A loss of service can outweigh that saving.

| Scenario 194 with our submitted bid | Our MW | R6 MW | Our round advantage over R6 | Our overall place |
|---|---:|---:|---:|---|
| Original nine rivals | 1,500.00 | 1,342.11 | +$4,947.97M | First |
| R2 copies our earlier eight-site bid | 1,487.42 | 1,498.94 | −$850.52M | Second |
| R2 copies our ten-site layout with 100% storage | 1,500.00 | 1,500.00 | −$456.32M | Second |
| R2 copies the exact ten-site bid | 1,472.70 | 1,500.00 | −$1,382.46M | Tied third |

R6 started $250M behind us in this modeled field. The copying variants were separate stress tests outside the 102 lineups. With only the two new bids present and the same carried sites, both received 1,500 MW and R6 won by $395.09M. [Full results for both finalists](../../runs/w3s2/miqp/rival194/comparison.csv) · [Replay code](../../analysis/week3/w3s2_miqp_194.py)

## Other important cases

- **173** was the only overall loss for the ten-site bid, by $8.22M. Both teams received full service. Our bill fell by $7.07M versus the original eight-site run, while R9 saved $25.25M.
- **196 and 201** were losses for the earlier eight-site bid. The ten-site plan received all 1,500 MW in both. The previous winners fell to 1,244.69 MW and 1,440 MW respectively.
- **211** was the largest cut for the submitted bid. Crowding reduced 7079 by 53.95 MW and 1041 by 28.22 MW. We retained 1,417.83 MW and won overall.
- **Fresh case 35** cut the entire 75 MW at 8155. All three finalists still won in their respective runs.

[All paired comparisons](../../runs/w3s2/miqp/all_cases.csv) · [Submission record](result.md) · [Study index](README.md)
