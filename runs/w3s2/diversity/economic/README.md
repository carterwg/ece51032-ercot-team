# Economic diversification at 150 MW per site

The [initial 10-site portfolio and 10 backups](shortlist.csv) screen for low prices that hold up under local crowding. The first ten sites are 7079, 7208, 2091, 2048, 1047, 8031, 7150, 1053, 6062 and 6075. **Treat 2091 and 2048 as alternatives** when refining the portfolio. Replacing either with 1071 materially improves the static joint price.

## How the screen works

1. Start with 174 buses from the [186-bus siting study](../../../w3s2-siting/report.md) that could each host 150 MW in all 20 sampled periods. Probe 150 MW and a second case with 100 MW extra demand at the same bus. [157 buses pass both tests](pricing.csv) in all 20 periods. This is a search pool drawn from the previous screen. Buses outside the pool may also be competitive.
2. Apply representative-hour weights. Give the 150 MW case 75% and the 250 MW shock 25% of the weight. The shock is a sensitivity assumption. It does not estimate the probability of a rival arriving. For each added site, minimize the equal-load portfolio's weighted mean LMP plus 0.2 times its average positive premium over the eligible-bus median during the worst 10% of weighted outcomes. The median for each observation uses that hour and load size. Premium contributions below zero count as zero. This penalizes price spikes that hit several sites at once.
3. Skip candidates whose [price paths](price_path.csv) differ from a selected site by less than $0.10/MWh on a weighted mean absolute basis. When scores tie to six decimals, prefer more standalone peak hosting, then the lower bus ID. A price match does not establish electrical equivalence.
4. Repeat with [different risk and crowding weights](sensitivity.csv). Buses 7079, 7208, 2091, 2048 and 1047 remained in the top ten in all eight versions. Individual sites can reprice each other when combined, so check them jointly.

## What changes with all ten sites connected

The [120-hour joint test](joint.csv) at ten equal loads gives a weighted price of $20.2794/MWh. Both North sites look cheap alone. Together they cost $21.91/MWh at 2091 and $21.53/MWh at 2048. The cheapest site in the combined portfolio is 1047 at $19.48/MWh.

I tested [32 single substitutions](swaps.csv), changing one North site at a time. Thirty variants served all 120 periods. Replacing 2091 with 1071 gives $19.8698/MWh and reduces the remaining North site's price to $19.55/MWh. Replacing 2048 with 1071 gives $19.8706/MWh. The first change cuts the static ten-year grid bill by about $37.8M at 1,500 MW. These are exploratory results from the same simulated load pattern.

All tests include published W3S1 net demand and idle storage. Periods 0–95 add 3,500 MW of background demand across W2S2 awarded grid buses excluding 6161. Periods 96–119 omit this background. The course weights apply to the respective sampled hours. Each load stays flat. These DC dispatch screens omit new rival allocation and charging. Use matched full-game results to decide which substitution to keep.

Run `.venv/bin/python analysis/week3/w3s2_div_economic.py --reprobe` from the team root to recompute both screens. Omit the flag to reuse the cached probes. [Script](../../../../analysis/week3/w3s2_div_economic.py)
