# Post Week Two Submission Two Analysis

The 6161 simulations anticipated our full award and the risk of losing on
score even at full service. No saved case reproduced the actual combination
of class allocation, score distribution, three-way tie, and rival locations.
The largest miss was the amount of new grid-dependent load the class served.

## Observed result

Team 07 received the full 1,500 MW at bus 6161 with a 1,500 MW / 6,000 MWh
battery and zero new local generation. We scored $52.690B and tied for
second with two teams. The class received 12.66 GW out of 15 GW requested
(84.4%). The top, median, and bottom Submission 2 scores were $53.215B,
$44.762B, and $7.467B. Our Week 2 total was $107.480B, tied for first with
two teams. These values come from the instructor's announcement and our
private feedback.

Subtracting the revised Submission 1 totals from the rounded SVG bus
tooltips gives approximately 12,657.2 MW of new awarded load and 3,700.0 MW
of new local generation across 136 buses. Their difference is 8,957.2 MW of
new grid-dependent load before battery dispatch. The map aggregates teams
by bus and leaves storage capacities and team ownership unknown.

## How close the tests came

The original saved set combines 54 initial scenarios, 100 expanded
scenarios, and 32 three-site stress scenarios. The broader comparison adds
40 targeted tests, 120 randomized fields, and two controls, for 348
distinct cases evaluated at 6161.

| Observed outcome | Original 186 | All 348 |
| --- | ---: | ---: |
| Team 07 received the full 1,500 MW | 186 | 338 |
| Team 07 received the full award with exactly one rival scoring higher | 26 | 80 |
| Winner scored $53.215B at the published precision | 0 | 24 |
| Team 07 received the full award and tied for second with two rivals at the published precision | 0 | 1 |
| Maximum class grid-dependent award before battery dispatch | 8,107.6 MW | 8,665.1 MW |

The comparison treats awards within 0.01 MW of 1,500 MW as full and compares
scores rounded to $1M for ties. The 24 matching winning scores all came
from randomized cases with a winner awarded about 1,500 MW, zero local
generation, and about 1,125 MW of four-hour storage power. That equipment
combination costs $525M less than Team 07's 1,500 MW battery and reproduces
the official winning score. The real winner's equipment remains inferred.

| Saved case | What matched | Where it differed |
| --- | --- | --- |
| `R014_anywhere` | Our full award and second place, a $53.215B winner, and a $7.461B low score within $6M of the official low. | The $39.916B median was $4.846B below the official median. Team 07 held second place alone. |
| `R017_corridor` | Our full award and one rival ahead with two rivals tied with us to the published precision. | The $53.946B winner scored $731M above the official winner. |
| `expanded__exp_binding_branch_neighborhood_09` | Class award was 12,657.5 MW, within 0.3 MW of the SVG reconstruction. | Local generation was 5,986.0 MW, about 2,286 MW above the SVG reconstruction. Our score ranked first. |

The real class's pre-battery grid-dependent award exceeded the highest
modeled value by about **850 MW** in the original 186 and **292 MW** across
all 348. The closest location match captured only **27.5%** of the observed
rival awarded MW at the same buses. That share sums the smaller of the
observed and modeled rival awards at each bus, then divides by the
observed rival total. Team 07's own 1,500 MW is removed from both sides.
The near-exact match on gross award therefore masked a materially different
mix of buses and local generation.

The $7.467B bottom score is consistent with heavy curtailment. With zero
equipment cost it takes about 204.4 MW of awarded load to earn that score.
The lowest scorer also needed at least approximately $54.606B in Submission
1 to reach the $62.073B Week 2 class minimum. These bounds constrain a
plausible rival reconstruction while leaving the actual private bids open.

## Local evidence

- The per-bus SVG reconstruction is stored at `analysis/week2/public_results/new_installations_by_bus_w2s2_from_svg.csv`.
- The paired campaign summary is stored at `runs/week2-s2-single-battery1500/comparison_6197_vs_6161_all_sets.csv`. The 6161 case JSON files in the saved, gap, randomized, and control runs contain the full class scores and site awards used for this comparison.
