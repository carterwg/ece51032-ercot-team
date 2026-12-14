# Week 3 Submission 1: final report and submission note

December 10, 2026 · team07

## 1. Submission

| Bus | MW | Equipment | Standalone hosting (worst period) |
|---|---:|---|---:|
| 5358 (Riesel, North Central) | 850 | none | 6,882 MW |
| 6292 (South Central) | 450 | none | 6,557 MW |
| 6197 (San Antonio) | 200 | none | 4,125 MW |
| **Total** | **1,500** | grid-only | every site has at least 1.3× margin |

- **File:** `submissions/week3/team07_week3_sub1.csv`, identical to `runs/w3s1-headtohead/recommended.csv`.
- **Validation:** the course checker `ercot-game-check-csv` accepts it (`recommended_check.txt`).
- **Status:** not uploaded yet. The upload is done by hand before 11:59 PM Eastern.

**Why this bid.** S1 is a bill contest: in a W2S1-like class, every team that requests 1,500 MW usually gets it. A full award is worth about $54.8B before costs, and every MW cut costs about $35M of score. So we chose the cheapest bill we could find that never gets cut in any plausible field.

Across 90+ exact 120-hour fields, A was the only bid tested that never lost load outside fields with three 1,500 MW rivals stacked on one bus. Its bill is about $20–25M per field above the cheapest bids. Those bids each lost $3–8B when a single rival landed nearby.

## 2. The optimization problem

**Decision.** Place our 1,500 MW over buses b:
- x_b ≥ 0 is the MW at bus b, and y_b ∈ {0,1} says whether bus b has a site.
- Grid-only: no battery or generator, α = 1.

**Constraints.**
- Σ_b x_b = 1,500.
- x_b ≤ y_b · H_b / 1.3, where H_b is the worst-period standalone hosting.
- x_b ≥ x_min · y_b, with x_min = 100 MW.
- Σ_b y_b ≤ K, the number of sites in the family.

**Uncertainty.** The rival class is unknown, so we use a set of rival fields s ∈ S:
- W2S1 replay and its variants
- realistic random classes
- crowding and copier fields

**Score in field s.**

  Score_s(x) = IT value(award_s(x)) − Bill_s(x) − SiteCost(x)

  Bill_s(x) = Σ_t w_t Σ_b λ_{b,t,s}(x) · x_b, with LMPs from the course DCOPF over 120 hours (capped at $5,000/MWh) and scaled to a ten-year bill.

**Robust objective (what we actually solved).**

  min_x max_{s∈S} [ Bill_s(x) − min_{x'} Bill_s(x') ]   subject to   award_s(x) ≥ 1,499 MW for every s ∈ S

In words: be fully served in every field, and among the bids that are, minimise the worst-case bill regret.

**Two ways we solved it.**

1. **Brute-force screening and tournament (this produced A).** award_s and λ are not closed-form; they come from the evaluator's allocation and DCOPF. So we enumerated structured layouts, scored them on fast proxies, and **cut** losing layouts round by round. Only survivors went to the exact 120-hour evaluator. See Section 3.
2. **MIQP surrogate (Codex, used as a cross-check).**
   - LMPs are linearised around the replay, λ ≈ λ⁰ + Γ·m.
   - Γ is an LMP-sensitivity matrix from finite differences, inside a trust region.
   - Rivals are held at the awards the full evaluator gave them in each field. This was your choice ("Fix rivals at their actual awards"), because assuming α = 1 for every rival made 21 of 25 fields infeasible.
   - It ran as deterministic per-field runs followed by a min–max regret choice.
   - Its robust pick was F (5358×400, 6102×300, 1048×250, 6067×225, 7080×225, 6292×100), and the cheapest layout it found was G.
   - On the full evaluator both lost load when one rival landed near one of their small sites, so the surrogate's lower bill is not robust.
   - Lesson: with rivals frozen, the surrogate cannot see a rival moving next to us. That blind spot is exactly what cut F and G.

## 3. How we reached A (the brute-force search)

1. **Phase 0, bus screen.** We screened all 1,071 buses over 120 hours of the W2S1 replay. For each bus we measured:
   - standalone hosting (kept only if at least 1.3× the site size)
   - the base purchase-weighted LMP λ⁰
   - own-load sensitivity dλ/dMW at 100, 500, 1,000 and 1,500 MW
   - crowd sensitivity when 1,500 MW of rival load lands on, next to, or across the same area
   - PTDF corridor clusters (correlation below 0.5 on binding lines means a different corridor)
   - public visibility in the W2 results maps

   Each bus then got an expected-bill score.
2. **Families.** We built layouts from the bus ranking in seven families:
   - single site
   - 2×750 MW
   - 3×500 across regions, and 3×500 in one region as a control
   - 5×300 MW
   - anchor plus small sites
   - cheap-bus swarms

   Equipment was limited to tie-break sizes of 0, 1 or 5 MW of battery.
3. **Exact sweep and calibration.**
   - The reconstructed W2S1 class (`runs/week2-s2-repeat-battery/reconstructed-w2s1-inputs`) got the full 15 GW in W3 mode. Our W2S1 bid paid $1.786B there.
   - Cheap layouts failed early:
     - the 1047/1071/7079 split paid only $1.695B, but fell to about 1,000 MW when a rival sat on the same bus
     - the 6062/7209 750/750 split lost most of its load in a same-bus stress test
4. **Tournament (first cut).**
   - We ran 55 layouts × 14 rival draws on a grid-only allocation proxy over sampled hours.
   - The West Texas and cheap-swarm layouts were cut.
   - High-hosting anchors survived: 6292×1000, 3048×500, and 5358×750, each with small 7209 and 6197 blocks.
5. **40-field round (second cut).**
   - 8 layouts were run, with one rival site per corridor of ours placed before the targeted crowding.
   - Layouts with a 7209 block showed occasional losses.
6. **100-field holdout per finalist:** 50 realistic fields, 30 same-region crowding fields and 20 two-copier fields. A layout counts as full if it keeps at least 1,499 MW.
   - 6292×1000 / 7209×300 / 6197×200 cleared only **2/30** same-region fields.
   - Dropping 7209 gave **A = 5358×850 / 6292×450 / 6197×200**, which cleared **50/50, 27/30 and 20/20**.
   - That cost about $4M more per field in bill and had the best weighted rank-point estimate (7.40).
7. **Final gates.**
   - Exact 120-hour runs: A got 1,500 MW and ranked 2nd in all five baseline fields.
   - With two copiers on 5358 it still got 1,500 MW and ranked 2nd.
   - The course batch, allocation and scoring tests passed 58/58, and the checker accepted the CSV.

**Meaning of "cut".** We used the word in two senses:
- A *layout cut* removes a layout from the search when it loses in a round.
- An *award cut* is a field where our award is below 1,499 MW.

Evaluator timeouts and DCOPF failures were always recorded as unresolved, never as cuts or as passes.

## 4. Stress tests and logic checks after choosing A

All of these used the full course evaluator (120 h, economic dispatch rule, timeout 1,800 s).

| Test | Fields | A result |
|---|---:|---|
| Crowding follow-up: controls, regional 3,000 MW spreads in regions 5 and 6, two rivals on 5358, 6197 or 6292, two copies of our bid, 5358+6197 | 43 (39 resolved) | Full in all but the extreme set. Worst non-extreme award was 1,499.976 MW. |
| Extreme: three rivals on 5358, 6292 or 6197 (replay background) | 4 | Full on 5358. Cut on 6292 (1,458 MW) and 6197 (1,438 MW). |
| Head-to-head vs B, C, D, E, F and our W2S1 bid. Fields: L0 replay ×5; L1 realistic ×6 (seeds 301–313); one rival next to 5358 or spread around it; two rivals on 5358; every finalist's crowd fields; new-site crowds at 6004, 1081, 7076, 6066 and 6102 | 34 (33 resolved) | **0 cuts.** 17 firsts, mean rank 1.55, mean score $53.047B (the best), worst $52.970B. |
| Three rivals stacked on 5358, 6292 or 6197 in L1 backgrounds 301, 302, 310 and 311, plus the 6292+6197+region-6 corridor crowd | 14 | 5358: full 4/4. 6292: cut once (1,386 MW). 6197: cut 4/4 (1,410–1,464 MW). Corridor: full 2/2. |
| 5358-heavy variants V1 (5358×1050 + 6292×450) and V2 (5358×1100 + 6292×400) on the same 34 fields | 68 | They fix the three-on-6197 case. They cost about $8M per field more. The evaluator itself failed with "DCOPF physically infeasible" in four 5358-crowd fields where A was fine. **Rejected.** |

**How the other bids compare on the full evaluator.**

| Bid | Fields | Cuts | Worst MW | Mean score | Worst score | Bill (full) | Firsts |
|---|---:|---:|---:|---:|---:|---:|---:|
| **A** | 33 | **0** | 1,500 | **$53.047B** | **$52.970B** | $1,742.9M | 17 |
| F (MIQP robust) | 33 | 4 | 1,275 | $52.372B | $45.119B | $1,724.4M | 25 |
| B (5358×750, 7209×400, 6197×350) | 30 | 2 | 1,100 | $52.210B | $38.911B | $1,732.9M | 21 |
| C (6003-anchored) | 24 | 1 | 1,226 | $52.658B | $43.324B | $1,725.4M | 17 |
| W2S1 bid | 19 | 0 | 1,500 | $53.023B | $52.937B | $1,766.9M | 2 |
| D (6161×1500) | 23 | 2 | 417 | $50.217B | $14.749B | $1,741.5M | 16 |
| E | 24 | 12 | 1,100 | $49.523B | $38.907B | $1,730.7M | 12 |
| G (cheapest, fast model) | 3 exact | 3 | 1,379 | about $53.08B if never cut | — | about $1,720M | — |

**Trade-off.**
- When nobody crowds us, F beats A by about $25M per field.
- One cut costs F $3.5–7.9B.
- So F only wins in expectation if a rival lands next to one of its six sites less than about 0.3–0.7% of the time. Rival-09 already sits on several of those buses.

**Logic checks.**
- **Rival plausibility from W2 history.** In W2S1 no bus had more than 1,070 MW in total (8155). 6197 had 120 MW and 6292 had 136 MW. The 5358 corridor carried 27% of the class, and that is where A is strongest.
- **W2S2 drift.** Region 6 drew more interest in W2S2: 6161 got a single 1,500 MW site and 6197 rose to 350 MW. That is still far below the 4,500 MW on one bus needed to cut A.
- **Equipment.** Grid-only is better. A 1 MW battery per site added $4.2M of capital. A 5 MW battery dropped A from rank 2 to rank 3 in the two-copier field. A 100 MW battery dropped it to rank 6.
- **Generator rule.** Under the full-output rival generator rule, A stays at 1,500 MW and rank 2.
- **Replication.** The replay reproduces the published W2S1 LMPs at 7076, 6161 and 6197 to rounding.

## 5. Known risks for W3S1 and W3S2

- A is cut only if 4,500 MW (30% of the class) stacks on 6197 or 6292. There is no precedent for that in W2.
- 6197 shares a PTDF cluster with our W2S2 site at 6161. 5358 has about 0.79 PTDF correlation with 5033. Watch both when the W3S1 awards arrive, since in W3S2 the grid carries S1 load.
- The rival classes are reconstructed, not known. Timeouts and DCOPF failures remain unresolved and are listed in `results.csv`.

## 6. Files

- Search and holdout: `runs/w3s1-bruteforce/` (results.csv, evolution_log.md, final_holdout_summary.csv, crowding_followup_summary.csv), plus `notes/week3/W3S1_findings.md` and `notes/week3/W3S1_bruteforce_test_plan.md`
- Head-to-head and stress tests: `runs/w3s1-headtohead/` (results.csv, final_report.md, tradeoff_table.py, three_rival*.py, variant_stack.py)
- MIQP: worktree `../ece51032-w3s1-miqp` (`runs/w3s1-miqp/deterministic/report.md`, matrix.csv), plus `notes/week3/W3S1_bill_optimization_spec_for_codex.md`
