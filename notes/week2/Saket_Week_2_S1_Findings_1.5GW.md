# Saket Week 2 S1 Findings 1.5 gw

## Week 2 S1 Plan 1

Plan 1 is a candidate for a field in which rival teams stay grid-only at bus
`5033`. Request **1,500 MW** at that bus with **zero local generation**
and a **5.5 MW / 22 MWh battery**.

In the Week 2 Submission 1 stress test, nine rivals each requested 1,500 MW
grid-only at `5033`. Plan 1 received **1,499.64 MW** and scored **$54.7689B**.
The battery added **5.50 MW** to the class-wide award and shifted **713.51 MW**
of existing capacity from rivals to our bid. When all ten teams requested the
same battery, the tie-break split the award equally at **783.50 MW per team**.
[Equipment sweep](../../analysis/week2/5033_equipment_sweep.csv) ·
[Equal-battery dispatch](../../analysis/week2/5033_equal_battery_stress.json)

## Battery-equipped rivals at bus 5033

With nine rivals each bidding 1,500 MW and **5.5 MW / 22 MWh** of storage at
`5033`, the smallest battery tested that gave us a full **1,500 MW**
award was **84.4 MW / 337.6 MWh** with zero local generation. The score was
**$54.6717B**. A battery of **84.3 MW / 337.2 MWh** gave us **1,499.835 MW**,
and **85 MW / 340 MWh** gave us **1,500 MW**. Crossing the evaluator's
near-full threshold accounts for the final 0.165 MW jump.
[Battery sizing results](../../analysis/week2/5033_battery_equipped_rivals.json)

When all ten teams requested **85 MW / 340 MWh**, each received about
**808.40 MW**. If the nine rivals can match our battery size and all bids stay
at `5033` without local generation, the daily cycling requirement bounds
the equal share at about **808.48 MW per team**. In the tightest representative
day the bus can import about **8,084.84 MW** on average, and batteries return to
their starting charge at the end of that day.
[Matched-battery result and daily bound](../../analysis/week2/5033_battery_equipped_rivals.json)

## Grid-only site splitting

These Week 2 S1 simulations used grid revision 2 and 120 representative hours.
All ten teams requested 1,500 MW each, with zero local generation or storage.
At the full 15,000 MW class request, the system had **3,114.2 MW of generation
headroom** in its tightest hour. Relaxing branch ratings with generator limits
held fixed made the full class request feasible in all 120 hours in both
targeted stress cases.

The split study covered 34 evaluations across five rival scenarios. Each
scenario had nine rivals at nine distinct buses. The rival bids were identical
within each comparison.

| Rival scenario | Our grid-only award |
| --- | --- |
| Baseline | **1,500 MW** at `8087` and `3048`, with 750 MW per site |
| One rival moves to `8087` | Two sites fell to **1,443.7 MW**. Adding `7209` at 500 MW per site restored **1,500 MW**. |
| Another rival moves to `7209` | Three sites fell to **1,468.7 MW**. Adding `5262` at 375 MW per site restored **1,500 MW**. |
| Same rivals, five and six sites | Both stayed at **1,500 MW**. |

The local import limits were `b03134` into `8087` and `b02709` into
`7209`. Moving our original `8087` site to `5262` also restored the full
award with two sites in the first stress case. Adding `3051` as the third
site instead cut the award to **1,164.0 MW**. With a different background
of rival locations, the six-site layout reached **1,430.9 MW**. A single site
at `5179` received **1,500 MW** across all five tested scenarios. Four sites
were the first full-service layout in the staged split under its final rival
scenario.

[Split results](../../analysis/week2/results/site_split/matrix.csv) ·
[Transmission checks](../../analysis/week2/results/site_split/transmission_check.json) ·
[Reproduction script](../../analysis/week2/site_split_stress.py)

## Four-site shortlist and transmission limits

The follow-up screened 121 four-bus layouts across three modeled rival mixes
with single-site and multisite grid-only bids. The joint evaluator awarded
**1,500 MW** in all three mixes to the split at **`2011`, `6254`, `6141`,
and `1081`, 375 MW each**. The single-site `5179` bid also reached
1,500 MW in all three mixes. The four-site bid served more class-wide load in
each comparison, with class totals of **15,000 MW** in the regional mix,
**14,977.3 MW** in the shifted mix, and **14,741.2 MW** in the hub-heavy mix.

| Branch | Direction to watch | Finding |
| --- | --- | --- |
| `b02389` | `7077` → `7078` | Its 198 MW rating was the most limiting for all screened four-site layouts across the three mixes, measured by how much new load a 1 MW rating increase enabled in the tighter screening hour. |
| `b01222` | `5164` → `5165` | Next strongest for the shortlisted split in the hub-heavy mix. The signed PTDF estimate with a common balancing bus showed the four sites reducing flow toward this limit by 15.4 MW. A single 1,500 MW bid at `5179` increased it by 5.4 MW. |
| `b01983` | `6230` → `6176` | Also constrained the shortlisted split in the hub-heavy mix. |
| `b01796` | `6076` → `6077` | Recurring constraint, including in the shifted mix. |
| `b03134` | `8082` → `8087` | Local import constraint. With a rival at `8087`, our single-site bid there received 1,040.5 MW in the regional mix. |

[Verified bids](../../analysis/week2/results/line_siting/verified_bids.csv) ·
[Line screen](../../analysis/week2/results/line_siting/lines_by_field.csv) ·
[Signed PTDFs](../../analysis/week2/results/line_siting/signed_ptdf.csv) ·
[Reproduction script](../../analysis/week2/line_siting.py)

## When the 198 MW line blocks service

At the modeled peak (period 109), economic dispatch already sent **198 MW**
from `7077` to `7078` with zero new data-center demand. Bus `7078` had
zero native demand. The branch carries through-flow on a meshed network, so
the relevant threshold depends on load placement and generator redispatch.
At the peak, adding load directly at `7078` hit the branch limit after
**15.1 MW** without rivals and **2.8–12.4 MW** with the modeled rivals.

The table holds all nine rival bids at their full **13,500 MW** and increases
our four equal shares. Minimum required flow allows generator redispatch and
keeps all other branch ratings in force.

| Rival mix | Our load that fit at peak | Minimum required flow with our full 1,500 MW |
| --- | ---: | ---: |
| Regional | 1,932.8 MW | 195.73 MW |
| Shifted | 1,429.6 MW | 198.41 MW |
| Hub-heavy | 323.4 MW | 203.75 MW |

These are physical limits with rivals held at full service. The joint game
evaluator can award us 1,500 MW while curtailing rivals, as it did for the
equal split in the shifted and hub-heavy mixes. The hub-heavy mix moved rival
load toward `5033`, `5179`, `5260`, and `8155` at the same total
rival demand.

**Verified adjustment for the shifted mix.** Moving **50 MW from `6254`
to `2011`** produced a **425 / 325 / 375 / 375 MW** bid at `2011`,
`6254`, `6141`, and `1081`. The joint evaluator awarded our full
**1,500 MW** and the full class **15,000 MW** over all 120 hours. The shifted
mix needed about 40.5 MW of relocation at the peak. In the hub-heavy mix,
even moving all 375 MW from `6254` to `2011` left the full class request
infeasible at the peak.

[Threshold calculations](../../analysis/week2/results/line_siting/b02389_thresholds.json) ·
[Verified 50 MW adjustment](../../analysis/week2/results/line_siting/verified_50mw_shift.json) ·
[Reproduction script](../../analysis/week2/line_threshold.py)

## Approved shortlist for five 300 MW sites

The approved pool has **15 corridor representatives** for a later search
that will select five distinct buses at **300 MW per bus**. Fixing the site
sizes keeps the total request at 1,500 MW and lets the search focus on
location and exposure to rival bids. The approved pool gives 3,003
possible five-bus sets.

### Why we used two prescreens

1. **Standalone feasibility.** We screened all 2,000 buses against a 300 MW
   request. Standalone upper bounds put 928 buses below 300 MW and lower
   bounds cleared 1,071. Bus `3098` was borderline and supported the
   full request in a fresh dispatch check across all 120 periods. This
   left **1,072 eligible buses**. The cutoff makes the first search smaller.
   Joint dispatch can change the result, and a 1,490 MW team award allows
   a combined 10 MW shortfall.
2. **Electrical diversity.** Nearby buses can compete for the same
   transmission headroom. We grouped buses by the signed flow change from
   a 300 MW withdrawal on 120 previously limiting branches, using a
   common balancing bus and scaling by line rating. We gave more weight to
   lines seen in earlier rival probes and damped unusually large local
   effects. The first grouping used only 19 branches and put 999 buses
   in one group. Broadening the branch set and limiting how unevenly
   each group could split gave a more useful spread across the eligible
   network. The final groups still range from 4 to 381 buses, so some
   groups have substantial room for alternate representatives.
3. **Representative selection.** We ran six single-site probes for 267
   candidates using the regional, shifted, and hub-heavy rival mixes at
   periods 25 and 109. We also ran 147 additional checks in the hardest
   field. Within each group, the primary criterion was how many probes
   could serve 300 MW. The lowest capacity across the six probes came
   next, followed by closeness to the group center and bus-level metrics
   such as hosting headroom, connected line ratings, and neighbor count.
   This gives preference to a bus that holds up in the tested fields
   while preserving coverage across corridor groups.

### Approved representatives and alternatives

The lowest probe capacities below are in MW. Each probe adds one site
while holding the rival bids fully served. The instructor's joint
evaluator can reallocate service among teams.

| Group | Approved bus | Runner-up | 300 MW probes passed | Lowest probe | Selection rationale |
| ---: | ---: | ---: | :---: | ---: | --- |
| 1 | `1041` | `1090` | 5/6 | 291.1 | Both passed five probes. `1041` had about 24 MW more capacity in the tightest probe. |
| 2 | `2096` | `3078` | 6/6 | 688.8 | `2096` cleared all six probes. The runner-up reached 165.3 MW in its tightest probe. |
| 3 | `1061` | `1063` | 5/6 | 284.6 | Their tightest probes effectively tied. `1061` was the bus most typical of the group. |
| 4 | `3059` | `1084` | 5/6 | 256.2 | `3059` had about 67 MW more capacity in the tightest probe. |
| 5 | `1047` | `1053` | 6/6 | 788.2 | Both cleared six probes. `1047` had about 379 MW more capacity in the tightest probe. |
| 6 | `3041` | `3058` | 6/6 | 428.9 | Both cleared six probes. `3041` had about 61 MW more capacity in the tightest probe. |
| 7 | `5015` | `5063` | 6/6 | 432.3 | `5015` cleared six probes. The runner-up reached 125.2 MW in its tightest probe. |
| 8 | `2048` | `2079` | 5/6 | 275.7 | `2048` had about 32 MW more capacity in the tightest probe. |
| 9 | `2011` | `5204` | 6/6 | 1,002.2 | Both cleared six probes. `2011` had the highest minimum capacity of the 15 representatives. |
| 10 | `2074` | `3115` | 5/6 | 234.0 | The difference in their tightest probe was about 2 MW. |
| 11 | `7209` | `6141` | 6/6 | 685.6 | Both cleared six probes. `7209` had about 229 MW more capacity in the tightest probe. |
| 12 | `3077` | `3137` | 5/6 | 182.8 | `3077` led by about 8 MW in the tightest probe. Both were sensitive to the hub-heavy case. |
| 13 | `3042` | `3064` | 6/6 | 330.8 | `3042` cleared six probes. The runner-up reached 237.0 MW in its tightest probe. |
| 14 | `8147` | `3056` | 5/6 | 186.1 | The difference in their tightest probe was about 1 MW. |
| 15 | `6045` | `6051` | 6/6 | 306.3 | Their tightest probes tied. `6045` was closer to the group center. |

Eight representatives cleared all six probes. The other seven fell short
only in the hub-heavy field at period 109. The same field and period also
set the lowest capacity for all five composite leaders. The composite
ranking describes individual bus attributes, while this screen measures
the ability to add load with rival demand already on the network.

| Composite rank | Bus | Lowest probe capacity (MW) | Approved representative in its group |
| ---: | ---: | ---: | --- |
| 1 | `5033` | 100.9 | `5015` |
| 2 | `5295` | 106.2 | `5015` |
| 3 | `5260` | 121.1 | `8147` |
| 4 | `5047` | 105.5 | `5015` |
| 5 | `6141` | 457.1 | `7209` |

All five composite leaders passed the standalone screen. Keep them as a
separate five-site benchmark at 300 MW each for the later joint evaluation.
Keep `6141` as a swap candidate because it cleared all six probes.
The later search will use **1,490 MW across qualifying rival scenarios**
as its target. Scenarios with all nine rivals concentrated on one bus or
one corridor are diagnostic. The 15 approved buses are the initial search
pool. Corridor runner-ups are available for targeted swaps.

[Standalone and corridor mapping](../../analysis/week2/results/five_bus_prescreen/standalone_and_group_mapping.csv) ·
[Representative and runner-up results](../../analysis/week2/results/five_bus_prescreen/corridor_shortlist.csv) ·
[Six-probe results](../../analysis/week2/results/five_bus_prescreen/stress_probes.csv) ·
[Additional hub-heavy checks](../../analysis/week2/results/five_bus_prescreen/additional_hub_probes.csv) ·
[Run settings](../../analysis/week2/results/five_bus_prescreen/manifest.json) ·
[Reproduction script](../../analysis/week2/five_bus_prescreen.py)

## Five-bus portfolio search

### Why the physical selection model precedes joint evaluation

The binary model picks five of the 15 approved buses and caps delivered
load at 300 MW per selected bus. It maximizes the lowest modeled total
over the regional, shifted, and hub-heavy rival mixes. Each field has a
single vector of site awards for all 120 periods. For any hour that
cannot dispatch that vector, a load-shedding LP produces a constraint
that rules out the same infeasible combination of awards. The model
re-solves until the chosen awards fit every hour. We exclude the selected
five-bus set and repeat to get alternatives.

This stage can check physical headroom while keeping a fixed rival
background. The instructor evaluator then allocates capacity among all
ten teams, using its quadratic tie-break under congestion. The two
stages answer different questions, so the joint evaluation supplies
the acceptance result. Every rival field has nine 1,500 MW requests.
The 5 MW battery fields keep rival locations and bids fixed and add
20 MWh of energy capacity per team. If a team uses multiple sites, the
model divides the battery across the team's sites. The same-bus and
same-corridor nine-rival fields are diagnostic.

### The 49 qualifying rival scenarios and why we chose them

Each scenario had nine rival teams requesting 1,500 MW apiece. Our
request stayed fixed at five grid-only sites of 300 MW each. The first
13 fields covered strategies teammates might choose using bus rankings,
site counts, and different placements. The next 36 fields came from the
stress search. We kept them in the qualifying set so a later layout
would have to pass the same challenges as the layouts it replaced.

| Scenario family | Count | What changed and why |
| --- | ---: | --- |
| Top-ranked single sites | 4 | Nine rivals each took a different bus from the top nine by composite score or by standalone hosting capacity. Each placement was run with and without 5 MW / 20 MWh of storage per rival. This tests competition from teams using either published ranking and isolates the effect of batteries. |
| Five-site rivals | 3 | All nine rivals requested five 300 MW sites. We tested spread, shared-corridor, and overlapping placements to see how our split holds up if rivals also distribute their demand. |
| Mixed site counts | 3 | Three rivals asked for one 1,500 MW site each, three for two 750 MW sites each, and three for five 300 MW sites each. Spread, shared-corridor, and overlapping placements cover a class where teams make different siting choices. |
| Earlier line-siting cases | 3 | The regional, shifted, and hub-heavy mixes preserve a comparison with the team's earlier work and test how moving rivals changes which lines bind. |
| Direct single-bus challenges | 24 | One rival requested all 1,500 MW at one of 12 target buses while eight others used ranked single sites. We ran each placement with and without batteries. This tests whether competition at one location can cut a particular 300 MW site and whether storage changes the allocation. |
| Corridor challenges | 7 | Three rivals each requested 1,500 MW at different buses in one corridor, with six other rivals at ranked sites. These cases test shared transmission constraints even when rivals choose different buses from ours. |
| Three rivals copy a layout | 5 | Three rivals copied a five-site layout considered during the search, including the final layout in one case. The other six rivals used ranked single sites. This tests the risk that several teams independently choose a similar split. |
| **Total** | **49** | **13 initial cases and 36 stress cases.** |

- **Direct-challenge buses** were `1047`, `2011`, `2096`, `3041`,
  `3058`, `5015`, `5179`, `5262`, `5358`, `6254`, `7209`, and
  `8087`. On battery runs, all nine rivals received 5 MW / 20 MWh
  each, with their bids otherwise identical.
- **Corridor challenges** were centered on `3041`, `3058`, `5179`,
  `5262`, `5358`, `6254`, and `8087`.
- **Copy cases** used `1047/2011/2096/5015/7209`,
  `2011/3041/3048/6254/8155`, `2011/3048/3058/5015/8155`,
  `2011/3048/5262/8087/8155`, and `2011/5015/5179/5358/8155`.

We kept the three mixed-equipment holdouts out of the search and
opened them after freezing the bid. The three scenarios where all
nine rivals concentrate at one bus or in one corridor were diagnostic.
Together, those six cases bring the final evaluation to 55. The suite
measures performance across the defined placements and stress tests
without weighting them by their likelihood.

[Frozen scenario library with all rival bids](../../analysis/week2/results/five_bus_search/final-5358/scenario_library.json)

### First joint results and the first stress-driven change

The initial layout at `1047`, `2011`, `2096`, `5015`, and `7209`
received 1,500 MW against the nine distinct composite leaders, against
the nine distinct hosting-capacity leaders, and in the hub-heavy field.
The composite-top-five control received 1,282.896 MW in the first field.
The hosting-top-five control received 1,068.063 MW in the second field.
Both comparisons use matched rival inputs and all 120 periods.

Those first three fields did not reveal the risk at `1047`. When
one 1,500 MW rival moved to that bus, the initial layout fell to
**1,399.332 MW**. Replacing `1047` and `7209` with `3041` and the
corridor runner-up `6141` restored **1,500 MW in that same field**.
That field stayed in the qualifying set for the later layouts.

The next direct-overlap field put a 1,500 MW rival at `7209`. The
initial layout received **1,446.776 MW**, with the entire shortfall at
`7209`. The alternate using `6141` instead fell to **1,403.879 MW**,
with the entire cut at `6141`. This gave a reason to test swaps
outside that corridor, even when the rival did not share our bus.

Changing the archived five-site layout by replacing `7209` with
`2011` restored **1,500 MW** in the direct `7209` field and in the
five-site and mixed overlap fields. The new layout, `2011`, `3048`,
`5262`, `8087`, `8155`, reached **1,489.196 MW** against the
composite leaders, with all of the cut at `5262`. The battery-equipped
version of that rival field brought the award to **1,456.709 MW**.
A direct `8087` rival field gave the same layout **1,499.675 MW**
without rival batteries and **1,200 MW** with them. These cases motivate
the current two-site swaps instead of accepting the near pass without
batteries.

Replacing both `5262` and `8087` with `3041` and `6254` gave
**1,500 MW** against the battery-equipped composite leaders and in the
direct `8087` battery field. Three other replacements tested against
that direct battery field received only 1,200 MW. The revised candidate
at **`2011`, `3041`, `3048`, `6254`, and `8155`** moves forward
to the complete scenario check because it passed both of those fields.
These two results alone do not verify the full 1,490 MW target.

The direct challenge at `3041` exposed the next weak site. With a single
1,500 MW rival at that bus, the new layout received **1,335.619 MW**.
Adding 5 MW / 20 MWh of storage per rival at the same locations
reduced the award to **1,200.414 MW**. Both losses occurred at
`3041`. These fields stay in the qualifying suite when we nominate its
replacement. To limit repeated computation, the next swap screen uses
the instructor's allocation routine on the final 24-hour representative
day. This preview helps order replacements. Acceptance still requires
the full 120-hour joint evaluation.

On the **13 initial qualifying fields**, the archived five-site layout
received **1,500 MW in every field**. The composite and hosting
controls had minima of **900.410 MW** and **900.372 MW**, respectively.
The archived layout fell to **1,445.078 MW** in the later direct
`7209` challenge. This is why a comparison based on the initial fields
alone would give an incomplete view of the useful reserve layouts.

The layout containing `3041` received **1,500 MW** in all three
extreme diagnostics. It still fell to **1,386.845 MW** when three rivals
concentrated in the `8087` corridor and **1,416.344 MW** when three
concentrated in the `6254` corridor. The cut locations indicate which
problems the swap search needs to solve: `3041` under direct overlap,
and `3048` and `6254` under several corridor variants. We also
recorded one unresolved joint dispatch result in the field where three
rivals copied the layout. An unresolved result does not count as a
successful qualifying run.

The first replacement for `3041` was its corridor runner-up, `3058`.
The layout at `2011`, `3048`, `3058`, `6254`, and `8155` recovered
**1,500 MW** in both direct battery fields used to drive the swap.
It still received **1,357.816 MW** in the `8087` corridor challenge
and **1,403.031 MW** in the `6254` corridor challenge. The remaining
cuts were concentrated at `6254` and, in the first field, `3048`.
Replacing `6254` with either `5015` or `5063` recovered **1,500 MW**
in both corridor challenges and in the direct `3041` battery field.
Those layouts advanced to the next round of qualifying tests.

The new direct `3058` case cut both layouts at the shared site.
With `5015`, the layout received **1,419.954 MW** without batteries
and **1,200.413 MW** when the rivals added batteries. The `5063`
layout received **1,420.034 MW** without batteries. The base fields
alone missed this exposure. The next preview compares layouts that
avoid `3041`, `3058`, `6254`, and `7209`. It also challenges
each proposed site with a direct rival battery bid so the highest
scoring layout has to clear its own overlap checks before the more
expensive 120-hour evaluation.

The expanded preview evaluated 12 layouts against six existing problem
fields and five new direct battery challenges per layout, one at each
of its own sites. Seven layouts cleared 1,490 MW in every peak-day
preview. The two new layouts taken forward were **`2011`, `5015`,
`5179`, `5358`, `8155`** and **`2011`, `5015`, `5204`, `8082`,
`8155`**. The peak-day screen can reuse the same dispatch model when
layouts see an identical rival field. It sets the allocation of every
unused candidate bus to zero and uses the instructor's allocator for
the active sites. In seven checks, the reused model matched the
independent peak-day model within 0.02 MW, including cases where one
site lost nearly all 300 MW. Final allocation still comes from the
120-hour evaluator.

### How we reached the final five buses

1. **Use the binary model to generate starting layouts.** It selected
   five buses from the 15 corridor representatives using the physical
   forecasts. We compared those proposals with the archived five-site
   layout and the two top-five controls. The first joint results were
   useful for choosing which layouts to stress next. Even the archived
   control earned 1,500 MW in all 13 initial fields, then fell to
   1,445.078 MW when a rival targeted `7209`.
2. **Use the shortfall locations to guide swaps.** Direct and corridor
   tests identified repeat cuts around `1047`, `7209`, `3041`,
   `3058`, and `6254`. Replacing a cut site could recover the full
   award in one field and expose a different site to the next field.
   We kept those fields and used the remaining cuts to choose the
   next swaps.
3. **Keep strong sites and reopen the wider screened pool.** The
   final layout retained `2011` and `5015` from the initial trial
   and added `5179`, `5358`, and `8155` from the wider screened
   pool. An expanded peak-day preview tested 12 layouts against six
   earlier problem fields and five direct battery challenges at
   each layout's own sites. Seven cleared all 11 previews, including
   the final layout. This gave us evidence about the five buses
   working together under both inherited and new challenges.
4. **Select by the worst full-horizon award.** The final layout
   returned valid joint results at **1,500 MW in all 49 qualifying
   scenarios**. That is the highest possible worst-case award for a
   1,500 MW request. The alternative at
   `2011/5015/5204/8082/8155` also reached 1,500 MW in completed
   qualifying cases, but its two direct `5179` cases lacked valid
   joint results in the comparison. We froze the verified layout
   before opening the three holdouts, which each also awarded
   1,500 MW. The stopping decision used that evidence and the
   1,490 MW acceptance rule. This conclusion applies to the defined
   scenario suite and the layouts we tested.

### Matched rival battery comparisons

In these pairs, rival site locations and requests were identical. The
second run gave each of the nine rivals 5 MW of battery power and
20 MWh of energy capacity. Each cell shows the baseline award followed
by the award with rival batteries, in MW.

| Layout | Composite-ranked rivals, our award | Composite-ranked rivals, class award | Hosting-ranked rivals, our award | Hosting-ranked rivals, class award |
| --- | ---: | ---: | ---: | ---: |
| `2011, 5015, 5179, 5358, 8155` | 1,500.000 → 1,500.000 | 14,165.505 → 14,195.309 | 1,500.000 → 1,500.000 | 12,758.684 → 12,791.146 |
| Composite top-five control | 1,282.896 → 900.410 | 13,696.591 → 13,726.127 | 1,358.575 → 1,200.379 | 12,651.648 → 12,684.756 |
| Hosting top-five control | 1,387.636 → 1,411.322 | 14,355.214 → 14,391.435 | 1,068.063 → 900.372 | 12,408.380 → 12,441.677 |
| Archived five-site control | 1,500.000 → 1,500.000 | 14,348.309 → 14,378.177 | 1,500.000 → 1,500.000 | 13,195.558 → 13,229.481 |

Rival batteries increased class service in all eight comparisons. The
effect on our award depended on the layout and rival locations. For
example, the composite control lost about **382.5 MW** against its
matching rival ranking while the class gained about **29.5 MW**.
The new candidate held 1,500 MW in both pairs. These four results give
evidence for advancing it to the remaining overlap and holdout cases.

### Verified five-site layout

The selected grid-only bid requests **300 MW each at `2011`, `5015`,
`5179`, `5358`, and `8155`**. It received the full **1,500 MW** in
all 49 qualifying fields and all three held-out fields, using the
instructor's ten-team evaluator across all 120 representative hours.

| Test set | Full awards | Minimum award (MW) |
| --- | ---: | ---: |
| Qualifying fields, including the cumulative direct, corridor, and battery challenges | 49/49 | 1,500 |
| Held-out balanced, PTDF-adoption, and rank-crowding fields | 3/3 | 1,500 |
| Diagnostics with nine rivals at `5033`, nine battery-equipped rivals at `5033`, and nine rivals in the same corridor group | 3/3 | 1,500 |

The bid and scenario set were frozen before the holdout runs. The
course CSV checker accepted the exact frozen file with five distinct
sites, no generators, and no storage. The placements reached the
1,500 MW ceiling in the tested qualifying fields and cleared the
1,490 MW acceptance target in every holdout. The result applies to
the rival scenarios in the recorded suite.

The standard numerical path returned individual fallback in both
direct `5179` cases. The verification bundle uses
Gurobi to solve the same class-service and quadratic tie-break
problems for those two cases, with identical checked bid CSVs and
the same 120-hour joint evaluator. A separate matched case against
the battery-equipped hosting leaders produced 1,500 MW for the
team with either solver. The two class awards differed by less than
0.001 MW. The provenance file records which solver produced each
qualifying result.

[Verified five-site bid](../../analysis/week2/results/five_bus_search/final-5358/verified_2011_5015_5179_5358_8155.csv) ·
[Acceptance and CSV audit](../../analysis/week2/results/five_bus_search/final-5358/verified_bid.json) ·
[All 55 scenario results](../../analysis/week2/results/five_bus_search/final-5358/matrix.csv) ·
[Frozen bid and scenario list](../../analysis/week2/results/five_bus_search/final-5358/frozen_2011_5015_5179_5358_8155.json) ·
[Qualification provenance](../../analysis/week2/results/five_bus_search/final-5358/provenance.json)

[Selection model](../../analysis/week2/five_bus_selector.py) ·
[Joint scenario runner](../../analysis/week2/five_bus_search.py) ·
[Result audit and exact CSV verification](../../analysis/week2/five_bus_audit.py) ·
[Peak-day swap screen](../../analysis/week2/five_bus_triage.py) ·
[Physical selection results](../../analysis/week2/results/five_bus_search/selector.json)

### Follow-up stress tests after freezing the bid

The frozen grid-only bid received **1,500 MW in all 15 additional scenarios**.
Each of the five buses received its full **300 MW in every case**. All 15 runs
produced valid ten-team joint results over the 120 representative hours, using
the same release and rules as the original validation. We checked that the
submitted CSV matched the frozen bid byte for byte in every run and that the
rival bids were distinct from the 55 archived scenarios.

The new suite tests whether plausible combinations of rival bids can reduce
our award. Every rival requested 1,500 MW in total. The scenarios combined
single-site and split bids, with at most two rivals sharing any bus and at most
1,500 MW of combined rival demand at a bus. For each of our buses, one rival
requested 1,500 MW directly at that bus and a second rival requested 750 MW
each at two distinct buses. The companion buses share the target's screening
corridor in four pairs. The `8155` pair tests bids across corridor groups.
Seven other rivals kept the same mix of single and split bids. Repeating each
field with 10 MW / 40 MWh of storage per focused rival lets us compare the
effect of adding storage at fixed siting and capacity requests.

| Direct overlap bus | Two companion buses | Our MW, grid-only → with storage | Class MW, grid-only → with storage |
| --- | --- | ---: | ---: |
| `2011` | `2017`, `5204` | 1,500 → 1,500 | 13,885.400 → 13,902.036 |
| `5015` | `5063`, `5350` | 1,500 → 1,500 | 13,820.320 → 13,839.971 |
| `5179` | `5260`, `8043` | 1,500 → 1,500 | 14,157.188 → 14,175.850 |
| `5358` | `5239`, `2096` | 1,500 → 1,500 | 14,270.275 → 14,289.167 |
| `8155` | `8082`, `8043` | 1,500 → 1,500 | 14,407.945 → 14,426.710 |

The other five fields combine overlap across multiple sites so that our
portfolio has to withstand simultaneous competition.

| Rival scenario | Reason for testing | Our MW | Class MW |
| --- | --- | ---: | ---: |
| Separate 1,500 MW bids at `2011` and `5358` | Two grid-only rivals compete directly against two of our sites. | 1,500 | 14,255.527 |
| Separate 1,500 MW bids at `5015` and `8155` | Two rivals compete at once, with 50 MW / 200 MWh of storage at `8155`. | 1,500 | 14,310.269 |
| Two five-site rivals copy four buses each | Their bids jointly overlap all five of our buses, with different fifth sites. | 1,500 | 14,301.756 |
| Three two-site rivals overlap `5179`, `5358`, and `8155` | Split demand and two 25 MW / 100 MWh batteries challenge three sites together. | 1,500 | 13,866.754 |
| Three split rivals overlap all five buses and add local supply | One rival adds 150 MW of generation and 25 MW / 100 MWh of storage. A second adds 30 MW / 120 MWh of storage. | 1,500 | 13,826.050 |

The lowest class award came from the grid-only `5015` case. The class
received **13,820.320 MW of 15,000 MW** requested, leaving **1,179.680 MW**
unallocated while we received all 1,500 MW. Rival storage increased the
class award in each matched pair, and our award stayed at 1,500 MW.
The follow-up supports retaining the frozen bid across the modeled rival
fields.

[Exact rival bids](../../analysis/week2/results/five_bus_search/followup-15/scenario_library.json) ·
[All 15 results](../../analysis/week2/results/five_bus_search/followup-15/matrix.csv) ·
[Per-bus awards and bid audit](../../analysis/week2/results/five_bus_search/followup-15/followup_summary.json) ·
[Follow-up runner](../../analysis/week2/five_bus_followup.py)

### Batteries installed by rivals on shared buses

The frozen bid received **1,500 MW in all 14 new battery scenarios**. All five
sites received 300 MW in every run. The ten-team evaluator used the same 120
representative hours and rules as the previous round of tests. The evaluated
CSV matched the frozen bid byte for byte in each scenario.

- **Small batteries on shared buses, six cases.** We put one 5 MW / 20 MWh
  battery at each directly challenged bus in turn. In the sixth case, two
  five-site rivals that each reuse four of our buses put their batteries at
  `5015` and `8155`, respectively. Rivals whose bids do not share our buses
  remain grid-only. This tests the effect of storage at the sites that compete
  for our award while holding other rival bids fixed.
- **Large batteries, eight cases.** Four placements each get a 100 MW / 400 MWh
  and a 200 MW / 800 MWh version. The direct bids at `5015` and `5179` test
  one concentrated rival at a time. `5015` had the lowest class-wide award
  in the previous follow-up. The two other placements put two batteries in
  the same field, either with separate 1,500 MW rivals at `2011` and `5358`
  or with the two five-site rivals at their `5015` and `8155` sites. Together
  these patterns put a large battery on each of our buses in at least one case.

Each row below reuses a previously evaluated grid-only rival layout. The team
locations and MW requests stay fixed across the row, so the comparison measures
the effect of adding or resizing rival storage. The table shows **class-wide
awards in MW**. Our award was 1,500 MW in every listed run.

| Rival layout and equipped buses | Grid-only control | 5 MW each | 100 MW each | 200 MW each |
| --- | ---: | ---: | ---: | ---: |
| Direct bid at `2011` | 13,885.400 | 13,890.330 | | |
| Direct bid at `5015` | 13,820.320 | 13,825.181 | 13,917.525 | 14,014.805 |
| Direct bid at `5179` | 14,157.188 | 14,161.766 | 14,248.449 | 14,339.446 |
| Direct bid at `5358` | 14,270.275 | 14,274.801 | | |
| Direct bid at `8155` | 14,407.945 | 14,412.603 | | |
| Two single-site bidders at `2011` and `5358` | 14,255.527 | | 14,444.687 | 14,633.435 |
| Two five-site rivals with batteries at `5015` and `8155` | 14,301.756 | 14,311.154 | 14,489.719 | 14,677.229 |

The class award increased in all 14 comparisons. The largest increase was
**377.908 MW** with a 200 MW battery at each of `2011` and `5358`. Our five
sites still received 300 MW each in that case. None of the modeled battery
placements reduced our award.

[Exact rival bids](../../analysis/week2/results/five_bus_search/rival-storage-14/scenario_library.json) ·
[All 14 results](../../analysis/week2/results/five_bus_search/rival-storage-14/matrix.csv) ·
[Per-bus awards and bid audit](../../analysis/week2/results/five_bus_search/rival-storage-14/followup_summary.json) ·
[Rival storage runner](../../analysis/week2/five_bus_rival_storage.py)

### Rivals with on-site generation and large batteries

The battery-only study above established that the five-bus bid received
**1,500 MW in all 14 cases**, including eight cases with 100 MW or 200 MW
batteries. The follow-up adds generation to those eight large-battery bids
and runs four additional variants with larger generators. Each hybrid case
keeps the earlier rival sites, connection requests, and battery sizes fixed.
Only the rivals sharing our buses receive equipment, with one generator
co-located with each prior battery. This isolates the addition of generation.

| Hybrid rival pattern | Equipped sites | Generation per equipped site | Battery per equipped site | Cases |
| --- | --- | ---: | ---: | ---: |
| Single 1,500 MW rival at `5015` | `5015` | 150 or 300 MW | 100 or 200 MW | 4 |
| Single 1,500 MW rival at `5179` | `5179` | 150 MW | 100 or 200 MW | 2 |
| Separate 1,500 MW rivals at `2011` and `5358` | `2011`, `5358` | 150 or 300 MW | 100 or 200 MW | 4 |
| Two five-site rivals each reuse four of our buses | `5015`, `8155` | 60 MW on a 300 MW site | 100 or 200 MW | 2 |

The generator sizes cover 10% and 20% of the equipped site's requested load.
The 20% variants are close to the 97 MW installed on our 500 MW Week 1
Submission 1 site. The 100 MW batteries have 400 MWh of energy capacity, and
the 200 MW batteries have 800 MWh. The study includes both a direct challenge
at `5015`, the most constrained class-wide case in the earlier grid-only
follow-up, and simultaneous overlap at multiple buses. The course allocator
counts behind-the-meter generation against the site's grid request and models
battery charging and discharging across the representative days. [Week 1 bid](../../submissions/week1/team07_week1_sub1.csv) ·
[Course allocation rules](https://github.com/MhaoMou/ercot-connection-game/blob/7a402e772a10d018755f866f45c4112f04b0ce3a/docs/OFFICIAL_EVALUATION.md#site-allocation-and-failure-isolation)

**All 12 hybrid runs awarded us 1,500 MW.** Each bus received its full 300 MW.
Every run produced a valid ten-team result across all 120 representative hours
and used the exact frozen grid-only CSV. The class accepted more total load in
each hybrid run than in its matched battery-only control.

| Equipped rival sites | Generation per site | Class MW with 100 MW batteries | Class MW with 200 MW batteries |
| --- | ---: | ---: | ---: |
| `5015`, single-site rival | 150 MW | 14,063.408 | 14,160.613 |
| `5015`, single-site rival | 300 MW | 14,209.215 | 14,306.420 |
| `5179`, single-site rival | 150 MW | 14,384.945 | 14,475.942 |
| `2011` and `5358`, separate single-site rivals | 150 MW each | 14,727.483 | 14,915.579 |
| `2011` and `5358`, separate single-site rivals | 300 MW each | 15,000.000 | 15,000.000 |
| `5015` and `8155`, separate five-site rivals | 60 MW each | 14,602.235 | 14,789.719 |

The lowest class award was **14,063.408 MW** when the direct rival at `5015`
added 150 MW of generation and a 100 MW battery. The class left **936.592 MW**
unallocated, while our five sites were fully served. When separate rivals at
`2011` and `5358` each added 300 MW of generation, the evaluator served the
entire 15,000 MW class request with either tested battery size. Across the
14 battery-only runs and the 12 hybrid runs, **all 26 modeled cases** gave us
the full 1,500 MW.

[Battery-only results](../../analysis/week2/results/five_bus_search/rival-storage-14/matrix.csv) ·
[Exact hybrid rival bids](../../analysis/week2/results/five_bus_search/rival-hybrid-12/scenario_library.json) ·
[All 12 hybrid results](../../analysis/week2/results/five_bus_search/rival-hybrid-12/matrix.csv) ·
[Per-bus awards and bid audit](../../analysis/week2/results/five_bus_search/rival-hybrid-12/followup_summary.json) ·
[Hybrid scenario runner](../../analysis/week2/five_bus_rival_hybrid.py)
