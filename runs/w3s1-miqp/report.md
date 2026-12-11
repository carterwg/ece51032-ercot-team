# W3S1 minimum-bill siting — fixed rival awards

**Status:** iteration 1 sensitivity refresh. No final recommendation recorded.

**Checked fallback, not the final selection:** 5358×650, 6292×325, 6197×225, 6254×125, 6102×100, 7080×75 MW. The fixed-award mean bill was $1.7341B. It passed the three unrestricted crowding cases and the course CSV checker. [CSV](awarded_study/fallback.csv) · [Evidence](awarded_study/fallback.json).

Team 07 must receive its full 1,500 MW. Rival sites are held at the MW awarded by the full course evaluator against finalist B (A in the three documented exceptions). Assets are scaled using the course evaluator's site fractions, not simply clipped to the new connection rating. The three predecessor copier fields retain their original full rival awards. Realistic and one-crowd fields are not excluded for having class awards below 15 GW.

**Scope:** This is conditional on the frozen rival awards. A layout that changes rivals' allocations can have a different bill or rank under a fresh full allocation. The robustness gate is the exception and reruns the unrestricted allocation against the targeted rival bids. None of these simulated fields are observed instructor competition results.

W3S1 uses the instructor's 1,500 MW release and matching $5,000/MWh settlement cap. The separate repository team config specifies 500 MW, under which this 1,500 MW bid is not valid. Nothing was uploaded or pushed.

## Field validation and weighting

The comparison checks the replay bill against the exact source run on the same A or B bid. B has no resolved source bill for the three A-run fields, so the A replay is the validation control there and B's fixed-award outcome is recorded separately. A field needs a control match within 1%. The weighted ensemble retains original priors, renormalized only over usable extraction outcomes.

| Field | Control | Rival award MW | Source bill $M | Replay bill $M | Error % | B fixed bill $M or status | Weight |
|---|---|---:|---:|---:|---:|---|---:|
| C1-301-nbr-5279 | B | 10131.58 | 1728.808 | 1,728.808 | -0.0000 | 1,728.808 | 0.0169 |
| C1-301-nbr-6056 | B | 8822.80 | 1724.427 | 1,724.427 | 0.0000 | 1,724.427 | 0.0169 |
| C1-301-nbr-6292 | B | 10451.53 | 1729.169 | 1,729.169 | -0.0000 | 1,729.169 | 0.0169 |
| C1-302-nbr-5279 | B | 10379.38 | 1749.827 | 1,749.827 | -0.0000 | 1,749.827 | 0.0169 |
| C1-302-nbr-6056 | B | 10213.23 | 1772.709 | 1,772.709 | -0.0000 | 1,772.709 | 0.0169 |
| C1-302-nbr-6292 | B | 10401.35 | 1750.085 | 1,750.085 | 0.0000 | 1,750.085 | 0.0169 |
| C1-305-nbr-5279 | A | 12177.81 | 1739.745 | 1,739.745 | -0.0000 | unresolved | 0.0169 |
| C1-305-nbr-6056 | B | 11455.71 | 1725.892 | 1,725.892 | -0.0000 | 1,725.892 | 0.0169 |
| C1-305-nbr-6292 | B | 11977.96 | 1725.641 | 1,725.641 | 0.0000 | 1,725.641 | 0.0169 |
| C1-310-spread-r5 | B | 12277.16 | 1726.266 | 1,726.266 | -0.0000 | 1,726.266 | 0.0169 |
| C1-310-spread-r6 | B | 11940.65 | 1721.846 | 1,721.846 | 0.0000 | 1,721.846 | 0.0169 |
| C1-311-spread-r5 | B | 11587.97 | 1722.138 | 1,722.138 | -0.0000 | 1,722.138 | 0.0169 |
| C1-311-spread-r6 | B | 10963.87 | 1722.747 | 1,722.747 | 0.0000 | 1,722.747 | 0.0169 |
| C1-313-spread-r5 | B | 10605.41 | 1725.401 | 1,725.401 | 0.0000 | 1,725.401 | 0.0169 |
| L0-0 | B | 13500.00 | 1731.582 | 1,731.724 | 0.0082 | 1,731.724 | 0.2542 |
| L1-301 | A | 9230.73 | 1719.704 | 1,719.704 | -0.0000 | infeasible | 0.0763 |
| L1-302 | B | 10389.11 | 1756.096 | 1,756.096 | -0.0000 | 1,756.096 | 0.0763 |
| L1-305 | A | 12153.94 | 1737.637 | 1,737.637 | 0.0000 | unresolved | 0.0763 |
| L1-310 | B | 12434.67 | 1725.748 | 1,725.748 | -0.0000 | 1,725.748 | 0.0763 |
| L1-311 | B | 11607.43 | 1719.624 | 1,719.624 | 0.0000 | 1,719.624 | 0.0763 |
| L1-313 | B | 10266.36 | 1728.832 | 1,728.832 | 0.0000 | 1,728.832 | 0.0763 |
| L3-1014-crowding-replay-full-bid-copies | B | 13500.00 | 1742.209 | 1,742.209 | -0.0000 | 1,742.209 | 0.0169 |
| L3-1015-crowding-diversified-full-bid-copies | B | 13500.00 | 1739.911 | 1,740.108 | 0.0113 | 1,740.108 | 0.0169 |
| L3-1107-crowding-heavy-storage-full-bid-copies | B | 13500.00 | 1735.104 | 1,735.381 | 0.0159 | 1,735.381 | 0.0169 |

Follow-up B-only feasibility checks in two A-controlled fields used a separate minimum-nodal-slack LP. C1-305-nbr-5279 was infeasible on day 5, L1-305 was infeasible on day 5.

**Extraction outcomes excluded** — C1-313-spread-r6 (fail).

## Exact fixed-award comparison

Historical head-to-head means were A $1.748B and B $1.733B, on different sets or weights. The table below uses the corrected ensemble. A subset mean is labeled by its probability coverage and is not eligible for selection. Ranks and gaps include rival equipment costs using the course scorer.


### Other checked layouts

| Layout | Bus×MW | Bill $M | Rank points | Mean rank | P(1st) % | Worst rank | Mean gap to top $M | Coverage % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| bc24c8065e0724 | 5358×850, 6292×450, 6197×200 | 1,743.296 | 4.895 | 1.623 | 50.0 | 4 | 8.068 | 96.6 |
| 610d7e82a3f317 | 5358×750, 7209×400, 6197×350 | 1,732.699 | 4.959 | 1.235 | 80.6 | 3 | 8.066 | 83.1 |
| 31935b99657475 | 3041×275, 8071×150, 1047×125, 6197×100, 6254×100, 7018×100, 7042×100, 7076×100, 8057×100, 8067×100, 1033×50, 3018×50, 3082×50, 6102×50, 7186×50 | 1,733.127 | 4.976 | 1.647 | 37.6 | 3 | 1.444 | 72.0 |
| 26b3bb74031bab | 5358×650, 6292×325, 6197×225, 6254×125, 6102×100, 7080×75 | 1,734.058 | 4.983 | 1.212 | 80.5 | 3 | 3.282 | 100.0 |
| c04bf33f6bf35d | 3041×200, 1047×150, 6197×150, 6254×150, 6292×125, 7076×125, 8071×125, 8057×100, 8067×100, 6102×75, 1048×50, 7079×50, 7080×50, 7081×50 | 1,721.312 | 5.000 | 1.127 | 87.3 | 2 | 2.351 | 100.0 |

## MIQP and exact-bill trajectory

The corrected finite-difference direction adds MW to the probed bus and removes the same MW proportionally from Team 07's reference sites. This keeps own load at 1,500 MW in tightly allocated scenarios. Probes try 100, 50, 25, then 10 MW, redispatching rival storage and generation. Unavailable columns are logged and, on refresh, keep their previous estimates. Refreshes cover the price-screen corridors of changed sites. All prices are clipped at the course settlement bounds. Reference LMPs and exact bills use the course dispatch and scorer. A candidate that cannot dispatch at 1,500 MW with the fixed rivals is rejected, never reallocated.

Applied 35 dispatch-derived feasibility cuts across runs. Acceptance requires a strict $2M exact-bill improvement on all scenarios with full own service. The 25 MW granularity, 50 MW minimum, H/1.3 site cap and configured K limits remain in force.

Performed 5 reference repair attempts because a raw starting layout did not meet joint fixed-award feasibility. Details are in the campaign state.

## Diagnostics

- discarded inconsistent numerical feasibility certificate for C1-310-spread-r6
- discarded inconsistent numerical feasibility certificate for C1-310-spread-r6

[Campaign state](awarded_study/campaign.json) and `awarded_study/exact/` record individual field results, leading rivals, rank and score margins.
