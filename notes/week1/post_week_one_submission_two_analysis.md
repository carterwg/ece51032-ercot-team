# Post Week One Submission Two Analysis

## Official upload and result

Team 07 uploaded one 500 MW site at bus 5131 (Belton), with 500 MW of
local generation and no battery. Its allocation factor was 1.0000.
The archived file preserves the bytes of the supplied official upload.
[Team 07 submission CSV](../../submission_archive/week_1_submission_2/team07_week1_sub2.csv)

| Published measure | Result |
| --- | ---: |
| Submission 2 award | 500 / 500 MW |
| Submission 2 score | $17.023B |
| Submission 2 rank | 1 of 10, tied with seven other teams |
| Submission 2 class median and best | Both $17.023B |
| IT value | +$30.763B |
| Site cost | −$12.500B |
| Generator capital cost | −$1.000B |
| Generator operating cost | −$0.240B |
| Grid energy charge | $0 |
| Submission 1 score as released | $17.930B |
| Week 1 total and rank | $34.953B, 2 of 10 |
| Week 1 class median and best | $34.023B and $35.234B |

These figures come from Team 07's private Round 1 Submission 2 feedback.
The generator operating cost in that feedback is the reference for
interpreting this historical round.

## Bus results from the SVG

The map shows cumulative awarded data-center load. It shows 1,250 MW at
5131, where the official S1 CSV shows 250 MW, and it still shows 500 MW at
6141, our S1 site. Subtracting the official S1 load at each bus and
rounding each difference to the map's 0.1 MW precision yields **4,400.0 MW
of new award across 47 buses**. Bus 5131 gained 1,000 MW, including our
confirmed 500 MW. Other additions were 25 × 20 MW, 12 × 100 MW,
4 × 125 MW, 3 × 200 MW, and one each of 250 MW and 350 MW.

The SVG tooltips report load. They leave generator capacity, storage,
and net grid demand unknown, so those CSV fields are blank. Areas come
from the S1 CSV where it covers the bus. The CSV sums the reconstructed
bus awards after rounding each difference. The raw subtraction of the
rounded map total and more precise S1 total gives 4,395.414 MW because
many unchanged buses were rounded down on the map.
[W1S2 bus reconstruction](../../submission_archive/week_1_submission_2/new_installations_by_bus_w1s2_from_svg.csv) ·
[Official W1S1 bus totals](../../analysis/w1s1_public_reconstruction/new_installations_by_bus_w1s1.csv)

## One nine-rival interpretation

The strongest location fingerprint is the **25 × 20 MW** addition. Its
25 buses exactly match the buses with 1 MW of generation in the S1 public
CSV, attributed in our S1 reconstruction to that round's highest-scoring
rival. A move from 1 MW to 20 MW of generation at each site would let the
team repeat its siting and fully back its 500 MW of load. Its modeled
S1 score of $18.211B plus the $17.023B tied score also reproduces the
published $35.234B Week 1 best.
[W1S1 reconstruction](../../analysis/w1s1_public_reconstruction/results/s1_baseline.json)

The eight-way S2 tie is consistent with our bid and seven rivals receiving
500 MW each with generation sized to load and the same per-MW operating
cost as Team 07. Under that assumption, 4,000 MW belongs to the tied
teams and the remaining two share about 400 MW. This table gives one
complete assignment of the observed load. The individual assignments
and fuel costs are hypotheses. They have not been verified through an
official joint dispatch replay.

| Hypothetical rival | Awarded sites in one map-consistent assignment | Assumed equipment and score |
| --- | --- | --- |
| 1 | 500 MW at 5131, in addition to Team 07's 500 MW | 500 MW generation, no battery. $17.023B at Team 07's per-MW cost. |
| 2 | All 25 buses with 20 MW additions, reusing the S1 footprint | 20 MW generation per site, no battery. $17.023B at the same cost. |
| 3 | 125 MW each at 2113, 5295, 6075, and 7346 | 125 MW generation per site, no battery. $17.023B at the same cost. |
| 4 | 250 MW each at 6038 and 5358 | 250 MW generation per site, no battery. $17.023B at the same cost. |
| 5 | 200 MW each at 2127 and 7095, and 100 MW at 5358 | Generation equals load, no battery. $17.023B at the same cost. |
| 6 | 200 MW at 8155, and 100 MW each at 5021, 5047, and 5196 | Generation equals load, no battery. $17.023B at the same cost. |
| 7 | 100 MW each at 5236, 5451, 6045, 6107, and 6234 | Generation equals load, no battery. $17.023B at the same cost. |
| 8 | 100 MW each at 6333 and 6342 | A larger grid-dependent bid cut to 200 MW is plausible. With zero equipment cost, the award scores about $7.305B. |
| 9 | 100 MW each at 7422 and 8067 | Same illustrative 200 MW outcome. The actual split and bottom two scores are unknown. |

One assignment of S1 scores also fits the weekly standings. If the S1
second-place candidate with an estimated $18.063B and the S1 non-submitter
take the two lower S2 scores, the ten-team Week 1 median is about $34.023B,
and Team 07 places second. Several
assignments may fit. The actual private rival CSVs and the two lower
S2 scores would be needed for a stronger identification.
