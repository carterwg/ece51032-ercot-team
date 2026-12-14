# ERCOT connection-game strategy: data-driven report

**Scope:** Week 1 practice and Week 2 Submissions 1–2. Week 3 is excluded because no plan or result is available. Week 1 used the team's 500 MW release; Week 2 used the separate, verified 1,500 MW release. These results are not directly comparable as scores across release regimes.

## Executive findings

- **Week 1 (practice):** Team 7 requested 500 MW at bus 6141 with a 97 MW generator and a 99 MW / 396 MWh battery. Class feedback reports full allocation, rank 3/9, and $17.930236B. The resource-backed plan limited service risk, but it did not maximize score in the later reconstructed field; that conclusion is conditional, not a claim about what the team knew at submission time.
- **Week 2 S1:** Team 7 shifted to five new 300 MW grid-only sites at 2011, 5015, 5179, 5358, and 8155. Feedback reports all 1,500 MW allocated and $54.790B, tied for rank 1/10 with five teams. Its reported score is $92.290B IT value less $37.500B site cost; no Week 2 energy-purchase charge applied.
- **Week 2 S2:** The user confirms a new 1,500 MW connection at bus 6161 with a 1,500 MW battery. A saved matching candidate specifies 6,000 MWh energy; the uploaded S2 CSV was not located, so that quantity and the exact submitted file remain unverified. Team 7's private S2 score and rank are unavailable.
- **The hosting-capacity tables are screens, not awards.** They are one-bus-at-a-time, worst-period DCOPF results. They do not prove simultaneous multi-site capacity, class allocation, or a particular branch constraint.
- **No actual class branch-flow or Team 7 S2 score breakdown was found.** Branch examples and S2 award/rank studies below are explicitly conditional.

## Plan and result record

The full inventory, including retained conditional candidates, is in [plan_inventory.csv](plan_inventory.csv). Key submitted/reported plans:

| Week / submission | Status and configuration | Result evidence |
|---|---|---|
| W1 S1 (practice) | Submitted: 6141, 500 MW connection; 97 MW generator; 99 MW / 396 MWh battery | Observed feedback: full 500 MW; rank 3/9; $17.930236B |
| W2 S1 | Submitted: 2011 / 5015 / 5179 / 5358 / 8155, 300 MW each; no generation or storage | Observed feedback: 1,500 MW allocated; tied rank 1/10; $54.790B |
| W2 S2 | User-confirmed submission: 6161, 1,500 MW connection and 1,500 MW battery power; saved candidate specifies 6,000 MWh | Team 7 score/rank not provided; exact uploaded CSV not located |

W1 and W2 used different connection-capacity limits and release configurations. W1 is practice and is not part of the final score. Do not compare the absolute W1 score with W2 as if the rules were identical.

## Hosting capacity and selected buses

The ranked tables are available as [500 MW top 10](hosting_capacity_500mw_top10.csv), [1,500 MW top 10](hosting_capacity_1500mw_top10.csv), and [selected-bus comparison](hosting_capacity_selected_buses.csv); the paired visual is [hosting_capacity_top10.svg](hosting_capacity_top10.svg).

| Regime / source | Top-10 range and limiting hour | Selected-site examples outside top 10 |
|---|---|---|
| 500 MW team project; 2,000 buses | All top-10 minima are about 3,024.604 MW, period 109. The cap matches aggregate generation headroom in the system-reserve analysis; the all-bus output does not attribute a binding branch per bus. | W1 bus 6141: rank 33, 3,004.495 MW. W2 S1 buses: 2011 rank 87 (2,593.029), 5015 rank 47 (2,929.089), 5179 rank 50 (2,915.951), 5358 rank 21 (3,024.604), 8155 rank 23 (3,024.604). |
| 1,500 MW Week 2/3 source; recovered instructor 2,000-bus run | Top bus 3048: 10,015.460 MW; tenth bus 5018: 6,984.604 MW. All top ten minima occur in period 109. Per-bus line attribution is not available in the ranking output. | W2 S1 bus 2011: rank 90, 2,383.350 MW (period 51); 5015 rank 9 (6,999.734); 5179 rank 3 (9,563.701); 5358 rank 11 (6,882.450); 8155 rank 29 (5,781.600, period 34). W2 S2 bus 6161: rank 62, 3,883.838 MW. |

The 500 MW and 1,500 MW tables come from different release/system inputs; their capacities should not be read as a controlled before/after effect of the MW cap alone. “Minimum hosting capacity” means the lowest single-bus added load across 120 one-hour representative periods; the earliest period attaining that minimum is reported. The official 1,500 MW run recovered all 240,000 solve points as optimal. Its note specifies descending rank by unrounded capacity and numeric bus ID for exact ties.

**Source discrepancy:** the team's separate 101-bus 1,500 MW screen reports bus 2011's same 2,383.350 MW minimum at period 37; the recovered full-grid instructor output reports period 51. This report uses the full-grid recovered run for the main ranking and flags the subset discrepancy. Do not combine the two periods or claim the mismatch is resolved.

## Grid constraints and strategic relevance

The headline comparison is [constraint_evidence.svg](constraint_evidence.svg). The W1 standalone screen finds 3.025 GW remaining aggregate generation headroom at period 109, and the highest one-bus minimum capacities reach essentially the same ceiling. This supports a **system supply ceiling in that screen**, not a universal hosting limit or proof that every bus could accept that amount. W1's actual 6141 plan paired a full 500 MW request with local generation and storage; feedback confirms full service, but does not isolate how much either resource caused.

Under the 1,500 MW release, the team analysis reports 18.114 GW of aggregate generation headroom at period 109 before 15 GW of class requests (3.114 GW arithmetic residual if all requests were served). Yet the user-reported class outcome was 12.66 of 15 GW, or 84.4%, allocated. Aggregate generation headroom alone therefore does not explain the shortfall; network deliverability and allocation interactions matter. This is a reasoned system-level inference, not a measured attribution to a named line or to Team 7's sites.

A separate **conditional** line-siting study reports branch `b02389` (7077→7078), rated 198 MW, as a strong bottleneck in a modeled hub-heavy field at period 109. Other diagnostics identify `b01222`, `b01983`, and `b01796` in that same modeled context. These are not observed class flows and should be shown as examples of modeled corridor sensitivity only. The official hosting-capacity outputs do not provide line-specific binding attribution.

The S2 analysis documents a move from a three-site 500 MW/site candidate to a single 1,500 MW site at 6161. In its 186 **synthetic conditional** rival cases, the 6161 plan received a full award in 186/186 and averaged rank 1.29; the 3×500 candidate received full awards in 169/186 and averaged rank 1.48. The result supports why the one-site design was attractive under those tested assumptions, not a guarantee of actual class allocation. Synthetic rival plans were inferred and are not private rival submissions.

Under the Week 2 carryover rules, the S1 installations persist in the S2 base; S2 should list only the new site(s). The reported 6161 site is new, and the S1 sites should not be added again to its S2 request. The scenario study uses its own synthetic carryover reconstruction, not confirmed private rival plans.

The generation-headroom figures are system totals, not a location-aware deliverability result. Generator location and transmission paths matter to whether the available MW can reach a requested bus; the actual class results provided here do not include unit dispatch or branch-flow detail sufficient to attribute Team 7's allocation to a generator or named line.

## Score evidence and arithmetic

See [score_waterfall_data.csv](score_waterfall_data.csv) and [score_waterfalls.svg](score_waterfalls.svg).

- **W1 S1:** use a total-only bar: observed class score $17.930236B. A separate Team-7-only evaluator reference reports $17.930687B, and another local validation note gives $17.930580B under its own run. These are different scopes/runs, not the class result; no W1 component waterfall is inferred from them.
- **W2 S1:** the rounded instructor feedback reconciles: **+$92.290B IT value − $37.500B site cost = $54.790B score**. The submitted CSV has zero generator and storage, so their capital/operating terms are zero for this plan. Week 2 grid-energy purchase cost is $0; this does not mean site capital cost is zero.
- **W2 S2 and W2 total:** private Team 7 components and score were not supplied. No total is backfilled from the class-wide score range, and the Week 2 combined total remains unavailable.

## Evidence limits and presentation use

- The W2 S1 submission CSV was supplied by the user from Downloads and its hash is recorded in [provenance.json](provenance.json). It matches the five 300 MW, no-resource plan.
- The exact W2 S2 uploaded file is absent from the team repo and was not located in the shared Downloads path. The saved 6161 candidate matches the user's description but is not a substitute for the uploaded CSV.
- Public bus-level totals do not identify private site plans, site awards, or hourly net withdrawals. Only the supplied private feedback supports Team 7's reported outcomes.
- No new simulations were run. Existing scenario study outputs are used only with their stated synthetic assumptions.
- Use the supplied CSV tables/figures for slides; avoid maps because the evidence package does not establish a need for a geographic view. Keep the 7-minute presentation focused on the decision progression, selected-bus context, class result, and uncertainty.

## Sources

Primary source inventory, Git revisions, source hashes, evidence labels, and known worktree caveats are in [provenance.json](provenance.json). Key narratives include `CLOUD_HANDOFF.md`, `notes/week1/saket_findings_after_w1s1_results.md`, `notes/week2/Saket_Week_2_S1_Findings_1.5GW.md`, `notes/week2/Saket_Week_2_Submission_2_Findings.md`, and the instructor's recovered hosting-capacity methodology note. No source submissions, configs, or prior outputs were modified.
