# W3S2 strategy and test plan

> **Earlier W3S2 study.** Team 07 later submitted the [ten-site, 1,505 MW battery bid](../../submission_archive/week_3_submission_2). This note records the decisions and assumptions at this stage of testing.

**Decision to make** — Which 1,500 MW bid gives Team 07 the best chance of finishing first overall, while keeping the full award across credible rival bids? Compare a cheaper, a balanced, and a more protective bid on the same unseen rival fields. Keep the scores and failure cases visible for all three.

These are the original planning notes. The team chose to require two additional wins for each extra finish of fourth or worse. See the [completed comparison](W3S2_results.md) and [evaluation method](W3S2_method.md) for the tested bids, current carryover rules and results.

## 1. Start with the economics of an award

At a full, generator-free 1,500 MW award, our ten-year score is approximately **$54.790B minus battery capital and the grid bill**. Each four-hour battery MW costs $1.4M. Site capital is per awarded MW, so increasing the number of sites alone adds no fixed fee. Allocation, charging, prices and equipment costs can change substantially when the layout changes.

| Change | Approximate ten-year effect | How to use it |
|---|---:|---|
| Lose 1 MW of grid-only award at a steady $19/MWh | −$35.36M | Recompute for each bid because capital also scales with its award and prices can change. |
| Lower the average purchase price by $1/MWh across 1,500 MW | +$92.29M | Applies at full service without local generation and with daily energy-neutral storage. |
| Add 25 MW of storage | −$35M | Roughly the value of retaining 1 MW of award. |
| Add 100 MW of storage | −$140M | Needs about 4 MW of protected award or $1.52/MWh portfolio-wide savings, or a combination. |
| Reduce storage from 1,500 to 1,125 MW | +$525M | About 15 MW of lost award could erase this saving. |

These comparisons hold other terms fixed. Use the actual joint score for ranking. Count a bill reduction caused by losing load as a loss of service.

**Earlier evidence.** In the W3S1 [submitted replay](../../runs/w3s1-reconstruction/replay/leaderboard.csv) and [six-site F replay](../../runs/w3s1-reconstruction/option-f-replay/leaderboard.csv), both bids got 1,500 MW. F saved $37.61M and moved from fifth to second, about $0.59M behind first. The private rival groupings are inferred. The [pre-submission comparison](W3S1_final_submission_report.md) had four cuts in 33 fields for F and zero for A. Keep cheaper layouts in the search long enough to test protection. An additional 27 MW of storage would consume that particular replay saving.

In [186 matched W2S2 fields at 6161](../../runs/week2-s2-6161-battery-size/battery_size_summary.json), batteries of 751, 1,001 and 1,500 MW gave 169, 177 and 186 full awards, and 152, 157 and 141 recorded firsts. Both smaller sizes had a zero-award case. These counts include the runner's handling of ties. A fully awarded 750 MW battery plan would have scored $53.740B against the published $53.215B winner, assuming no local generation and the winner's score unchanged. We do not know the reallocated result. The [official bus data](../../submission_archive/week_2_submission_2/rival_strategies.md) leave the winning equipment uncertain.

## 2. Identify the hours that govern admission and cost

Use the [W3S1 bus totals](../../runs/w3s1-reconstruction/official_bus_totals.csv) and [hourly headroom](../../runs/w3s2-headroom/hourly_generation_headroom.csv). The class carries about 15,000 MW with zero private generation and 124 MW / 496 MWh of storage. Before battery dispatch there is about 3,114 MW of generation left in period 109, compared with 5,364 MW for W2S2. Use 3,100 MW for discussion only.

* **Admission.** Periods 107–111 all have under 3,700 MW available. Periods 106–112 all have under 4,300 MW. Test full days with charging and the half-full start and end constraints. Look for a bottleneck shifting into a charging hour.
* **Billing.** The peak day has weight 1. The other four [representative days](../../ercot-connection-game/data/processed/activsg2000_representative_v1/representative_days.csv) together represent 364 days. September 10 alone has weight 97.73 and only about 5,205 MW at its peak. Include it in the first screen. Keep all 120 hourly prices for the final comparison, including rare scarcity prices.
* **Why location alone cannot guarantee full service.** Daily cycling cancels net battery energy. On the peak day, the upper bound on constant new class grid demand is about 96,291.53 − 15,000 − 1,779,617.6/24 = **7,141 MW**, even with unlimited storage. Ten identical grid-dependent portfolios could receive at most about 714 MW each under a symmetric allocation. Only fully self-powered sites have an explicit full-award guarantee.

### A quick check on rival storage assumptions

Let X be total new awarded grid-dependent MW across all teams and r be total new awarded battery MW divided by X. Over periods 105–113 the available generation sums to about 35,767 MWh. Even if every battery starts that interval full, nine hours of new demand must obey

    9 X ≤ 35,767 + 496 + 4 r X.

For periods 104–119 the headroom sums to about 93,058 MWh. Batteries must finish half full, so their net contribution over that interval is at most half their capacity.

    16 X ≤ 93,058 + 248 + 2 r X.

| Battery MW per awarded grid MW across the class | Upper bound on new class grid MW from these two checks, rounded |
|---:|---:|
| 50% | 5,180 MW |
| 75% | 6,044 MW |
| 100% | 6,665 MW |

These are necessary energy bounds. Power, local transmission, starting charge and actual dispatch can lower them. The ratios describe the awarded class portfolio. They explain why a team can own a full-size battery and still compete for scarce capacity.

**The competitive opportunity.** Suppose that nine-hour interval is binding, and every site can charge before it and discharge its full battery during it. An extra 100 MW of steady grid demand uses 900 MWh over the interval. With 50 MW of storage it needs at least 700 MWh from the grid. With 75 MW it needs at least 600 MWh. Both contribute the same 100 MW to the allocator's objective. The more flexible site can therefore be preferred when this particular constraint decides the award. If all rivals match its ratio, the advantage disappears. If charging or a different line binds, the ranking can reverse. Test the ratio at each site and track which constraint actually decides the cut.

## 3. Run the most informative comparison first

Hold the load locations, total storage, local generation and all nine rival bids fixed. Place **750 MW at 8057, 375 MW at 1048 and 375 MW at 7080**, with zero generation. Repeat with 2021 replacing 8057. These are deliberately different test locations. Resize or replace a location if the new base cannot support it.

| Test | Battery at 8057 or 2021 | Battery at 1048 | Battery at 7080 | Question |
|---|---:|---:|---:|---|
| No storage | 0 | 0 | 0 | Where does service first fail? |
| Concentrated | 750 | 0 | 0 | Does flexible load at one strong site protect the portfolio? |
| Proportional | 375 | 187.5 | 187.5 | Does giving every site the same flexibility help? |
| Far West and Coast | 0 | 375 | 375 | Does protecting the two price-sensitive locations help more? |
| Far West emphasis | 375 | 375 | 0 | Which of the two smaller sites benefits most? |
| Coast emphasis | 375 | 0 | 375 | Does the same storage have more value on the Coast? |
| Full-size control | 750 | 375 | 375 | How much protection does an extra $1.05B buy? |

Power is in MW. Energy is four times power in MWh. The five middle rows cost the same at full allocation. Run every row against a common mixed field, a storage-heavy field, and a field with rivals on the upstream buses. First screen the two most constrained days, then evaluate promising and contrasting rows across all 120 hours.

**Why the placement might work.** A battery at A can lower the LMP at B when its discharge relieves a shared congested line. Charging can also raise prices, or the same change can benefit a rival more. The operator controls dispatch. The battery cannot directly serve B and can discharge only against the remaining load at its own site. The revised instructor implementation pools each team’s remaining load and batteries at the same bus across both submissions.

**Why it might fail.** At 1048, the sole line to 1047 is rated 351 MW and local grid generation totals 325.2 MW. With 47.571 MW of existing demand, 375 MW of new demand and the existing battery idle, charging headroom is at most 253.6 MW even before upstream limits. At 7080 the only line goes to 7076. Include rivals at 1047 and 7076 even when no rival picks our exact sites. See [lines](../../ercot-connection-game/data/processed/activsg2000_representative_v1/branch_limits.csv) and [generators](../../ercot-connection-game/data/processed/activsg2000_representative_v1/generator_limits.csv).

**How to read the result.** For each site report the award, hourly purchases including charging, clipped LMP, battery state of charge, binding lines and weighted bill. At equal awards separate the bill change between two dispatches A and B exactly into

    Change in timing of purchases = Σ weight × price_A × (purchases_B − purchases_A)
    Change in prices             = Σ weight × purchases_B × (price_B − price_A)

Split the second term between buses where storage changed and the rest. For a clean remote-price test, move storage between two sites while leaving a third site's load and storage unchanged. Track its LMP as well as the closest rival's bill. When awards differ, report the actual score first. Use a secondary fixed-award dispatch only if both placements can serve the same common awards.

## 4. Search for an advantage the public price map misses

1. **Find buses that stay cheap after we connect.** Probe new load in 50, 100, 150, 250 and 500 MW increments where feasible. Rank by the change in our whole weighted bill, including price changes at other sites. Include Far West and Coast probes at 1048 and 7080, the six-site F layout, the reconstructed 15-site style, and less visible substitutes. Stop increasing a block when a small increment causes a large price jump or a cut. Compare against the published high-hosting buses as a separate family.
2. **Choose complementary locations.** Identify lines near their limits with W3S1 already connected. Use signed power transfer distribution factors to find pairs whose withdrawals relieve each other's limiting flows. Test joint additions and joint charging. Compare against pairs in different areas that still load the same bottleneck. Treat 8057, 8060 and 8061 as one network pocket. Test 8057 with 2021 or 5049 before assuming they are independent.
3. **Vary site sizes and storage together.** Keep a single large site as a control. Compare three large sites, a 500–750 MW main site plus several 75–250 MW sites, and 10–15 smaller sites. For each promising layout compare proportional batteries, targeted batteries and a modest battery at every site with the balance moved to the first site cut. Use identical sites behind the same constraint as a control.
4. **Locate the battery size at which allocation changes.** Compare 0, 750, 1,000, 1,125, 1,250 and 1,500 MW on matched layouts. Include a low-storage control for weaker fields. Test one 1,650 or 1,800 MW case if the current checker permits it and a multi-hour energy constraint binds. Extra duration can matter even when discharge is load-limited. Refine around observed cutoffs in 25 MW increments and then 5 MW. Recheck both sides of popular rival ratios, especially 50%, 75% and 100%. Do not assume a monotone score or rely on solver tolerances.
5. **Diagnose cuts instead of dropping a layout.** Force our sites to full allocation and let rivals reallocate. Compare the maximum class grid MW with the original optimum. If full service is feasible at the same total, inspect the quadratic tie-break. If it reduces the class total, identify the hours and lines responsible. If physically infeasible even with rival cuts, relocate or resize the constrained site. Compare moving 25–50 MW of load with moving or adding the same amount of battery.
6. **Price a guaranteed portion separately.** Test a 150 or 300 MW fully self-powered site plus the remaining grid-dependent sites against distributing the same generator MW across all sites. Only the separate fully backed block is guaranteed. Fuel runs every hour. Use a fully self-powered 1,500 MW bid as a score floor, about $37.25B under the current rules. Treat it as a benchmark unless the storage strategies have severe losses.

## 5. Model what nine rivals might do

Use the same rival bids for every paired comparison. Start from multiple plausible groupings of W2S2 awarded equipment and W3S1 layouts. Vary the requested capacities that could have produced public awards. Keep these families distinct.

| Rival field | What changes |
|---|---|
| Historical mix | Some self-powered load, some sites with storage covering 50–100% of grid demand, some dispersed thinly protected bids. |
| Everyone learns from W2S2 | Several rivals use 75%, 100% or oversized storage. Include a single rival just above our battery ratio on the same corridor. |
| Everyone learns from W3S1 | Rivals spread into Far West and Coast locations, including both small dispersed sites and several larger blocks. |
| Public hosting rankings | Several rivals select 8057, 8060, 8061 or the other high-capacity groups. Compare a spread across independent corridors. |
| Non-obvious competition | Rivals land upstream, on electrically similar buses, or at complementary locations that make their own portfolios unusually easy to serve. |
| Adaptive competitors | Give one or two rivals the same optimization method and let them choose a low-cost response to a common forecast. Test exact copies separately as a severe stress. |

Do not count arbitrary scenario frequencies as probabilities. Keep a separate unseen set with different groupings, seeds and competitor strategies. Retain at least one low-price candidate and one high-protection candidate through full evaluation. Report failures to solve separately. Do not replace them with zero awards or full awards.

## 6. Make a decision based on cumulative rank

For each bid and field, record our full-award indicator, MW shortfall and largest cut, awarded equipment, energy cost, ten-year score, rank, outright wins, ties and score margin to each rival. Treat 1,499 MW as a 1 MW shortfall. Verify numerical tolerance separately. Record the mean margin in the worst 10% of fields and the smallest rival change that breaks full service.

If team j trails us by Dⱼ before W3S2, the margin that matters in a field is

    M = min over rivals j of (Dⱼ + our W3S2 score − rival j's W3S2 score).

A positive M means an outright overall win. Zero is a tie. If only the overall rank is known, first set all leads to zero as a conservative test. Then report the minimum prior lead needed against each rival and repeat with plausible standings and identities. Keep the comparison robust to which strategy belongs to the closest team.

| Finalist | Selection criterion |
|---|---|
| Lower cost | Highest frequency of outright cumulative wins in ordinary held-out fields, with all losses shown. |
| Balanced, preferred starting point | Best cumulative winning record among bids with full service in the main credible fields, then compare downside and cost. If no bid qualifies, report where and by how much each misses. |
| Higher protection | Best worst-case cumulative margin under credible crowding and storage competition. Report what extra protection costs in ordinary fields. |

Prefer a bid that still wins when the rival mix changes. Keep exact-copy extremes separate from ordinary cases. If two candidates nearly tie, inspect paired losses and widen the holdout before paying for more storage.

## Evaluation checks before trusting results

* Apply the [revised carryover rules](../../README.md#current-submission-2-rules). Retain W3S1 awards at their buses, include both rounds' batteries in central dispatch and keep the issued W3S1 score. Check uncertain S1 battery ownership against the published totals. Only new sites can be cut.
* Reallocate all new rival and team sites together for each bid over the full horizon. The primary objective maximizes the class's awarded grid request. The secondary objective minimizes weighted squared fractional cuts. Check that the state of charge returns to half full each day. See the [allocation and storage contract](../../ercot-connection-game/docs/OFFICIAL_EVALUATION.md#site-allocation-and-failure-isolation).
* Use the [revised physics](../../src/team_strategy/evaluation/revised_week2.py) with [Week 3 LMP settlement](../../ercot-connection-game/src/ercot_game/batch_evaluation.py) or a verified current instructor equivalent. The earlier Week 2 scorer omits the bill. Verify site-level discharge limits, full-output generator fuel, prices clipped to $0–5,000/MWh and capital on awarded assets. Avoid recharging the team financially for its prior submission.
* Validate finalists with all 120 periods and actual new site IDs. Keep the chosen layout, its cheaper alternative and a short explanation of the rival conditions under which each loses.
