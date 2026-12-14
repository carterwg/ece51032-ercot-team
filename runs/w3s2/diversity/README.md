# Choosing buses for W3S2

[Explore the results](compare.html) · [Nine-site candidate](../choices/diversity_north_1495/team07_week3_sub2.csv) · [Checker record](check_candidate.json)

**Start with 7079, 1047 and 7150, then size the other six sites around them.** Among the four finalists at the same 1,495 MW battery budget, the version with 75 MW at 2091 won 12 of 14 fresh scenarios. It received the full 1,500 MW in 12. Both partial awards were wins. Its two second-place finishes came with full service. All scenarios are conditional simulations with unknown real competitor choices.

## Three ways to choose ten buses

I started with equal 150 MW sites, each equipped with a 150.8 MW four-hour battery, so the initial methods differed only in location. Selection order is shown below. [All memberships, price screens and signed flows](overlap.csv)

| Choice | Electrical | Economic | Geographic |
|---:|---:|---:|---:|
| 1 | 7077 | **7079** | 8060 |
| 2 | 6076 | 7208 | 5049 |
| 3 | **7079** | 2091 | 2113 |
| 4 | **7150** | 2048 | 3088 |
| 5 | **1047** | **1047** | 1079 |
| 6 | 1041 | 8031 | **7079** |
| 7 | 7190 | **7150** | 6004 |
| 8 | 7429 | 1053 | 4014 |
| 9 | 6293 | 6062 | 8061 |
| 10 | 7261 | 6075 | 2021 |

- **Electrical.** Of 2,000 buses, 1,400 could individually host at least 150 MW at period 109. At each step I maximized the average remaining room for rival load over three hours and three background demand patterns. Each bus had to differ from each existing pick by at least 3 MW on one of 19 monitored line directions for a 150 MW withdrawal. I checked all eligible single-site replacements. [Method and backup buses](electrical/README.md)
- **Economic.** The available detailed screening pool covered 186 buses. Of those, 157 passed 20 individual price probes at both 150 and 250 MW. I scored prices with 75% weight on ordinary local loading, 25% on an extra 100 MW of same-bus demand, and a penalty for simultaneous price spikes. I skipped near-duplicate price profiles. These weights are screening choices. [Economic assumptions and sensitivity tests](economic/README.md)
- **Geographic.** I ranked all buses by individual period-109 hosting within each of eight areas, took the strongest from each, then took the two strongest runners-up. Rankings within 0.01 MW are effectively tied. I also tested the inferred W2S2 three-per-area rule in the first 14 cases. [All area rankings](geography.csv) · [Early results](panel_summary.csv)

**Priority rule.** A joint electrical and economic pick gets priority. I used geographic spread to look for backups, and allowed multiple sites in an area if their network effects and prices complemented the rest. The final choice was based on full dispatch, allocation and scoring. No geographic quota was imposed on the finalists.

### What the individual screens missed

- **7079** made all three lists. At equal size, 7076 and 7080 have nearly the same price and monitored flow responses. Picking multiple members of that group offers little extra protection against a shared bottleneck. The tiny peak ranking difference among these buses cannot establish a unique winner.
- **1047 and 7079** affect b02355 in opposite directions under capacity-weighted generation balancing. At 150 MW each, 1047 uses about 11.5 MW of margin while 7079 relieves 32.5 MW. This is one modeled line response. Actual redispatch changes flows.
- **7150** helps with congestion but can itself be cut. The 250 MW version lost 459 MW summed over two development cases. Moving 75 MW to 7077 and another 75 MW to 2091 raised the worst remaining background headroom over the three peak patterns from 623 to 1,071 MW. This compares 1,500 MW of flat load with batteries idle. [Joint electrical tests](electrical/comparison.csv)
- **2091 and 2048** looked inexpensive alone. At 150 MW each together in the static ten-site price test their weighted prices rose to $21.91 and $21.53/MWh. I kept only 75 MW at 2091 in the finalist. **1041** showed an even stronger size effect, so I kept it at 75 MW. The [315 transfers](moves.csv) compared 25 or 75 MW changes to the eight-site layout with 2,000 and 3,500 MW of additional demand in 16 ordinary hours and nine separate grid flexibility tests. A missing estimate means at least one static probe was infeasible. The transfers guided the search.

## Testing the sites together

The primary comparison applies the 1,500 MW team load limit and puts no private generation at our sites. All nine rival teams have storage capped at their own grid-dependent demand at each new site. The 28 development fields cover four examples each of historical, heavy-storage, low-price, hosting, dispersed, generation and optimized opponents. The additional 14 fresh fields have two per family. All use W3S1 carryover and joint battery dispatch over 120 periods. See the [simulation method](../../../notes/W3S2_method.md) for prior standings and the approximate allocation tie-break.

| Development layout | Battery MW | First / 28 | Full / 28 | Mean MW | Worst MW |
|---|---:|---:|---:|---:|---:|
| Geographic | 1,508 | 24 | 18 | 1,445.43 | 1,200.00 |
| Electrical | 1,508 | 23 | 16 | 1,470.26 | 1,335.28 |
| Economic | 1,508 | 16 | 7 | 1,424.07 | 1,237.52 |
| Combined nine sites with 7208 | 1,508 | 24 | 23 | 1,470.33 | 1,245.75 |
| Previous ten sites with targeted storage | 1,495 | 24 | 21 | 1,479.35 | 1,283.43 |
| Eight sites with 250 MW at 7150 | 1,495 | 24 | 24 | 1,479.90 | 1,250.00 |
| Eight sites with 100 MW at 7150 | 1,495 | 26 | 21 | 1,495.97 | 1,468.05 |
| **Nine sites with 75 MW at 2091** | **1,495** | **26** | **27** | **1,499.83** | **1,495.34** |

The geographic layout won once more than the electrical layout. On all 14 common full awards the electrical layout was cheaper, saving an average of $101.74M on the modeled ten-year bill. The two refined layouts used these 28 cases in their design. [Development results](development_summary.csv) · [Paired comparisons](development_pairs.csv)

### Fresh comparison at identical storage budgets

| Layout | First / 14 | Full / 14 | Mean MW | Worst MW | Mean ten-year score |
|---|---:|---:|---:|---:|---:|
| Previous ten | 11 | 12 | 1,494.17 | 1,425.12 | $50.658B |
| Eight with 250 MW at 7150 | 11 | 10 | 1,490.87 | 1,402.91 | $50.547B |
| Eight with 100 MW at 7150 | 11 | 11 | 1,497.42 | 1,465.73 | $50.765B |
| **Nine with 2091** | **12** | **12** | **1,499.32** | **1,491.40** | **$50.841B** |

A win is outright cumulative first assuming zero lead over the closest rival with other gaps modeled. A fourth-place or worse finish costs two wins by the chosen rule. None of the four had a severe loss in the 14 fresh cases. Setting all prior scores equal also gives the nine-site version 12 wins. The fresh advantage over the prior ten sites is one win, so confidence in that difference is limited. Its electricity bill was lower in 9 of 11 common full awards and saved $10.99M on average across those 11. [Fresh cases](fresh_cases.csv) · [Paired bills](fresh_pairs.csv)

Across the 42 mixed fields, including development, this version won 38 times with 39 full awards. The earlier ten-site version won 35 with 33 full awards. Only 1041 took any cuts in the new design. Its three cuts totaled 14.15 MW over the 42 scenarios. [By-site bills and cuts](pooled_sites.csv)

### Where the plan can lose service

In [seven separate stress tests](equal_summary.csv) each rival installed one MW of battery per MW of gross load at every site. Generators stayed in place. The nine-site layout won all seven, received a full award twice and averaged 1,487.24 MW. The minimum was 1,460.24 MW. The prior ten-site layout also won seven and received three full awards. This exposure matters if every rival chooses full batteries.

In the 42 mixed fields, other teams requested grid demand directly at 7079 in 22 cases and at 1047 in 32. They never did so at the other seven selected buses. To address that gap, I tested [two further rival backgrounds](target_cases.csv), one historical and one price-oriented. For each I tested a control, a replacement nearest rival copying all nine sites at 100% battery coverage, and nine replacements concentrating that rival’s full 1,500 MW on one of our sites with storage equal to load. These scenarios reuse backgrounds and have no probability interpretation.

- At **1041** the concentrated rival displaced our entire 75 MW block in both backgrounds. Our resulting ranks were first and second. A copy across all nine sites cut 42.37 and 34.59 MW at 1041.
- At **7079** and **7150** a concentrated rival left all our sites fully served in both backgrounds. The strongest remaining single-bus shock lost 0.52 MW. These two backgrounds cannot establish general immunity to crowding.

## Recommended candidate

| Area | Bus | Load MW | Battery MW | Effective $/MWh |
|---|---:|---:|---:|---:|
| Coast | 7079 | 500 | 505 | 20.25 |
| Far West | 1047 | 200 | 202 | 20.08 |
| Coast | 7390 | 200 | 202 | 20.06 |
| Coast | 7077 | 125 | 126.25 | 20.25 |
| East | 8159 | 125 | 126.25 | 20.37 |
| Coast | 7150 | 100 | 101 | 19.96 |
| South Central | 6076 | 100 | 101 | 20.53 |
| Far West | 1041 | 75 | 55.75 | 11.57 |
| North | 2091 | 75 | 75.75 | 19.52 |
| **Total** | **9 sites** | **1,500** | **1,495** | |

Effective prices include charging and use the 39 mixed full awards. Each battery has four hours of energy, totaling 5,980 MWh. The earlier targeted policy gives eight sites 101% coverage and reserves the remainder for 1041. The rival cap applies to opponents. The plan deliberately retains 925 MW in Coast and 500 MW on a single bus. A different rival mix could make that exposure costly. This CSV is a separate candidate. The submission directory is unchanged.

## Verification and reproduction

Each of 400 evaluations passed the [hourly settlement checks](../../../analysis/week3/w3s2_review.py) for 120 hours. These verify input hashes, adjusted awards, line and storage feasibility, daily cycling, scores and bills. The largest bill difference from rounded hourly records was under $0.09. On numerical failures I repeated the tie-break with different conditioning or recentered its quadratic terms while keeping the same tolerance. No case was discarded. These checks validate the local implementation, which cannot certify the instructor's eventual outcome.

From the team root, use the existing W3S1 reconstruction, prepared grid and siting files. The following scripts generate and check the inputs.

```sh
PYTHONPATH=ercot-connection-game .venv/bin/python analysis/week3/w3s2_div_electrical.py
.venv/bin/python analysis/week3/w3s2_div_economic.py
.venv/bin/python analysis/week3/w3s2_diversify.py
PYTHONPATH=ercot-connection-game .venv/bin/python analysis/week3/w3s2_div_moves.py
PYTHONPATH=ercot-connection-game .venv/bin/python analysis/week3/w3s2_div_electrical.py runs/w3s2/diversity/{initial,single_screens,blended,refined}.json
```

The [campaign](../../../analysis/week3/w3s2_campaign.py) consumes the following matched inputs in this directory. It reuses verified inputs when available. The two panels of fourteen are disjoint. The development summary includes the two follow-up layouts on their union. The fresh panel and the 100% stress panel are separate new fields.

| Output | Bids | Fields |
|---|---|---|
| ref | initial | panel |
| screen | single_screens | panel |
| mix | blended | panel |
| control | pair | check |
| extend | extend | check |
| repair | refined | both |
| fresh_run | checks | fresh |
| equal_run | checks | equal |
| direct | lead | shocks |
| direct_more | lead | shocks_more |

For example, to rerun the 100% stress group and rebuild the finished reports with all groups present, use the commands below. The [retry](../../../analysis/week3/w3s2_retry.py) and [recentered solver](../../../analysis/week3/w3s2_one_centered.py) are available for unresolved cases. The report checks all records and stops on any unresolved case.

```sh
.venv/bin/python analysis/week3/w3s2_campaign.py diversity/equal_run --bids runs/w3s2/diversity/checks.json --fields runs/w3s2/diversity/equal.json --verify-raw --workers 3
.venv/bin/python analysis/week3/w3s2_div_report.py
.venv/bin/python analysis/week3/w3s2_div_view.py north_1495
```
