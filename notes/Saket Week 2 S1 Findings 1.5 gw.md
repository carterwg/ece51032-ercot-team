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
[Equipment sweep](../analysis/week2/5033_equipment_sweep.csv) ·
[Equal-battery dispatch](../analysis/week2/5033_equal_battery_stress.json)

## Battery-equipped rivals at bus 5033

With nine rivals each bidding 1,500 MW and **5.5 MW / 22 MWh** of storage at
`5033`, the smallest battery tested that gave us a full **1,500 MW**
award was **84.4 MW / 337.6 MWh** with zero local generation. The score was
**$54.6717B**. A battery of **84.3 MW / 337.2 MWh** gave us **1,499.835 MW**,
and **85 MW / 340 MWh** gave us **1,500 MW**. Crossing the evaluator's
near-full threshold accounts for the final 0.165 MW jump.
[Battery sizing results](../analysis/week2/5033_battery_equipped_rivals.json)

When all ten teams requested **85 MW / 340 MWh**, each received about
**808.40 MW**. If the nine rivals can match our battery size and all bids stay
at `5033` without local generation, the daily cycling requirement bounds
the equal share at about **808.48 MW per team**. In the tightest representative
day the bus can import about **8,084.84 MW** on average, and batteries return to
their starting charge at the end of that day.
[Matched-battery result and daily bound](../analysis/week2/5033_battery_equipped_rivals.json)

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

[Split results](../analysis/week2/results/site_split/matrix.csv) ·
[Transmission checks](../analysis/week2/results/site_split/transmission_check.json) ·
[Reproduction script](../analysis/week2/site_split_stress.py)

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

[Verified bids](../analysis/week2/results/line_siting/verified_bids.csv) ·
[Line screen](../analysis/week2/results/line_siting/lines_by_field.csv) ·
[Signed PTDFs](../analysis/week2/results/line_siting/signed_ptdf.csv) ·
[Reproduction script](../analysis/week2/line_siting.py)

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

[Threshold calculations](../analysis/week2/results/line_siting/b02389_thresholds.json) ·
[Verified 50 MW adjustment](../analysis/week2/results/line_siting/verified_50mw_shift.json) ·
[Reproduction script](../analysis/week2/line_threshold.py)
