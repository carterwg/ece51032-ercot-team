# Team 7 ERCOT Connection Game: Strategy, Evidence, and Lessons

**Draft for the final project report**  
**Scope:** Week 1 practice and Week 2 submissions. Week 3 is omitted at the team's request.

> **Evidence labels.** “Observed” refers to the submitted CSV or instructor/class results. “Conditional” refers to evaluator runs with modeled rival plans or reconstructed carryover. “Team-reported” identifies facts supplied by the team where the original private feedback or upload artifact is not in this archive.

## Executive summary

Our strategy evolved from a resource-backed practice plan to a grid-only Week 2 Submission 1, then to a large battery-backed Submission 2. The choices were not a single uninterrupted experiment: the Week 1 practice round used a 500 MW cap, while the professor's updated Week 2/3 release allowed 1,500 MW per team per submission. Raw scores across those releases are therefore not directly comparable.

The actual Week 1 file placed a 500 MW site at bus 6141 with a 97 MW generator and a 99 MW / 396 MWh battery. Instructor feedback recorded rank 3 of 9, a $17.930B score, and full 500 MW allocation. For Week 2 Submission 1, the uploaded CSV placed five 300 MW grid-only sites at buses 2011, 5015, 5179, 5358, and 8155. Team-reported professor feedback was rank 1 of 10, tied with five teams, $54.790B, and full 1,500 MW service. For Submission 2, the team reports submitting a new 1,500 MW site at bus 6161 with a 1,500 MW / 6,000 MWh battery and no generator. The saved analysis explains why that plan was attractive under modeled stress cases, but Team 7's private Submission 2 allocation and score breakdown have not been supplied here.

Hosting-capacity screening identified constraints, practice results shifted our risk posture, and scenario tests compared locations and resources. Team 7's private S2 feedback is needed to establish whether storage improved the realized result.

## 1. Game objective, rules, and evidence boundaries

Each submission requests connection capacity at specified buses and may attach generation and storage. The evaluator jointly dispatches the grid and allocates requests when the full set does not fit. Week 2 does not charge for grid energy; site, generator, and storage costs still matter. The updated Week 2/3 release caps total connection capacity at 1,500 MW per team per submission. Its revision-2 scenario makes all generators available and scales branch ratings to 90%. It allows generator capacity up to site connection capacity and applies the four-hour storage relationship. A 1,500 MW battery therefore means 1,500 MW of storage power and, under that duration rule, 6,000 MWh of energy; it is distinct from the 1,500 MW connection request.

The team's archived 500 MW configuration and the separate 1,500 MW Week 2/3 workspace must not be mixed. This report uses the 500 MW team configuration for Week 1 and its practice experiments, and the verified 1,500 MW release for Week 2 work. Older project notes that state a 1,000 MW cap are stale for the updated Week 2/3 release. The release manifest and snapshots are in the [separate Week 2/3 workspace](../../../ercot-week2-1500mw/manifest.json).

Evidence also has different strengths. Team 7's uploaded Week 2 S1 file is now available and was checked against the saved five-site analysis candidate: site buses, connection capacities, and zero-resource settings match; only the `team_id` string differs (`team07` in the upload and `our-team` in the analysis candidate). Its SHA-256 is `7abeb4c591b5e1cd83faf8ed133388b29b0c705602712157cf3911b3c63bc7c2`. The professor's private Week 2 feedback was summarized by the team, but Team 7's exact Submission 2 score, site allocation factors, and score components are not included. Those should be inserted from the private feedback before presenting a Team 7-specific S2 result.

## 2. Hosting-capacity analysis and scenario method

The early analysis screened standalone hosting capacity and overlapping branch impacts. In the 500 MW practice analysis, period 109 had about 3,024.6 MW of arithmetic generation headroom. Multiple buses shared this reserve, and simultaneous loads could bind new transmission constraints. A high one-bus hosting value is not an additive portfolio guarantee.

Matched evaluator cases tested site location, connection size, rival concentration, battery power, generator capacity, and storage duration. The Week 1 competition sweep evaluated 67 candidates solo and against seven copied plans; a follow-up completed 72 more runs. These are controlled simulations, not reconstructions of the class roster. They showed that assets can protect service under congestion, but their capital can lower score when service does not improve. A 200 MW / 800 MWh battery at 6141 achieved full service in one copy-plan case; that result depends on the modeled rivals and is not a forecast.

Week 2 analysis used the updated release and compared bus layouts under modeled rival placements. A three-site battery portfolio and a single site at 6161 were tested over 186 scenarios. The study reconstructed S1 carryover and retained storage from aggregate totals; it had no actual rival CSVs or hourly class-wide S1 dispatch trace. Its results support conditional comparison, not a claim about what caused the class allocation.

## 3. Week 1 practice: resource-backed risk protection

**Observed submission.** The archived [W1S1 CSV](../../submissions/week1/team07_week1_sub1.csv) requested 500 MW at bus 6141, with 97 MW of generator capacity and 99 MW / 396 MWh of storage. Instructor feedback recorded 500/500 MW allocated, rank 3/9, and $17.930B. This was a resource-backed plan: the team accepted equipment capital cost in exchange for a possible hedge against congestion and loss of service.

The rationale is partly reconstructed from the plan and later analysis because a complete decision log is absent. It is fair to call this conservative relative to a grid-only bid, but not to claim the equipment caused the full allocation or rank.

Subsequent experiments improved the decision process. Solo plans all received full service, so added equipment reduced score without increasing allocation. In copy-opponent runs, resources sometimes protected service, depending on site and rival assumptions. Equipment may be worth its cost when it prevents a cut; the experiments establish neither a universal battery size nor a guaranteed outcome.

## 4. Week 2 Submission 1: a grid-only, five-site request

**Observed submission.** The [W2S1 CSV supplied by the team](<C:/Users/RZ1M4L/Downloads/team07_week2_sub1.csv>) contains five new 300 MW sites at 2011, 5015, 5179, 5358, and 8155. Each site has zero generator and zero storage. The 1,500 MW total is connection capacity, not battery or generator nameplate. The same buses and resource choices appear in the frozen five-site analysis plan, with only the analysis team's label differing from the uploaded `team07` identifier.

**Observed class feedback, as supplied by the team.** The requests did not fit the grid, and the allocator awarded about 12.66 GW of 15 GW requested (84.4%). Team 7 was reported to have received all 1,500 MW and scored $54.790B, placing first of ten and tied with five other teams. The score breakdown supplied for S1 was $92.290B IT value, -$37.500B site cost, and $0 Week 2 grid-energy cost. The score increase over W1 must not be interpreted as a strategy improvement by itself: capacity tripled and the release changed.

The five-site analysis stressed joint placement rather than treating individual hosting-capacity ranks as guarantees. Its modeled scenarios asked whether different siting patterns would reduce service. The actual file demonstrates a riskier W2 posture than W1: use the full connection budget without local resources. The observed full allocation confirms the result, but absent rival bids and hourly branch flows we cannot attribute it to a particular bus or prove diversification caused it.

## 5. Week 2 Submission 2: add storage at bus 6161

The team reports that W2S2 added one new site at bus 6161, requesting 1,500 MW of connection capacity, with zero generator, 1,500 MW battery power, and 6,000 MWh of battery energy. This is a new-site S2 plan; it does not repeat the five S1 sites. Its total connection request remains 1,500 MW. Storage power and energy are separate quantities, and the battery's four-hour duration is consistent with the release.

The scenario study helps explain the choice of 6161. Across 186 modeled rival fields, its one-site candidate received the full 1,500 MW in all 186 and finished first 141 times (average rank 1.29). The three-site battery plan received full awards in 169, finished first 138 times, and averaged rank 1.48. Using a 0.001 MW tolerance, 6161 had a higher paired award in 17 cases and no lower awards. Both designs had the same total connection and storage nameplate; the comparison changed the site split and locations. The results use inferred retained S1 assets and hypothetical rivals, not the class outcome.

The actual class-level information now available is broader: class submissions did not fit; 12.66 GW (84.4%) was allocated. Submission 2 scores ranged from $7.467B to $53.215B, and Week 2 totals ranged from $62.073B to $107.480B. Team 7's private S2 alpha values, score components, and Week 2 total were not provided in this review. Therefore, this report does not claim that Team 7 received full S2 allocation or that the battery raised its realized score. The private feedback is the required evidence for that conclusion.

The public [W2S1 aggregate bus summary](../week2/public_results/new_installations_by_bus_w2s1.csv) can show where class-level load was reported, but it does not give ownership, site-level awards, branch-loading before and after, or hourly net withdrawal. For that reason, the figures below pair an explicitly aggregate bus chart with a separate conditional scenario comparison. No actual before/after branch-loading plot is presented.

![Reported aggregate Week 2 S1 load by bus, with Team 7 site locations highlighted](./w2s1_aggregate_bus_load.svg)

![Conditional W2S2 award and rank comparison for the 6161 and three-site candidates](./w2s2_conditional_scenario_comparison.svg)

## 6. Lessons and limitations

1. **Risk posture changed.** W1 used local resources as a hedge; W2S1 used grid-only sites; W2S2 reintroduced storage after scenario analysis. This progression does not prove later choices were universally superior.
2. **Measure allocation as well as score.** Team 7's private W2S2 allocation factors and score components are needed to determine whether storage paid off.
3. **Hosting capacity is not a portfolio guarantee.** Joint dispatch, corridors, rivals, carryover, and allocation all matter.
4. **Keep synthetic evidence conditional.** The separate project's S1 reconstruction and S2 base are synthetic, and its 15-case sweep completed only six evaluations. Neither is an actual class result.
5. **Keep units distinct.** Connection is requested site load; generator capacity is nameplate; battery power is MW; energy is MWh; served load and net withdrawal are dispatch outcomes. The 1,500 MW battery is not extra connection capacity.

Week 3 has no verified plan or results in the reviewed materials and is intentionally outside this draft, per the team's direction. Before presenting, add Team 7's private W2S2 allocation factors, score components, and total from the feedback. Until then, the defensible conclusion is that Team 7's W2S1 was fully served in the observed result, while the W2S2 plan was selected with strong but conditional support from modeled scenarios; its actual team-specific effect remains to be confirmed.

## Q&A preparation

- **Was the 1,500 MW battery additional connection capacity?** No. The S2 plan requested 1,500 MW connection, with 1,500 MW battery power and 6,000 MWh energy; generator capacity was zero.
- **Did storage improve Team 7's actual S2 allocation or score?** The private allocation factors and score components are needed; class-wide ranges do not answer that.
- **Why choose bus 6161?** The saved conditional comparison returned 186/186 full awards and average rank 1.29 across modeled fields. This is not a class-outcome guarantee.
- **Can we show actual branch loading before and after the other teams' installations?** Not from the aggregate bus CSV. It contains neither hourly dispatch nor branch-flow changes.
- **Why did the resource mix change after W1?** The actual plans show a change in posture; the causal value of each resource must be judged from matched experiments and private feedback, not rank alone.

## Sources and reproducibility

- Team repository state and strategy caveats: [CLOUD_HANDOFF.md](../../CLOUD_HANDOFF.md), [post-W1S1 findings](../../notes/week1/saket_findings_after_w1s1_results.md), and [official evaluation notes](../../notes/general/OFFICIAL_EVALUATION.md).
- W1 evidence: [actual W1S1 CSV](../../submissions/week1/team07_week1_sub1.csv), [competition sweep report](../week1/week1_competition_sweep_report.md), and [follow-up sweep report](../week1/week1_followup_sweep_report.md).
- W2S1/W2S2 methods and outputs: [Week 2 findings](../../notes/week2/Saket_Week_2_S1_Findings_1.5GW.md), [W2S2 scenario report](../week2/results/submission2/README.md), and [final S2 findings](../../notes/week2/Saket_Week_2_Submission_2_Findings.md).
- The figures are generated from saved sources by [build_presentation_figures.py](./build_presentation_figures.py); input hashes and computed summaries are recorded in [figure_manifest.json](./figure_manifest.json). Reproduce from the team repository root with `python .\analysis\final_project_content_20261208\build_presentation_figures.py`. No new simulation was run.
