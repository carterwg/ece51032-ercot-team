---
title: "Choosing Bids Under Rival and Grid Uncertainty"
subtitle: "Team 07 strategy report for Weeks 1 and 2"
---

## 1. The decision rule

My priority was to secure the full connection award across the rival situations we could reasonably test. In Week 1 that meant 500 MW. In Week 2 it meant 1,500 MW. The submitted CSV specified a request, and the class-wide allocation determined what we actually received. A shortfall reduced the capacity on which we earned ten years of IT value, even if the constraint responsible for the cut appeared in only a few representative hours. I therefore looked at the bottom of the award distribution before comparing scores.

This was a **scenario-based decision under uncertainty**. I did not assign probabilities to rival bids or choose the plan with the highest expected score. Teams could concentrate load at high-ranking buses, distribute it across corridors, add generation or storage, or copy layouts suggested by the same screens. We had enough information to test these behaviors and too little to estimate how often each would occur. I used the worst award and the number of full awards within the tested set as decision evidence. Once plans had credible full-award records, equipment spending, score rank, and performance in targeted stress cases helped distinguish them.

The game’s allocation objective shaped the search. The evaluator maximized the class-wide sum of awarded grid requests, expressed as the site allocation factor multiplied by requested connection capacity minus on-site generation. A well-sited rival could improve the class objective enough to displace our load, even if we had passed a standalone screen. We used standalone hosting capacity and electrical sensitivity to find candidates, then used joint evaluation to see what the bids could earn in a ten-team field.

| Round | Submitted bid | Official outcome |
|:---|:---|:---|
| **W1S1 · Practice** | 500 MW at 6141, with 97 MW generation and 99 MW / 396 MWh storage | 500 MW, $17.930B, third of nine |
| **W1S2 · Practice** | 500 MW at 5131, with 500 MW generation | 500 MW, $17.023B, tied for first with seven rivals |
| **W2S1 · Scored** | Five 300 MW grid-only sites at 2011, 5015, 5179, 5358, and 8155 | 1,500 MW, $54.790B |
| **W2S2 · Scored** | 1,500 MW at 6161, with 1,500 MW / 6,000 MWh storage | 1,500 MW, $52.690B, tied for second with two rivals |

Week 1 served as practice. The two Week 2 bids produced a **$107.480B game score through Week 2**, tied for first with two other teams. [Submission archive and official results](../../submission_archive/README.md)

\newpage

## 2. Week 1 tested two ways of protecting the award

### Submission 1 used a generator and a battery at one site

We screened 500 MW plans before knowing how the other teams would distribute their requests. The early work showed that a battery could bridge a brief binding interval and preserve the firm award, while local generation reduced the amount of grid capacity the site needed in the first place. The two resources addressed different parts of the problem. The battery could move load across hours, subject to its power limit and stored energy. The generator reduced dependence on the grid when the site could use its output.

At bus 6141 we refined both equipment sizes around candidate plans that passed the tougher fields. The submitted 97 MW generator and 99 MW battery passed the admission test in all 36 modeled fields at the 499.9 MW threshold. It received the full 500 MW in the official result. The result validated the award decision for the realized field, while the third-place finish exposed the cost of the protection.

The retrospective showed why. The 36 tests generally used homogeneous rival plans within each field. The public bus totals supported a heterogeneous reconstruction that included a 25-site rival and a 100-site rival. When we changed only our bid in that reconstructed field and reran allocation, 1 MW of local generation with zero storage earned **499.742 MW** and about **$18.252B**, roughly **$322M** above the modeled score of our submitted equipment. That alternative would have missed the original 499.9 MW admission threshold. This was the first clear example of a strict award cutoff favoring equipment that proved expensive in the realized field. [W1S1 sizing audit and counterfactuals](../week1/saket_findings_after_w1s1_results.md)

### Submission 2 used full local generation

The second practice round began with previously awarded load already on the grid. In a conditional replay where rivals repeated their earlier layouts, the carried grid was so tight that repeating our W1S1 asset mix received essentially zero new award. Full local generation changed the exposed quantity from a positive grid request to zero. The single fully backed site at 5131 earned 500 MW in both the repeat-rival and full-backup comparisons. Those comparisons supported the equipment choice. Several other fully backed layouts also served 500 MW.

Our actual 5131 submission earned the full 500 MW and tied seven rivals at $17.023B. The map showed 1,000 MW of new award at 5131, including our 500 MW, and 25 new 20 MW blocks on the same buses as the inferred W1S1 winner. A shift toward fully backed load was consistent with the large tie and the bus patterns, although the map could not identify each rival’s generation or storage. [W1S2 feedback and reconstruction](../week1/post_week_one_submission_two_analysis.md)

\newpage

## 3. Week 2 Submission 1 made siting do the work

The higher cap gave us room to divide the request into several substantial sites. With a fresh weekly grid and no grid-energy charge, a fully served grid-only plan preserved the most value from a given amount of IT load. The problem was finding a layout that kept the whole award when rivals picked competing locations. A high standalone hosting value could help select a candidate. Five high standalone values could still share the same limiting branches.

We screened the 2,000-bus network for 300 MW sites and used power-transfer distribution factors to compare how withdrawals affected previously limiting branches. We retained representatives across different electrical groups and tested them against stressed network conditions. A binary selection model generated starting portfolios of five buses. This search made the number of layouts manageable. The subsequent joint evaluations decided how much load each layout actually received.

The scenarios included high-ranked single-site rivals, five-site rivals, mixed site counts, direct overlaps, several rivals on a shared corridor, and rivals copying a shortlisted layout. Battery variants isolated what changed when rivals could shift their grid withdrawals. The first layouts often looked good in balanced cases. One archived five-site control passed all 13 initial fields, then dropped to **1,445.08 MW** when a rival targeted bus 7209. Similar challenges around 1047, 3041, 3058, and 6254 gave us specific weak points to test after each swap. A substitution had to hold up against the earlier cases as well as the one it was designed to fix.

The final five buses were **2011, 5015, 5179, 5358, and 8155**. The layout retained 2011 and 5015 from the opening trial and drew the remaining sites from a wider screened pool. It earned all **1,500 MW in 49 qualifying scenarios, three held-out scenarios, and three diagnostics**. The holdouts were run after freezing the bid. That mattered because repeated redesign against the same cases could make a layout look stronger than it was. The verified plan also cleared the 1,490 MW acceptance threshold in all holdouts and reached the 1,500 MW ceiling in each one.

The submitted sites used zero generation and zero storage. The tests gave us enough evidence to rely on electrical diversification for this round, with no equipment cost to offset the IT value. The official result awarded all five 300 MW sites and recorded a **$54.790B** score. That outcome put the week’s full-award strategy on a strong financial footing before the much tighter second submission. [Five-bus selection and holdout tests](../week2/Saket_Week_2_S1_Findings_1.5GW.md#verified-five-site-layout) · [Official W2S1 result](../../submission_archive/week_2_submission_1/result.md)

\newpage

## 4. Week 2 Submission 2 changed the value of splitting

The revised carryover data recorded **12,750 MW of grid-dependent load** from Submission 1, after 2,250 MW of local generation offset 15,000 MW of awarded load. Submission 1 assets stayed connected and its batteries were dispatched with the new batteries. Only new sites could be cut. Under the updated rules, new local generators ran at their full awarded output in every hour and incurred fuel cost in every hour. The second decision therefore had a tighter starting grid and a different cost tradeoff for local generation.

I began with one **1,500 MW site** and tried it with and without storage. A large site could receive its full award in a balanced field. When rivals spread across different corridors, one site could make our entire bid depend on a tighter part of the network. At bus 5360, for example, a corridor-spread field awarded us **1,199.07 MW**, both without storage and with a 300 MW battery.

The small-battery experiment showed how sensitive the allocation could be near a binding constraint. In a matched Week 2 Submission 1 test at 5033, a **1 MW / 4 MWh battery** increased our award from **780.63 to 1,498.68 MW**, while total class service rose by about 1 MW. That was a change in how the class award was distributed. We tried carrying the idea into Submission 2 with 15 sites and a 1 MW battery at each. That earlier trial still had large cuts in some rival storage and hybrid fields.

We then compared split layouts with the **same total equipment**. Each requested 1,500 MW and carried 1,500 MW / 6,000 MWh of storage. Only the site sizes and locations changed. In one test, 1,500 MW hybrid rivals at 6197 and 6333 both received their full requests while our fifteen smaller sites received **1,427.27 MW**. This was the pattern that led me to reconsider site size. A 100 MW block gave the evaluator only 100 MW to serve at a favorable location. Fewer, larger blocks could benefit more from a good corridor while preserving some diversification.

| Layout | Full awards in initial 54 | Full awards in expanded 100 |
|:---|---:|---:|
| 15 × 100 MW | 48 | 87 |
| 5 × 300 MW | 52 | 99 |
| 3 × 500 MW | 54 | 100 |

The **three-site plan at 2011, 5015, and 5179** initially led on admission. It recovered the full award in the Submission 1 hotspot case that had cut the five-site plan to 1,241.50 MW. The improvement across site sizes made three sites a credible finalist. It also gave us a clear next test: challenge the larger sites with rivals equipped to offer equally attractive blocks. [Split layouts, matched tests, and revised rules](../week2/Saket_Week_2_Submission_2_Findings.md)

\newpage

## 5. The stress tests led back to one site

We built 32 targeted tests for the three-site plan. They varied where fully battery-backed rivals appeared, including direct overlaps, neighbors of our buses, and copies of our own bid. The unchanged background controls still gave us 1,500 MW. In the targeted fields, **17 of 32** outcomes fell short. One fully battery-backed 1,500 MW rival at **2127**, an electrical neighbor of 2011, cut our award to **829.20 MW**. The three own-site awards were 500 MW at 2011, zero at 5015, and 329.20 MW at 5179. A rival did not need to bid at the same bus to expose the three-site layout.

The decisive pattern came from changing rival equipment while holding the background fixed. At 2011, one grid-only rival or a rival with 750 MW of battery power left our full award intact. A rival there with **1,500 MW of battery power** cut us to **993.12 MW**. Moving that fully backed rival to 6197 or 8155 restored our full award. The results made location and battery coverage more informative than the number of sites alone. A forced-full replay of the 2127 case also showed that serving our full request was physically possible. It lowered the class-wide objective by about **0.845 MW**, enough for the actual allocation to prefer another combination.

That pattern led me back to a single site, this time with **1,500 MW of battery power and 6,000 MWh of energy**. Power equal to the site's demand let it offset up to its own full load when the grid needed relief and the battery had energy. The charging requirement and network constraints still mattered. I tested the configuration at ten buses against six common cases. Only **6161 and 6197** held the full award in all six. Both passed a 12-case comparison, with seven first-place finishes at 6161 and six at 6197.

Across the original saved **186** cases, 6161 received **186 full awards** and ranked first **141 times**. The equivalent 6197 bid received **184 full awards** and also ranked first 141 times. Both 6197 cuts came when three rivals placed large hybrid bids on that bus. The three-site plan, tested on the same 186, had **169 full awards**. That was the strongest evidence for choosing the single site at 6161.

The broader **348-case** comparison also showed where that choice could fail. Bus 6161 had **338 full awards**, compared with **341** at 6197. Its lowest award was **822.24 MW** in a corridor-biased randomized field. Those cases showed that the original full-award record depended on the rival set. I submitted **6161 with zero local generation**. The decision reflected the original common-case evidence and the risk of direct hybrid crowding at 6197. [Single-site comparison and shortfall cases](../week2/Saket_Week_2_Submission_2_Findings.md#single-site-rerun-with-a-1500-mw-battery)

\newpage

## 6. What the official results confirmed

The official award at 6161 was **1,500 MW**, with allocation factor 1.0000. The score was **$52.690B**, tied for second with two other teams. The battery cost **$2.100B** in ten-year scoring. A rival awarded all 1,500 MW with zero generation and **1,125 MW of four-hour storage** would score **$53.214861B**, which rounds to the published winning score of **$53.215B**. The equipment-cost difference from our bid would be **$525M**. This is a score-equivalent explanation. The official bus data contradicted our early guess of fifteen 100 MW sites with 75 MW batteries at each bus and left multiple possible configurations for the winning team.

Our tests captured the mechanism by which we could lose after receiving the full award. In the added randomized fields, **24 cases** produced the published winning score at its displayed precision. In one of those, `R014_anywhere`, we also finished second with the full award, and the simulated last-place score was within **$6M** of the official low. Its median score was **$4.846B below** the actual median and it produced no tie for second. A different field reproduced the three-way tie at the same score precision, but its winner scored about **$731M** above the actual winner.

The official file also exposed a network-level miss. It recorded **8,957.225 MW** of new grid-dependent load before battery dispatch. The largest modeled value was **8,665.1 MW**, about **292 MW less**, across all 348 cases. The test nearest the official gross class award was within about 0.3 MW, yet it needed roughly **2,286 MW more local generation**. Matching gross load was possible while getting the class's equipment choices and reliance on the grid substantially wrong. [Post-submission test audit](../week2/post_week_two_submission_two_analysis.md) · [Official results and updated rival hypotheses](../../submission_archive/week_2_submission_2)

Across the four decisions, the approach secured every requested MW in the realized results. The practice rounds showed how much it could cost to insure a few marginal MW and how dramatically carryover could change a bid. Week 2 Submission 1 showed the value of electrical diversification when a portfolio could preserve the full award without equipment. Week 2 Submission 2 showed that the size and flexibility of each block mattered as much as the spread of the sites. The common thread was the search for a full award across plausible rival strategies. The remaining tradeoff was how much score to spend on protection against fields we could describe but could not assign a credible probability.
