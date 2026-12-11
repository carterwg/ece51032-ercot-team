# Week 1 Submission 2 rival reconstruction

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
