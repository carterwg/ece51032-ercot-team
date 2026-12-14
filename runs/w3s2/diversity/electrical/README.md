# Electrical diversity, Week 3 Submission 2

A 150 MW withdrawal at 7079 relieves the lower limit of line b02355 by about 32.46 MW under capacity-weighted generation balancing. The same withdrawal at 1047 consumes about 11.50 MW of margin. These buses can offset each other's effects on this line. In contrast, 7076, 7079 and 7080 have virtually identical responses on the 19 monitored line directions. Their local lines and actual bills may still differ.

## How the ten buses were chosen

1. Start from the [2,000-bus peak screen](../../../w3s2-siting/peak.csv). With W3S1 demand retained and batteries idle, 1,400 buses independently host a 150 MW block at period 109.
2. Compare each new location with every prior pick using the [signed flow changes](../../../w3s2-siting/signed.csv). Require at least 3 MW of difference on one or more of 19 monitored line directions for a 150 MW withdrawal. This is a chosen 2% separation threshold. It discourages duplicate electrical effects without requiring a different geographic area. The closest selected pair is 7077 and 7079 at 3.77 MW.
3. For each [step](steps.csv), maximize the average feasible additional background load after serving all selected sites. The [nine tests](background.csv) combine periods 109, 105 and 101 with three spatial patterns. The first follows W2S2 net awards excluding our 6161 block, the second follows W3S1 net load, and the third divides load equally across buses with standalone peak hosting above 1,350 MW. Each DC power flow problem can redispatch generation and uses all transmission limits. A dual upper bound rules out candidates that cannot improve the objective.
4. Fix the first ten greedy choices, verify each one to 0.001 MW, and check every allowable single-site replacement. No replacement improved the mean by more than that tolerance. Multiple tied combinations exist. This is a local optimum for the specified ten equal blocks.

## Interpreting the files

- [Shortlist](shortlist.csv) lists the ten picks in selection order followed by 15 alternatives, including substitutes for all ten positions. For a pick, the displayed loss is the decrease in average background capacity if we use the best permissible replacement instead. For an alternate, the loss assumes we replace the one original bus that makes the alternate work best. A zero is an electrical tie in this test. [Swap details](swaps.csv)
- [Flow changes](flows.csv) separates pressure from relief on each monitored line direction at the ten selected sites. Actual generation redispatch will change these estimates.
- [Comparison](comparison.csv) repeats the nine tests for the other layouts at their proposed load sizes. The pairwise separation column always compares equivalent 150 MW blocks. The signed line impact uses actual proposed MW. All computed capacities are for additional background demand beyond W3S1 and our proposed 1,500 MW. The averages span three different hours. None is a peak forecast, a guaranteed allocation, or an electricity bill. No batteries are active in these tests.

Reproduce from the team root with the existing siting files.

```sh
PYTHONPATH=ercot-connection-game .venv/bin/python analysis/week3/w3s2_div_electrical.py
PYTHONPATH=ercot-connection-game .venv/bin/python analysis/week3/w3s2_div_electrical.py runs/w3s2/diversity/{initial,single_screens,blended}.json
```
