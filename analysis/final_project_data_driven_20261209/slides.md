# Seven-minute presentation framework

**Talk: 7:00 exactly. Q&A: separate 2:00.** Use concise labels and footnote evidence status on every visual: **Observed**, **conditional model**, or **not available**.

## Slide 1 — The strategy changed with the game (0:45)

- **Takeaway:** We moved from resource-backed service protection in practice to a grid-only W2 S1 plan, then added a large battery for W2 S2.
- **Key evidence:** W1: 500 MW at 6141, G97, B99/396; full allocation, rank 3/9, $17.930236B. W2 S1: 5×300 MW, no local resources; 1,500 MW allocated, tied top rank, $54.790B. W2 S2: user-confirmed 1,500 MW site and battery at 6161; actual score unavailable.
- **Visual:** Three-step timeline; distinguish W1 practice and separate 500/1,500 MW releases. Small plan/result table from [plan_inventory.csv](plan_inventory.csv).
- **Speaker bullets:** “W1 prioritized protecting full service. W2 S1 removed equipment and diversified the requested load. W2 S2 returned to storage after scenario testing.”
- **Transition:** “The bus screen informed where we looked—but it was not an award prediction.”

## Slide 2 — Hosting capacity is a screen, not an award (1:15)

- **Takeaway:** The limiting bus/hour changed by release and base system; high individual capacity does not imply joint feasibility.
- **Key evidence:** 500 MW top 10 cluster at ~3,024.604 MW, period 109. 1,500 MW top bus 3048: 10,015.460 MW; bus 6161 is rank 62 at 3,883.838 MW; bus 2011 is rank 90 at 2,383.350 MW and period 51.
- **Visual:** [hosting_capacity_top10.svg](hosting_capacity_top10.svg) plus callouts from [hosting_capacity_selected_buses.csv](hosting_capacity_selected_buses.csv).
- **Speaker bullets:** Define minimum as worst of 120 single-bus hourly screens. Explain the two snapshots are not an apples-to-apples cap-only experiment. Flag the 2011 period mismatch between the full-grid and 101-bus sources.
- **Transition:** “That screening context helps explain why W1 bought local resources.”

## Slide 3 — W1 protected admission, but did not isolate resource value (1:10)

- **Takeaway:** The resource-backed 500 MW practice plan achieved full service, while the later reconstruction suggests the protection may have cost score.
- **Key evidence:** Submitted 6141 plan: 500 MW connection, 97 MW generator, 99 MW / 396 MWh battery; observed rank 3/9 and score $17.930236B. A reconstructed rival field found a 1 MW generator/no-storage alternative scored higher, but that is conditional.
- **Visual:** Compact asset stack plus total-only W1 score bar from [score_waterfalls.svg](score_waterfalls.svg); side note “practice; not final grade.”
- **Speaker bullets:** “The plan achieved its service target. The reconstruction suggests we optimized a hard admission threshold more than expected score; inferred rivals mean we cannot call the counterfactual what-if result actual.”
- **Transition:** “For the scored W2 S1, we removed generation and storage.”

## Slide 4 — W2 S1: full Team 7 award amid class curtailment (1:15)

- **Takeaway:** Team 7 received its full request, even though the class did not.
- **Key evidence:** Team 7: 1,500/1,500 MW, five 300 MW sites, no generator/storage; $54.790B; tied rank 1/10 with five teams. Class: 12.66/15 GW allocated (84.4%). Score: +$92.290B IT value − $37.500B site cost; grid-energy charge $0.
- **Visual:** [score_waterfalls.svg](score_waterfalls.svg) and [constraint_evidence.svg](constraint_evidence.svg).
- **Speaker bullets:** “The 18.114 GW system headroom number is an aggregate pre-request figure, not deliverable capacity at every bus. Generator location and transmission paths matter; no actual unit dispatch or binding line was supplied.”
- **Transition:** “The S2 battery decision was informed by modeled competition, not by a known private score.”

## Slide 5 — W2 S2: why test a battery at 6161? (1:25)

- **Takeaway:** The single-site battery plan performed robustly in the saved synthetic scenario set, but the actual Team 7 result remains unknown.
- **Key evidence:** User confirms 1,500 MW connection + 1,500 MW battery at 6161; matching candidate says 6,000 MWh. 6161 is rank 62 / 3,883.838 MW in the 1,500 MW one-bus screen. Conditional results: 186/186 full awards, average rank 1.29; 3×500 candidate 169/186, average 1.48.
- **Visual:** “Request MW / battery power MW / energy MWh” labeled card and conditional comparison bars. Show no actual S2 score bar.
- **Speaker bullets:** “This is a new S2 site; S1 carryover is already in the base and is not requested again. Battery power is not extra connection capacity. Scenario outcomes assumed synthetic rivals, not actual submissions. We need the private S2 feedback and exact uploaded CSV to complete this result.”
- **Transition:** “So our defensible conclusion is about the decision process, not a claimed S2 win.”

## Slide 6 — What we can defend (1:10)

- **Takeaway:** Screens and scenario tests helped compare risk; only the feedback and submitted CSVs establish actual outcomes.
- **Key evidence:** W1 practice result; W2 S1 observed full Team 7 award / tied top score; W2 S2 actual score and rank unavailable; 2011 source mismatch; no observed class branch-flow data.
- **Visual:** Three-column “Observed / Conditional / Missing” evidence ledger.
- **Speaker bullets:** “We shifted risk as the release and competition changed. We should not infer private plans from bus totals or claim modeled rival behavior as class fact. Week 3 is outside this report.”
- **Close:** “The strongest lesson is to optimize the plan against the actual rules while keeping connection, generation, storage power, and energy separate.”

**Timing check:** 0:45 + 1:15 + 1:10 + 1:15 + 1:25 + 1:10 = **7:00**.

## Q&A preparation (separate 2:00)

1. **Why did you add a battery in S2?** Existing synthetic scenario tests showed more robust awards for the 6161 battery candidate than the tested 3×500 battery candidate. These are conditional, not actual results.
2. **Does “1,500 MW battery” mean 1,500 MW of site connection?** No. The user-described S2 plan has 1,500 MW connection and 1,500 MW battery power; the saved candidate separately specifies 6,000 MWh energy.
3. **Why bus 6161 if it is not top 10?** It screened at 3,883.838 MW in the full 1,500 MW single-bus run and ranked 62nd; scenario comparison favored it under tested synthetic rival assumptions. Hosting rank is not a joint allocation guarantee.
4. **How did the class allocate only 84.4% despite generation headroom?** Aggregate headroom does not capture transmission deliverability or allocation interactions. No actual branch-flow attribution is available.
5. **What was the Team 7 S2 score?** Not available in this evidence package. Do not quote the class score range as Team 7's result.
