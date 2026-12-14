# Moving 375 MW of storage from Far West to Coast

**Keep the Far West option.** At identical site awards the unchanged site's bill rises in 11 of 12 comparisons. Moving to Coast reduces our total bill in 4 and improves our margin against the zero-lead rival in 4. These comparisons reuse three pilot fields and describe sensitivity to the assumed awards. They cannot estimate a win rate.

The unchanged site is 750 MW of load and 375 MW of storage at 8057 (East) or 2021 (North). Both 1048 (Far West) and 7080 (Coast) have 375 MW of load. We move the other 375 MW of storage between them. Total requested load stays at 1,500 MW with 750 MW of storage and no generation.

## Pilot with allocation enabled

Each cell reports awarded MW at the unchanged site / 1048 / 7080. In the low-price field the total is unchanged but the sites differ. None of the six comparisons preserves all awards.

| Field | Unchanged site | Far West | Coast | Rank change |
|---|---:|---:|---:|---:|
| historical | 8057 | 0 / 375 / 375 | 0 / 0 / 375 | 4 → 6 |
| historical | 2021 | 0 / 375 / 375 | 0 / 0 / 375 | 4 → 6 |
| storage | 8057 | 0 / 346.77 / 0 | 0 / 0 / 0 | 5 → 6 |
| storage | 2021 | 0 / 346.77 / 0 | 0 / 0 / 0 | 5 → 6 |
| low_price | 8057 | 750 / 375 / 0 | 750 / 0 / 375 | 2 → 2 |
| low_price | 2021 | 750 / 375 / 0 | 750 / 0 / 375 | 2 → 2 |

## Matched dispatch controls

Fix our three fractions at 100%. Give every grid-dependent rival site 25% or 10% of its request and every self-powered site 100%. Keep rival bids and all fractions identical within each pair. Use strict site discharge caps and optimize all storage jointly for each of five days. Both controls are feasible but bypass the allocation process.

Values are Coast minus Far West in millions of ten-year present-value dollars. Positive bill changes cost more. The margin gain equals the closest rival's bill change minus ours. The main price effect applies the change in LMP to Coast-case purchases. The remaining timing effect values purchase changes at the Far West-case LMP. The two add up to the unchanged site's bill change.

| Field | Site | Rival % | Main price | Main timing | 1048 bill | 7080 bill | Our bill | All rivals | Closest | Margin gain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| historical | 8057 | 25% | +1.53 | +0.04 | +3.04 | -0.22 | +4.39 | +3.17 | +0.29 | -4.11 |
| historical | 2021 | 25% | +1.18 | ≈0 | +3.68 | -0.08 | +4.78 | +3.01 | +0.28 | -4.50 |
| storage | 8057 | 25% | +13.89 | ≈0 | +10.12 | -6.46 | +17.55 | +32.73 | +4.79 | -12.77 |
| storage | 2021 | 25% | +15.92 | ≈0 | +11.21 | -6.35 | +20.78 | +37.57 | +5.64 | -15.14 |
| low_price | 8057 | 25% | +0.37 | ≈0 | +0.81 | -10.52 | -9.35 | -8.01 | -1.17 | +8.18 |
| low_price | 2021 | 25% | +0.50 | ≈0 | +1.01 | -9.31 | -7.80 | +10.10 | +1.05 | +8.85 |
| historical | 8057 | 10% | +0.31 | +0.02 | +2.53 | +1.49 | +4.35 | +0.12 | -0.12 | -4.46 |
| historical | 2021 | 10% | -0.03 | +0.01 | +2.16 | +1.67 | +3.81 | +0.50 | -0.02 | -3.83 |
| storage | 8057 | 10% | +0.45 | +0.02 | +2.59 | -4.03 | -0.96 | -0.43 | +0.06 | +1.02 |
| storage | 2021 | 10% | +0.54 | ≈0 | +2.88 | -4.31 | -0.89 | +0.29 | +0.15 | +1.03 |
| low_price | 8057 | 10% | +0.14 | +0.01 | +2.48 | -2.36 | +0.26 | +1.16 | +0.17 | -0.09 |
| low_price | 2021 | 10% | +0.56 | +0.01 | +2.49 | -1.85 | +1.21 | +1.92 | +0.30 | -0.91 |

In every case where moving to Coast saves money, the savings come from 7080. Costs rise at the unchanged site and 1048.

## Charging and scarce hours

The moved battery charges at a lower weighted LMP at the Coast site in 12 of 12 pairs. Our three-site bill during periods 107–111 rises in 12 of 12. These five hours have the least system headroom. Each receives only 7.02 weighted hours versus 581–700 per hour on the four other days.

Arrows show Far West to Coast. LMPs are dollars per MWh. Discharge is the moved battery's physical MWh during 107–111. Bill changes cover all three sites in millions of dollars. The charging column covers non-scarce hours when any of our batteries charges in either case. The last three columns sum to our total bill change.

| Field | Site | Rival % | Charge LMP | Discharge MWh | Main LMP at 109 | Charging | Scarce | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| historical | 8057 | 25% | 18.70 → 18.24 | 1291 → 0 | 27.39 → 35.84 | +31.56 | +0.36 | -27.53 |
| historical | 2021 | 25% | 18.70 → 18.28 | 1287 → 0 | 27.50 → 185.21 | +27.62 | +1.43 | -24.27 |
| storage | 8057 | 25% | 18.85 → 18.38 | 1213 → 84 | 27.75 → 28.12 | +12.34 | +0.22 | +4.99 |
| storage | 2021 | 25% | 18.80 → 18.46 | 1167 → 0 | 27.64 → 28.06 | +21.51 | +0.29 | -1.02 |
| low_price | 8057 | 25% | 18.64 → 18.41 | 993 → 525 | 35.85 → 176.76 | -24.59 | +1.26 | +13.98 |
| low_price | 2021 | 25% | 18.64 → 18.51 | 580 → 454 | 45.47 → 272.73 | -23.43 | +1.63 | +14.00 |
| historical | 8057 | 10% | 18.64 → 18.17 | 1127 → 0 | 26.17 → 25.88 | +9.09 | +0.38 | -5.13 |
| historical | 2021 | 10% | 18.64 → 18.18 | 1127 → 0 | 27.13 → 27.45 | +16.52 | +0.36 | -13.07 |
| storage | 8057 | 10% | 18.64 → 18.18 | 1146 → 0 | 27.18 → 27.22 | +2.31 | +0.41 | -3.68 |
| storage | 2021 | 10% | 18.64 → 18.20 | 1112 → 0 | 27.20 → 27.45 | +15.00 | +0.39 | -16.28 |
| low_price | 8057 | 10% | 18.64 → 18.25 | 1323 → 0 | 26.17 → 26.18 | +5.22 | +0.41 | -5.37 |
| low_price | 2021 | 10% | 18.64 → 18.32 | 1258 → 0 | 27.13 → 27.45 | +1.35 | +0.40 | -0.55 |

The exact dispatch and dual prices can vary across equally optimal solutions. Rival numbers in the [decomposition](decomposition.csv) follow each field's one-based input order. The [pair summary](impact.csv) identifies the closest rival. The JSON files retain both hourly settlement price and purchased MW by site. To regenerate, run `.venv/bin/python analysis/week3/w3s2_placement.py` after the pilot.
