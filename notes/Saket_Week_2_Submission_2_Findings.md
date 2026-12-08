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
[Single-site equipment runs](../analysis/week2/joint_competition_results.csv) ·
[Two-site and four-site comparisons](../analysis/week2/results/submission2/historical/early_grid_only_comparison.json)

The **1 MW / 4 MWh battery** test showed how storage could change the allocation
near a binding constraint. In the matched Submission 1 test at `5033`, our
award rose from **780.63 to 1,498.68 MW** while total class service rose by about
1 MW. We carried that idea into an early **15 × 100 MW** Submission 2 trial with
one 1 MW battery per site. Some rival storage and hybrid fields still cut the
bid sharply under the earlier carryover model. The later comparisons used the
instructor’s revised **12,750 MW** carryover and dispatched batteries from both
submissions together. [Matched 1 MW test](#matched-checks-on-the-2000-bus-model) ·
[Early 15-site trial](../analysis/week2/results/submission2/historical/early_15site_1mw_battery_awards.csv) ·
[Revised rules](../analysis/week2/results/submission2/README.md#carryover-and-allocation)

We spread the 15 sites across screened corridors, then tested a **100 MW /
400 MWh battery** at each. Spreading reduced our reliance on any one site, but
the allocation could still favor a large rival bid that fit the grid well. In
the top-ranked hybrid field, the 1,500 MW rival sites at `6197` and `6333` both
received their full requests while our 15 sites received **1,427.27 MW**. Each
of our sites could contribute at most 100 MW toward the evaluator’s objective
of maximizing the class-wide grid request served. That led us to try fewer,
larger sites on different corridors, so each selected location could contribute
a larger block when the network could support it.
[Top-ranked hybrid field and awards](../analysis/week2/results/submission2/historical/15site_top_ranked_hybrid_case.json)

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
[Five-site comparison](../analysis/week2/results/submission2/historical/five_site_vs_fifteen_site.csv) ·
[Selected three-site bid](../analysis/week2/results/submission2/candidates/3x500.csv)

| Bid | Full awards in original 54 | Full awards in 100 new cases | Lowest award in 100 new cases | First place in 100 new cases |
| --- | ---: | ---: | ---: | ---: |
| 15 × 100 MW | 48 | 87 | 1,370.65 MW | 74 |
| 5 × 300 MW | 52 | 99 | 1,415.22 MW | 76 |
| 3 × 500 MW | **54** | **100** | **1,500.00 MW** | 75 |

At that stage, we selected the **three-site bid** for its full-award record.
The five-site bid placed first one more time in the expanded set. The 100 new cases included
70 modeled rival strategies and 30 targeted stress cases. All 300 final
plan evaluations passed the class allocation and 120-hour feasibility checks.
[Original 54-case comparison](../analysis/week2/results/submission2/original_54/scenario_comparison.csv) ·
[Expanded 100-case comparison](../analysis/week2/results/submission2/expanded_100/scenario_comparison.csv)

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
[All 32 stress results](../analysis/week2/results/submission2/three_site_stress_32/scenario_stress_results.csv) ·
[Forced-full replays](../analysis/week2/results/submission2/three_site_stress_32/force_full_comparison.json)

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
`6197`. [Ten-bus screen](../analysis/week2/results/submission2/single_site_186/screen_summary.json) ·
[Finalist comparison](../analysis/week2/results/submission2/single_site_186/selection.json)

| Saved scenario set | Full awards at `6161` | First-place finishes | Lowest rank |
| --- | ---: | ---: | ---: |
| Original scenarios | 54 / 54 | 48 | 3rd |
| Expanded scenarios | 100 / 100 | 74 | 3rd |
| Three-site stress scenarios | 32 / 32 | 19 | 4th |
| **Total** | **186 / 186** | **141** | **4th** |

The `6161` bid averaged **1.29** in score rank, with 38 second-place,
five third-place, and two fourth-place finishes. On the same 186 scenarios,
the **3 × 500 MW** bid had **169 full awards and 138 first-place finishes**.
The single-site bid received more capacity in 17 cases and had a better
score rank in 15 cases and a worse score rank in eight. In the `2127`
stress case, `6161` received 1,500 MW and ranked second, tied with Rival 01
on score to the cent. The saved set included 79 cases with rivals bidding
at `6161`. The largest battery on any one of those rival sites was 750 MW.
All 186 allocations passed the class allocation and 120-hour feasibility checks.
[Validated `6161` bid](../analysis/week2/results/submission2/candidates/1x1500_bus_6161.csv) ·
[All 186 awards, ranks, and winners](../analysis/week2/results/submission2/single_site_186/scenario_awards_and_ranks.csv)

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
assumption. [Saved rival cases](../analysis/week2/w2s2_realistic_grid_only_fields.json) ·
[Original grid-only run](../analysis/week2/results/submission2/historical/four_bus_grid_only_case.json) ·
[Extreme crowding run](../analysis/week2/results/submission2/historical/four_bus_extreme_crowding.json)

Adding **1,130 MW of local generation** proportionally across the four sites
gave **435.8–1,379.2 MW** of awarded load across those 14 realistic scenarios.
The proposed generation split was 377, 188, 339, and 226 MW in bus order.
In the lowest case, the awarded generator capacity was about **328.3 MW**.
The remaining 107.5 MW of awarded load would come from the grid if that
generation ran at full output. Actual grid draw is scheduled hour by hour.
Using separately awarded fully backed and grid-only rows at the same buses
gave **1,237.5 MW** in that same case, including 1,130 MW on the fully backed
rows. [Proportional run](../analysis/week2/results/submission2/historical/four_bus_proportional_generation.json) ·
[Separate-site run](../analysis/week2/results/submission2/historical/four_bus_separate_generation.json)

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
local output. [Evaluator test fixture](../ercot-connection-game/tests/test_utilitarian_allocation.py)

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
open. [Bus 5033 equipment sweep](../analysis/week2/5033_equipment_sweep.csv) ·
[Bus 5360 control](../analysis/week2/results/submission2/historical/5360_grid_only.json) ·
[Bus 5360 battery run](../analysis/week2/results/submission2/historical/5360_300mw_battery.json)
