# W3S2 · How much cheap power is available around 3038?

**Use about $21/MWh to evaluate an ordinary 75 MW rival bid.** The discount disappeared before most of the physical capacity was used. At 75 MW the seven-bus average was $21.14/MWh, with all 14 rival requests fully served. The baseline was $12.05/MWh. The 75 MW request is additional demand across the group, including any of our own new sites there.

## Rival bids split equally among the seven buses

These tests cover 3022, 3038, 3080, 3085, 3086, 3087 and 3128. Bus 3056 has its own export constraint. The seven buses contain 7.411 MW of W3S1 demand, already included. All LMPs are settlement prices in $/MWh. The mean weights the 120 periods using the game rules, then weights buses and scenarios equally. The bus range spans individual weighted averages over all seven buses and all scenarios. The peak range spans individual prices at period 109. Full counts refer to the rival’s new West block.

| Requested MW | Awarded MW, min–max | Full | Mean LMP | Bus LMP range | Peak LMP range | 1041 mean LMP |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | — | 12.05 | 5.13–17.21 | 28.92–158.71 | 11.94 |
| 2 | 2 | 14/14 | 13.00 | 6.93–17.86 | 28.92–158.71 | 11.91 |
| 5 | 5 | 14/14 | 14.30 | 10.45–19.41 | 28.92–158.71 | 11.88 |
| 10 | 10 | 14/14 | 16.58 | 11.54–20.81 | 28.92–158.71 | 11.94 |
| 15 | 15 | 14/14 | 18.45 | 15.04–20.91 | 28.92–158.71 | 12.14 |
| 20 | 20 | 14/14 | 19.70 | 17.49–21.21 | 28.92–158.71 | 12.10 |
| 25 | 25 | 14/14 | 20.46 | 18.87–21.33 | 28.92–158.71 | 12.11 |
| 40 | 40 | 14/14 | 20.94 | 19.31–21.37 | 28.92–166.01 | 12.12 |
| 50 | 50 | 14/14 | 21.03 | 19.53–21.50 | 28.92–166.01 | 12.13 |
| 75 | 75 | 14/14 | 21.14 | 20.46–21.53 | 28.92–166.01 | 12.16 |
| 100 | 100 | 14/14 | 21.17 | 20.84–21.58 | 28.92–166.01 | 12.16 |
| 125 | 117.48–125.00 | 13/14 | 21.23 | 20.96–21.79 | 28.92–166.01 | 12.16 |
| 150 | 121.09–150.00 | 10/14 | 21.82 | 20.95–23.87 | 28.92–165.87 | 12.17 |
| 250 | 129.73–231.70 | 0/14 | 42.21 | 21.07–65.86 | 48.79–112.06 | 12.26 |
| 350 | 138.75–246.01 | 0/14 | 43.27 | 21.08–65.93 | 49.88–114.09 | 12.30 |
| 450 | 146.66–266.61 | 0/14 | 40.45 | 21.08–66.13 | 49.86–109.48 | 12.04 |
| 600 | 149.78–290.14 | 0/14 | 37.65 | 18.70–66.14 | 50.43–112.84 | 12.18 |

At 100 MW, the rival received the entire block in every scenario. At 125 MW, the next tested size, it received the entire block in 13/14 scenarios. This is a sample result under competition. Allocation can curtail a site to serve demand elsewhere before its local lines hit a physical limit.

The 3038–3037 line hit its export limit with a nonzero shadow price in 66.3% of the weighted baseline periods and 0.0% at 75 MW. Additional local demand consumes cheap generation that would otherwise be unable to leave the area. Larger imports can eventually hit other limits.

At a 250 MW request, the 3015–3128 line limited imports in all 120 hours of 8 scenarios. In those cases bus averages were $45.86–65.86/MWh. The rival actually received 129.73–231.70 MW across the full set of scenarios.

At 75 MW in West, 1041 moved from $11.94 to $12.16/MWh and 2091 moved from $19.91 to $21.18/MWh. These changes include the effects of moving a rival from its original sites and reassigning capacity across all teams.

## Rival bids concentrated at 3038

Seven matched backgrounds, one from each rival family. The ranges still cover the seven buses, including those without new bids. The single-site results are sensitive to which bus is chosen.

| Requested MW | Awarded MW, min–max | Full | Mean LMP | Bus LMP range | Peak LMP range | 1041 mean LMP |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | — | 12.05 | 6.93–16.04 | 28.92–158.71 | 12.21 |
| 5 | 5 | 7/7 | 14.41 | 11.44–17.93 | 28.92–158.71 | 12.15 |
| 15 | 15 | 7/7 | 19.32 | 17.23–21.22 | 28.92–158.71 | 12.52 |
| 25 | 25 | 7/7 | 20.74 | 19.16–21.23 | 28.92–158.71 | 12.54 |
| 50 | 50 | 7/7 | 20.88 | 19.31–21.24 | 28.92–166.01 | 12.54 |
| 75 | 75 | 7/7 | 20.99 | 19.76–21.24 | 28.92–166.01 | 12.56 |
| 150 | 137.37–150.00 | 6/7 | 21.32 | 20.97–22.00 | 28.92–166.01 | 12.57 |
| 350 | 132.57–240.00 | 0/7 | 27.37 | 14.12–59.20 | 49.88–109.49 | 12.56 |
| 450 | 136.71–232.26 | 0/7 | 26.15 | 13.72–59.12 | 49.86–109.49 | 12.05 |

## Controlled peak-hour test

These tests fix W3S1 and all nine of our sites at 1,500 MW and exclude other new requests outside the seven buses. All batteries are idle for this price test. The 3015–3128 line limits imports at 166.12 MW with an even split. At 400.96 MW, the 3038–3037 line reaches its reverse limit. Concentrating all demand at 3038 gives a first price jump at 192.11 MW. Concentrating it at 3080 instead hits its own feeder near 49.62 MW.

| New load, MW | Peak LMP range across seven buses, $/MWh |
|---:|---:|
| 0 | 26.80–26.98 |
| 166 | 26.80–26.98 |
| 166.13 | 58.46–81.72 |
| 200 | 59.13–82.98 |
| 300 | 67.52–97.61 |
| 400 | 91.32–139.12 |
| 401 | 493.72–622.07 |
| 410 | 643.72–823.56 |

## Physical hosting limits

These are additional MW with our full nine-site plan fixed and no other new load outside the study area. Each column was checked across all 120 periods. The first column disables all storage. The remaining columns enable W3S1 and our batteries, with the specified battery power per MW of new West demand. Each row is an alternative, so individual limits cannot be added.

| Placement | Idle | 0% | 75% | 100% |
|---|---:|---:|---:|---:|
| Equal shares | 413.11 | 431.91 | 435.77 | 435.79 |
| Optimized shares | 440.37 | 453.65 | 459.60 | 459.60 |
| Equal on 3038, 3085, 3022 and 3128 | 406.28 | 425.76 | 432.73 | 432.80 |
| 3038 | 364.30 | 372.29 | 373.78 | 373.78 |
| 3085 | 395.50 | 415.62 | 422.46 | 422.46 |
| 3086 | 123.10 | 123.09 | 123.09 | 123.09 |
| 3087 | 147.20 | 147.20 | 147.20 | 147.20 |
| 3022 | 155.36 | 166.70 | 173.66 | 173.66 |
| 3128 | 173.11 | 173.11 | 173.28 | 173.28 |
| 3080 | 169.20 | 169.20 | 169.20 | 169.20 |

## Assumptions and checks

These are modeled outcomes. For each background I moved fully awarded 1:1 battery sites from one rival outside West to the test buses, starting with the largest donor sites. The rival’s total requested MW and storage stayed fixed. All nine rivals had batteries capped at site grid demand. I kept our original nine-site request unchanged, including 75 MW at 1041. I recalculated all awards, including ours, then reran centralized dispatch. The model can allocate less than requested. The independent physical limits above assume our plan receives all 1,500 MW.

Each zero-shift run reproduced the stored LMPs. Checks included allocation optimality tolerance, line limits, battery state of charge, settlement, daily energy balance and the awarded MW at the seven buses. The price ranges describe the scenarios tested. Different placements and battery ratios can produce different awards and prices.

[Results by size](summary.csv) · [All scenarios](comparison_cases.csv) · [Peak prices](peak_lmps.csv) · [Line limits](peak_crossings.csv) · [Idle capacity](static_capacity.csv) · [Active storage](storage_capacity.csv)

[Rival study](../../../analysis/week3/w3s2_west.py) · [Capacity tests](../../../analysis/week3/w3s2_west_capacity.py) · [Checks](../../../analysis/week3/w3s2_west_report.py)
