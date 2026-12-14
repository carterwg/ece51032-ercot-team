# Saket’s Week 2 Submission 2 findings

## How we chose the three-site bid

We started with **one 1,500 MW data center** and tested it with and without a
battery. The early Week 2 siting runs showed that a single site could receive
its full request in a balanced field. When rivals spread their sites across
electrically different corridors, a large request on one corridor could lose
load. At `5360`, for example, we received **1,199.07 MW** in the corridor-spread
field with either no battery or a 300 MW battery. The one- and two-site tests
raised the same question for Submission 2. If rivals put load where the grid
can serve more of it, can our own bid give the evaluator enough feasible load
on several corridors to keep our full allocation?
[Single-site equipment runs](../../analysis/week2/joint_competition_results.csv) ·
[Two-site and four-site comparisons](../../analysis/week2/results/submission2/historical/early_grid_only_comparison.json)

The **1 MW / 4 MWh battery** test showed how storage could change the allocation
near a binding constraint. In the matched Submission 1 test at `5033`, our
award rose from **780.63 to 1,498.68 MW** while total class service rose by about
1 MW. We carried that idea into an early **15 × 100 MW** Submission 2 trial with
one 1 MW battery per site. Some rival storage and hybrid fields still cut the
bid sharply under the earlier carryover model. The later comparisons used the
instructor’s revised **12,750 MW** carryover and dispatched batteries from both
submissions together. [Matched 1 MW test](#matched-checks-on-the-2000-bus-model) ·
[Early 15-site trial](../../analysis/week2/results/submission2/historical/early_15site_1mw_battery_awards.csv) ·
[Revised rules](../../analysis/week2/results/submission2/README.md#carryover-and-allocation)

We spread the 15 sites across screened corridors, then tested a **100 MW /
400 MWh battery** at each. Spreading reduced our reliance on any one site, but
the allocation could still favor a large rival bid that fit the grid well. In
the top-ranked hybrid field, the 1,500 MW rival sites at `6197` and `6333` both
received their full requests while our 15 sites received **1,427.27 MW**. Each
of our sites could contribute at most 100 MW toward the evaluator’s objective
of maximizing the class-wide grid request served. That led us to try fewer,
larger sites on different corridors, so each selected location could contribute
a larger block when the network could support it.
[Top-ranked hybrid field and awards](../../analysis/week2/results/submission2/historical/15site_top_ranked_hybrid_case.json)

We moved to **five 300 MW sites**, each with a **300 MW / 1,200 MWh battery**,
at `2011`, `5015`, `5179`, `5358`, and `8155`. It received the full 1,500 MW
in 52 of the original 54 cases and **99 of the 100 new cases**. Its low point
in the original set came when hybrid rivals clustered at Submission 1 hotspots.
Bus `8155` received only 43.98 of its requested 300 MW, leaving the plan at
**1,241.50 MW**. With the five-site results in hand, we screened six three-bus
layouts. The selected layout used `2011`, `5015`, and `5179` for **500 MW
of load and a 500 MW / 2,000 MWh battery per site**. It recovered the full
1,500 MW in that hotspot field and received the full award across both scenario
sets. The three larger-battery plans all requested 1,500 MW of load and
1,500 MW / 6,000 MWh of storage. The comparisons changed the bus locations
and the amount placed at each bus.
[Five-site comparison](../../analysis/week2/results/submission2/historical/five_site_vs_fifteen_site.csv) ·
[Selected three-site bid](../../analysis/week2/results/submission2/candidates/3x500.csv)

| Bid | Full awards in original 54 | Full awards in 100 new cases | Lowest award in 100 new cases | First place in 100 new cases |
| --- | ---: | ---: | ---: | ---: |
| 15 × 100 MW | 48 | 87 | 1,370.65 MW | 74 |
| 5 × 300 MW | 52 | 99 | 1,415.22 MW | 76 |
| 3 × 500 MW | **54** | **100** | **1,500.00 MW** | 75 |

At that stage, we selected the **three-site bid** for its full-award record.
The five-site bid placed first one more time in the expanded set. The 100 new cases included
70 modeled rival strategies and 30 targeted stress cases. All 300 final
plan evaluations passed the class allocation and 120-hour feasibility checks.
[Original 54-case comparison](../../analysis/week2/results/submission2/original_54/scenario_comparison.csv) ·
[Expanded 100-case comparison](../../analysis/week2/results/submission2/expanded_100/scenario_comparison.csv)

## What cut the three-site award

The **3 × 500 MW** bid at `2011`, `5015`, and `5179` fell short in **17 of
32 targeted stress cases**. Both unchanged rival backgrounds used as controls
gave us 1,500 MW. The stress cases varied rival locations, storage, and the
number of overlapping bids under the revised Submission 2 rules.

| Rival change | Team 07 award | Score rank |
| --- | ---: | ---: |
| One 1,500 MW rival with a 1,500 MW battery at `2127` | **829.20 MW** | 7th |
| One 1,500 MW rival with a 1,500 MW battery at each of our three buses | 874.96 MW | 6th |
| Three rivals copy our full three-site bid | 875.04 MW | 6th |
| One 1,500 MW rival with a 1,500 MW battery at `2011` | 993.12 MW | 7th |
| One rival copies our full three-site bid | 1,021.25 MW | 6th |
| Three 1,500 MW rivals with full-size batteries at `5015` | 1,200.38 MW | 4th |
| One 1,500 MW rival at `2011` with 750 MW of generation and a 750 MW battery | 1,303.95 MW | 1st |

Placement and battery coverage of the rival's grid request mattered more than
rival count alone in these tests. With the same rival background, a single
grid-only rival at `2011` or one with a 750 MW battery left our award at
1,500 MW. A 1,500 MW battery at `2011` cut it to 993.12 MW. Moving that
fully battery-backed rival to `6197` or `8155` restored our full award. At
`2127`, directly connected to `2011`, the rival shared none of our buses.
Our sites received **500 MW at `2011`, zero at `5015`, and 329.20 MW at
`5179`**.

We forced our bid to receive 1,500 MW in four of the shortfall cases. All four
replays were feasible over 120 hours. In the `2127` case, the full award
lowered the maximum class-wide grid request served by about **0.845 MW**.
In the three-rival case at `5015`, the maximum class-wide total stayed the
same within solver tolerance. The allocation tie-break still awarded our
`5015` site only **200.38 MW**, alongside roughly 601 MW for each of the
three 1,500 MW rivals at that bus.
[All 32 stress results](../../analysis/week2/results/submission2/three_site_stress_32/scenario_stress_results.csv) ·
[Forced-full replays](../../analysis/week2/results/submission2/three_site_stress_32/force_full_comparison.json)

## Single-site rerun with a 1,500 MW battery

The three-site shortfalls prompted a fresh single-site screen at **1,500 MW
of load and 1,500 MW / 6,000 MWh of storage**, with no local generation. We
tested ten buses on six common scenarios. Only `6161` and `6197` held the
full 1,500 MW in all six. The next highest minimum was **1,437.58 MW** at
`6239`. Bus `8133` reached 1,500 MW once and dropped to **569.08 MW** in the
`2127` stress case.

We compared `6161` and `6197` across 12 common cases. Both held the full
award throughout and averaged rank **1.50**. We carried `6161` into the full
run because it finished first **seven times**, compared with **six** for
`6197`. [Ten-bus screen](../../analysis/week2/results/submission2/single_site_186/screen_summary.json) ·
[Finalist comparison](../../analysis/week2/results/submission2/single_site_186/selection.json)

On the saved 186 scenarios, the **3 × 500 MW** bid had **169 full awards
and 138 first-place finishes**. The 6161 single-site bid received more
capacity in 17 cases and had a better score rank in 15 cases and a worse
score rank in eight. In the `2127` stress case, 6161 received 1,500 MW
and ranked second, tied with Rival 01 on score to the cent. The saved
set included 79 cases with rivals bidding at 6161. The largest battery
on any one of those rival sites was 750 MW.

### Matched comparison of buses 6161 and 6197

Both bids were evaluated against **348 distinct rival fields** under the revised
Week 2 Submission 2 rules, with 12,750 MW of carried grid demand and joint
dispatch of retained and new batteries. Rival bids are modeled scenarios.
The added cases comprise 40 targeted tests, 120 randomized fields (60
grid-wide and 60 corridor-biased), and two additional matched controls.

| Scenario set | Full awards at 6161 | Full awards at 6197 | First places at 6161 | First places at 6197 |
| --- | ---: | ---: | ---: | ---: |
| Original 54 scenarios | 54 / 54 | 52 / 54 | 48 | 48 |
| Expanded 100 scenarios | 100 / 100 | 100 / 100 | 74 | 75 |
| Three-site stress tests | 32 / 32 | 32 / 32 | 19 | 18 |
| **Original saved set** | **186 / 186** | **184 / 186** | **141** | **141** |
| Added targeted tests | 31 / 40 | 35 / 40 | 16 | 15 |
| Added randomized fields | 119 / 120 | 120 / 120 | 45 | 45 |
| Added matched controls | 2 / 2 | 2 / 2 | 0 | 0 |
| **All distinct scenarios** | **338 / 348** | **341 / 348** | **202** | **201** |

| Set and bus | 1st | 2nd | 3rd | 4th | 5th | 7th | Average rank | Lowest award (MW) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Saved 186, 6161 | 141 | 38 | 5 | 2 | 0 | 0 | 1.29 | 1,500.00 |
| Saved 186, 6197 | 141 | 39 | 5 | 1 | 0 | 0 | 1.28 | 1,012.94 |
| All 348, 6161 | 202 | 105 | 32 | 7 | 1 | 1 | 1.57 | 822.24 |
| All 348, 6197 | 201 | 107 | 34 | 4 | 1 | 1 | 1.57 | 1,012.94 |

The two matched controls each placed one 1,500 MW rival at 6161, with
either 0 or 750 MW of battery power. Both bids received the full award and
ranked second in both cases. The randomized fields use the supplied
fixtures for both bids. Rounding put some rival bids up to 0.006 MW above
the 1,500 MW team cap. An award within 0.01 MW of 1,500 MW counts as full.
[Comparison with the official results](post_week_two_submission_two_analysis.md)

### Rival bids in the 13 distinct cases with a shortfall

Awards are in MW and ranks are by score. “Full battery” means battery power
equals the requested site load. The `w2s1` backgrounds model rivals using variants
of the reconstructed Submission 1 layouts. The hotspot backgrounds put
the remaining rivals at single sites with 750 MW each of generation and battery power.

| Scenario | 6161 award / rank | 6197 award / rank | Rival bids |
| --- | ---: | ---: | --- |
| Original corridor crowd, 1,000 MW generation | 1,500.00 / 1st | 1,267.94 / 1st | Nine 1,500 MW hybrid sites, three each at 6197, 6239, and 6333. Each has 1,000 MW generation and 500 MW battery power. |
| Original corridor crowd, 750 MW generation | 1,500.00 / 1st | 1,012.94 / 1st | Same three-bus concentration, with 750 MW generation and 750 MW battery power at each rival site. |
| `F1__hotspots__2rivals_6161_P1500` | 1,411.13 / 3rd | 1,310.62 / 3rd | Two 1,500 MW sites at 6161 with full batteries and zero generation. Seven hybrid hotspot rivals elsewhere. |
| `F1__hotspots__3rivals_6161_P1500` | 1,067.17 / 4th | 1,025.75 / 7th | Three 1,500 MW sites at 6161 with full batteries and zero generation. Six hybrid hotspot rivals elsewhere. |
| `F1__w2s1__2rivals_6161_P1500` | 1,445.91 / 1st | 1,500.00 / 1st | Two 1,500 MW sites at 6161 with full batteries and zero generation, alongside reconstructed split layouts. |
| `F1__w2s1__3rivals_6161_P1500` | 1,096.53 / 4th | 1,500.00 / 1st | Three 1,500 MW sites at 6161 with full batteries and zero generation, alongside reconstructed split layouts. |
| `F2__hotspots__5n_hop1` | 1,499.91 / 1st | 1,500.00 / 1st | Five 1,500 MW sites with full batteries at 6056, 6141, 6162, 6164, and 6165. Four hybrid hotspot rivals elsewhere. |
| `F2__w2s1__2n_6141_6056_plus_6161` | 1,493.53 / 2nd | 1,500.00 / 2nd | Three 1,500 MW sites with full batteries at 6141, 6056, and 6161, alongside reconstructed split layouts. |
| `F2__w2s1__5n_hop1` | 1,151.96 / 3rd | 1,500.00 / 2nd | The same five full-battery neighbors as the hotspot case, alongside reconstructed split layouts. |
| `F3__top_ranked_PeqC` | 1,500.00 / 3rd | 1,372.31 / 3rd | Nine single-site rivals with 1,500 MW load and battery power each, including one at 6197 and eight at 6239, 6333, 6141, and 6145–6149. |
| `F3__w2s1_PeqC_plus_6161` | 1,398.72 / 1st | 1,331.05 / 3rd | One full-battery 1,500 MW rival at 6161. All other rival sites also use full batteries in their split layouts, including a 100 MW site at 6197. |
| `F6__w2s1__6161_6141_P3000` | 1,335.74 / 5th | 1,265.06 / 5th | Two 1,500 MW rival sites at 6161 and 6141 each install 3,000 MW / 12,000 MWh storage. Discharge remains capped by site load. Other rivals use reconstructed split layouts. |
| `R035_corridor` | 822.24 / 7th | 1,500.00 / 1st | Nine rivals split across distinct corridor-biased buses. Examples include 743.66 MW at 6141 and 837.60 MW at 6148, both with full batteries, plus 359.06 MW at 6162 and 479.20 MW at 6163 with neither generation nor storage. No rival bids at either finalist bus. |

Direct hybrid crowding at 6197 caused both cuts in the original saved set.
The added tests showed that several full-battery rivals near 6161 can cut its
award even without a bid directly at 6161. Changing the background rival
layouts also changed whether moving to 6197 recovered the full award. The
selected CSV uses **6161**, with a single 1,500 MW site, 1,500 MW /
6,000 MWh of storage, and zero local generation. It matches the evaluated
candidate byte for byte and passed the course checker with the Week 2 cap
and the Submission 1 site-ID check. SHA-256:
`352aa2c52188d286ee58be86d7c9802a71b20b697981ba497bd33ebd66c45bd2`.
[Selected Week 2 Submission 2 CSV](../../submission_archive/week_2_submission_2/team07_week2_sub2.csv)

The matched runs passed the class allocation and 120-hour feasibility checks.

## Official W2S2 results and nine-rival reconstruction

The class requested 15,000 MW and received **12.66 GW (84.4%)**. Submission 2
scores ranged from **$7.467B to $53.215B**, with a **$44.762B** median. Week 2
totals ranged from **$62.073B to $107.480B**, with a **$99.274B** median.
Team 07 received the full **1,500 MW** at 6161 with a 1,500 MW / 6,000 MWh
battery and allocation factor 1.0000. Its score was **$52.690B**, tied for
second with two teams. The breakdown was $92.290B in IT value, $37.500B in
site cost, $2.100B in storage capital, and zero grid energy charge. Team 07's
Submission 1 score of **$54.790B** brought its Week 2 and game total through
two submissions to **$107.480B**, tied for first with two teams. The source
for these results is the instructor announcement and Team 07's private
feedback.

The SVG changes attributable to Submission 2 total approximately **12,657.2
MW of award** and **3,700.0 MW of local generation** across 136 buses. The
following is one way to assign those changes to nine rivals, using the
observed bus-level blocks. Storage is inferred from the score equation where
there is a score to match. All capacities are awarded MW. Original requests,
site-level allocation factors, battery locations, and team identities remain
unknown. The reconstruction matches the load and generation totals and the
reported Submission 2 score range, ties, and median by construction. It has
yet to be replayed through the joint grid allocation.
[Official bus results and updated battery evidence](../../submission_archive/week_2_submission_2/result.md)

| Hypothetical rival | Awarded load | Local generation | Four-hour battery power | Modeled score | One allocation of the observed bus blocks |
| --- | ---: | ---: | ---: | ---: | --- |
| First-place split | 1,500 | 0 | 1,125 | $53.215B | 15 × 100 MW sites, with 75 MW battery power per site. The map has 23 zero-generation 100 MW blocks. |
| Tied-second split A | 1,500 | 0 | 1,500 | $52.690B | 450 MW each at 1047 and 7076, plus 300 MW each at 6239 and 8087. |
| Tied-second split B | 1,500 | 0 | 1,500 | 550 MW at 5131, 350 MW at 6197, and 300 MW each at 2057 and 3045. |
| Hybrid split A | 1,300 | 200 | 104.61 | $45.000B | Ten 20 MW self-powered blocks, four 150 MW grid-dependent blocks, and five 100 MW grid-dependent blocks. |
| Hybrid split B | 1,300 | 200 | 444.61 | $44.524B | Ten 20 MW self-powered blocks, five 150 MW grid-dependent blocks, three 100 MW blocks, and ten 5 MW blocks. |
| Three large self-powered sites | 1,500 | 1,500 | 0 | $37.254B | A 500 MW self-powered portion at each of 1079, 2002, and 8155. The map shows 650 MW of load and 500 MW of generation at each. |
| Ten medium self-powered sites | 1,500 | 1,500 | 0 | $37.254B | Nine 150 MW self-powered bus additions and the 150 MW self-powered portion of the 300 MW award at 8043. |
| Smaller mixed award | 852.1 | 300 | 0 | $27.617B | Fifteen 20 MW self-powered blocks, 34 × 5 MW blocks, and the 255, 118, and 9.1 MW additions. |
| Lowest-score fit | 205.1 | 0 | 17.57 | $7.467B | One 150 MW grid-dependent block and additions of 48.4, 5, and 1.7 MW. |

The rank-1 score is strongest evidence for a full award with a battery sized
to 75% of load. That costs **$1.575B**, exactly **$525M less** than Team 07's
battery, and scores **$53.214861B**. Other combinations also round to the
reported score. For example, a 1,485 MW award with 25 MW of generation and
525 MW of battery scores $53.214702B. The locations in the table are
illustrative.

The **$7.467B** score corresponds to approximately **204.43 MW** of award
with no equipment, or **300.65 MW** for a battery-free, fully self-powered
award. A full 1,500 MW award would require about **$47.32B** of equipment
and fuel costs to reach that score. With zero generation that would mean
about **33.8 GW of four-hour battery power**, so heavy curtailment is the
more plausible explanation. The lowest Submission 2 scorer also needed
at least about **$54.606B in Submission 1** to reach the reported Week 2
minimum of $62.073B. That is within $184M of Team 07's Submission 1 score.

## Earlier four-bus grid-only bid and local generation

The reference bid requests **1,500 MW** with no local generation or storage. It
places 500 MW at `1047`, 250 MW at `1032`, 450 MW at `7076`, and 300 MW at
`7414`. These earlier Submission 2 runs used the reconstructed Submission 1
carried load available at the time. The results below are modeled awards under
specified rival bids.

| Rival assumptions | Team 07 award |
| --- | ---: |
| Original grid-only rival placements | 1,494.9 MW |
| All nine rivals use the same four buses and rebalance their requests across them | 265.3 MW |
| Two rivals overlap our buses, lowest tested award | 468.8 MW |
| At most three rivals overlap, lowest tested award | **369.9 MW** |
| At most three rivals overlap, with rival site sizes screened against standalone hosting estimates | 487.6 MW |

The 369.9 MW case had three rivals overlapping three different buses. The
other six rivals used other buses, and total class service was 3,581.3 MW.
The 265.3 MW case is an extreme crowding benchmark. The 14 realistic cases
were checked over all 120 hours and added to the scenario dictionary, bringing
it to 54 cases. The 369.9 MW result is the minimum observed under the overlap
assumption. [Saved rival cases](../../analysis/week2/w2s2_realistic_grid_only_fields.json) ·
[Original grid-only run](../../analysis/week2/results/submission2/historical/four_bus_grid_only_case.json) ·
[Extreme crowding run](../../analysis/week2/results/submission2/historical/four_bus_extreme_crowding.json)

Adding **1,130 MW of local generation** proportionally across the four sites
gave **435.8–1,379.2 MW** of awarded load across those 14 realistic scenarios.
The proposed generation split was 377, 188, 339, and 226 MW in bus order.
In the lowest case, the awarded generator capacity was about **328.3 MW**.
The remaining 107.5 MW of awarded load would come from the grid if that
generation ran at full output. Actual grid draw is scheduled hour by hour.
Using separately awarded fully backed and grid-only rows at the same buses
gave **1,237.5 MW** in that same case, including 1,130 MW on the fully backed
rows. [Proportional run](../../analysis/week2/results/submission2/historical/four_bus_proportional_generation.json) ·
[Separate-site run](../../analysis/week2/results/submission2/historical/four_bus_separate_generation.json)

## Allocation rules and the two-site example

Each site’s award fraction, $\alpha$, scales its proposed connection, generator,
battery power, and battery energy together. Capital costs are charged on the
awarded capacities. The evaluator first maximizes $\sum_i w_i\alpha_i$, where
$w_i=C_i-G_i$ is the site’s connection request minus its proposed local
generation. Among allocations at the first-stage optimum, it minimizes
$\sum_i w_i(1-\alpha_i)^2$. Battery dispatch changes what is feasible while
the weight $w_i$ stays the same. Batteries start and end each representative
day at half charge. [Official evaluation rules](https://github.com/MhaoMou/ercot-connection-game/blob/main/docs/OFFICIAL_EVALUATION.md#site-allocation-and-failure-isolation)

The toy system has an upstream **1,000 MW grid generator** and a **100 MW line**
into the bus where both sites bid **60 MW of load**. With 30 MW of existing
load, the line leaves **70 MW** for the two new sites. Local generator MW in
the bids are proposed additions. A site with 60 MW of connection and 30 MW of
local generation requests 60 MW of load and needs 30 MW from the grid at full
local output. [Evaluator test fixture](../../ercot-connection-game/tests/test_utilitarian_allocation.py)

| Local generation (ours / rival) | Our award | Rival award | Total load award |
| --- | ---: | ---: | ---: |
| 0 / 0 MW | 35.00 MW | 35.00 MW | 70.00 MW |
| 20 / 0 MW | 42.00 MW | 42.00 MW | 84.00 MW |
| 30 / 0 MW | 46.67 MW | 46.67 MW | 93.33 MW |
| 30 / 20 MW | 60.00 MW | 60.00 MW | 120.00 MW |
| 50 / 0 MW | 60.00 MW | 60.00 MW | 120.00 MW |

With 30 MW of generation at one site, the two grid requests are 30 and 60 MW.
The optimal allocations use all 70 MW of grid headroom. The squared-cut
tie-break selects equal fractions of $70/90=77.78\%$, giving 46.67 MW of load
per site and **23.33 MW of awarded generator capacity** at the backed site.
A toy evaluator run returned 46.662 MW and 23.331 MW after its small dispatch
margin and charged generator capital on 23.331 MW. Compared with zero
generation on both sites, the generator raised each site’s load award by
11.67 MW. The generator owner pays the added capital and operating costs.

## When a battery changes the award

In the flat example with 70 MW of room every hour, a 20 MW / 80 MWh battery on
our generator-free site leaves both awards at **46.67 MW** against a rival
with 30 MW of local generation. Daily cycling makes net battery energy zero.
Every MWh discharged must be recharged through the same line.

In the varying-headroom example, the line has **70 MW during the peak** and
**100 MW off-peak**. Assume enough off-peak hours before and after the peak to
charge the batteries and restore their half-full daily starting levels. All
rows use the same two 60 MW bids. Awards below are the mathematical values
before numerical tolerances and the evaluator’s dispatch margin.

| Peak | Our generator / battery | Rival generator / battery | Our award | Rival award | Total |
| --- | --- | --- | ---: | ---: | ---: |
| 5 hours | 0 MW / 20 MW, 80 MWh | 30 MW / none | 60.00 MW | 52.00 MW | 112.00 MW |
| 2 hours | 0 MW / 20 MW, 80 MWh | 30 MW / none | 60.00 MW | 60.00 MW | 120.00 MW |
| 5 hours | 10 MW / 20 MW, 80 MWh | 30 MW / none | 60.00 MW | 60.00 MW | 120.00 MW |
| 5 hours | 0 MW / 20 MW, 80 MWh | 40 MW / none | 60.00 MW | 60.00 MW | 120.00 MW |
| 5 hours | 0 MW / 1 MW, 4 MWh | 30 MW / none | 60.00 MW | 21.60 MW | 81.60 MW |
| 10 hours | 0 MW / 1 MW, 4 MWh | 30 MW / none | 60.00 MW | 20.80 MW | 80.80 MW |
| 10 hours | 0 MW / 1 MW, 4 MWh | 30 MW / 1 MW, 4 MWh | **40.67 MW** | **60.00 MW** | **100.67 MW** |

Let $a$ and $b$ be our and the rival’s award fractions. With a 30 MW rival
generator and a battery only on our site, the combined grid request is
$60a+30b$. Across a peak lasting $H$ hours, the battery can cover up to
$\min(P,E/H)a$ MW on average if it enters full. For our 1 MW / 4 MWh battery
and a ten-hour peak, the constraint is $60a+30b\le70+0.4a$. Maximizing the
left side takes $a=1$ and $b=10.4/30$, so the class can serve 70.4 MW of
grid request and the rival gets 20.8 MW of load.

If both sites have the same 1 MW / 4 MWh battery, the peak constraint becomes
$59.6a+29.6b\le70$. The rival’s battery offsets a larger share of its 30 MW
grid request than our battery offsets of our 60 MW request. In the first
stage, the rival therefore returns more served grid-request MW per MW of peak
line capacity, so $b=1$ and $a=40.4/59.6=67.79\%$. The resulting shares are
decided by the first-stage objective in both of these ten-hour examples.

## Matched checks on the 2,000-bus model

In **Week 2 Submission 1** at bus `5033`, all ten teams bid 1,500 MW at the
same bus. The inputs differed only in our battery, and all nine rivals stayed
grid-only. The full 120-hour evaluation produced these awards.

| Our battery | Our award | Average rival award | Class award |
| --- | ---: | ---: | ---: |
| None | 780.63 MW | 780.63 MW | 7,806.28 MW |
| 1 MW / 4 MWh | **1,498.68 MW** | **700.96 MW** | 7,807.28 MW |

Our award rose by **718.05 MW** while the class total rose by about **1 MW**.
That is a clear instance of the modeled battery changing who gets the award.
In another congested matched run at `5360` with a different rival mix, our
award stayed at **1,199.07 MW** after adding a 300 MW battery. Battery value
depends on whether its dispatch can relieve the constraints that limit the
award. These paired runs are from Submission 1. A matched battery test on the
specific four-bus Submission 2 bid against generator-equipped rivals remains
open. [Bus 5033 equipment sweep](../../analysis/week2/5033_equipment_sweep.csv) ·
[Bus 5360 control](../../analysis/week2/results/submission2/historical/5360_grid_only.json) ·
[Bus 5360 battery run](../../analysis/week2/results/submission2/historical/5360_300mw_battery.json)
