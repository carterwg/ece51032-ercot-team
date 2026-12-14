# W3S2 siting evidence

The screen covers all 2,000 buses at peak and 186 buses at seven load sizes across 20 hours. It proposes 27 layouts for joint scoring. These are screening results. They cannot establish an award, annual bill or rank.

| Bus | Peak MW | 50 MW LMP | 100 MW LMP | 150 MW LMP | 250 MW LMP | Other MW gained at 100 MW | Signed flow change at 100 MW |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1041 | 345.9 | 10.4152 | 10.4898 | 18.8036 | 29.0906 | -49.1642 | 7.3928 |
| 1065 | 324.4 | 10.9459 | 10.9459 | 17.1854 | 112.3633 | -52.7461 | 7.3843 |
| 1056 | 490.2 | 13.5431 | 14.0687 | 15.4423 | 32.1035 | -73.8219 | 7.3341 |
| 1048 | 628.6 | 18.6899 | 18.7314 | 18.8894 | 19.2425 | 0.0 | 7.6634 |
| 7080 | 974.0 | 18.3295 | 18.3691 | 18.3691 | 19.1891 | 0.0 | -21.6375 |
| 7077 | 213.0 | 17.2551 | 21.3545 | 22.7093 | 25.8989 | 758.626 | -21.4929 |
| 7150 | 591.2 | 19.0375 | 19.151 | 19.1708 | 19.2214 | 659.7609 | -17.5316 |
| 6076 | 590.7 | 19.2623 | 19.2953 | 19.3091 | 19.4446 | 359.381 | -0.6255 |
| 8057 | 1,577.5 | 19.927 | 20.0193 | 20.0236 | 20.0542 | -47.6041 | 5.3321 |
| 2021 | 1,551.5 | 19.9079 | 19.9817 | 19.986 | 20.0281 | -61.9368 | 5.8764 |
| 5358 | 1,068.1 | 19.8375 | 19.9459 | 19.9569 | 19.9699 | -96.6663 | 6.0379 |
| 6161 | 462.3 | 19.5529 | 19.5619 | 19.6331 | 19.7241 | -194.2645 | 15.1482 |

## How to interpret the probes

- **Peak MW** is the maximum extra demand at one bus at period 109 with the W3S1 published grid load carried, all storage idle and no new rivals. The single-site limit at 8057 matches the limits at 8060 and 8061 to 0.01 MW. These three share a corridor.
- **LMP** is the weighted mean settlement price in dollars per MWh for an isolated additional load in 16 ordinary-day probes. Each uses 3,500 MW of additional background load spread like W2S2 awarded grid demand excluding 6161. A dash means at least one infeasible probe. Four additional peak-day probes use no new rivals. All probes fix W3S1 batteries idle. [All prices and feasibility counts](price.csv)
- **Other MW gained** compares maximum feasible background MW with and without a new 100 MW load at period 109. The W2S2-inspired background shape is fixed, and its magnitude may change. The baseline is 1,058.0 MW. A positive number means the added withdrawal relieves congestion enough to increase other service under these assumptions. Each step is tested separately. [Changes by size, hour and rival mix](shift.csv)
- **Signed flow change** is the linear response on b02355 toward its lower flow limit, in MW, for 100 MW of additional demand. The balancing supply is distributed in proportion to generator capacity. Positive values consume margin and negative values relieve the limit. Actual dispatch can use a different balancing pattern. [All active directions](signed.csv)

## What to test in the joint model

1. Compare 1041 and 1065 at 50–100 MW against larger sites. Their isolated bills rise sharply above 100 MW. They have similar impacts on b00074 so the combined price could differ.
2. Combine Far West and Coast withdrawals that oppose each other on b02355. Keep 7077 small since its price rises between 50 and 100 MW. Check neighboring congestion and charging as well as the peak.
3. Compare the handcrafted relief portfolios with the four lp_ layouts. The latter use rounded blocks from a network LP that maximizes additional feasible rival demand while connecting 1,500 MW of flat load. It uses period 109, 105 and 101 with three fixed spatial shapes. These are W2S2 excluding 6161, W3S1, and equal shares among buses with over 1,350 MW of peak hosting. The LP files contain continuous site MW before rounding; the layouts include deliberate changes to investigate location, cost and size. No LP assumptions are used as final scores.

To regenerate the tables, run `.venv/bin/python analysis/week3/w3s2_layouts.py` from the repository root. The raw W3S1 reconstruction and W3S1 screen must be available in the runs folder. [Candidate sites](layouts.json)
