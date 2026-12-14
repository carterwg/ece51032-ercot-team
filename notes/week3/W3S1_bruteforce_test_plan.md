# Week 3 Submission 1: Brute-Force Strategy Test Plan (v2)

Draft for review. Revised December 9, 2026 after Saket's feedback. W3S1 is due **Thursday, December 10, 11:59 PM**, and W3S2 is due Sunday, December 13. Plan the compute budget around the W3S1 deadline.

This note tells a background runner (Codex) how to search for our W3S1 bid. It names strategy *families* and how to choose buses for each, not specific buses. Rival fields are built from the same families. The search starts broad, cuts what loses, and spends more runs where the results show the money is.

## What changed in v2

**Submission 1 is an energy-bill contest, not an allocation contest.**
- The grid resets in week 3. In the W2S1-style fields, the full 15 GW class request fit, and every team was fully served.
- So most teams will bid grid-only. A few will add small equipment, at most a battery of about 500 MW or a generator of about 100 MW.
- Scores separate by **who pays the lowest LMP bill** and **who spends least on equipment**.
- The search below now focuses on:
  - which buses to choose
  - how many sites to build
  - how to split the 1,500 MW
- Equipment is limited to **tie-breaker sizes** (0, 1 or 5 MW of battery).
- Large batteries (25–100% of C) and generator-heavy plans move to §9, a **W3S2 section**. In W3S2 the grid carries S1 load and allocation fights matter again.

---

## 0. What we already know (starting assumptions)

These came from the week 3 runs on December 9 (`/mnt/project-files/w3s1/w3s1_run_log.txt`). They set the first priors. Later results can overturn any of them.

1. **A fully served 1,500 MW grid-only bid scores about $53.0B.** Its bill is about $1.70–1.80B, and site cost dominates everything else. The whole S1 race is in that bill and in equipment spend.
2. **Bill differences between good buses are real but small.** In the W2S1-repeat field:
   - 7076 paid $1.715B
   - 6161 and 6197 paid $1.746B
   - most North Central buses paid about $1.80B

   That's a $30–90M spread, and it decides rank among fully served teams. In that field the top six scores were within $30M of each other.
3. **Capacity is plentiful system-wide but not at every bus.** These buses cut us even in an otherwise easy field: the West Texas "$0" buses, 1047, and 7076 when a rival also sat there. A cut site pays scarcity LMPs (examples: 1047 billed $18.7B, 3038 billed $31.6B). Hosting checks still matter.
4. **"Cheap" buses can be traps.** West Texas pockets price near $0 only until real load arrives. 1,100 MW spread across 11 of them saved almost nothing ($1.739B vs. $1.746B).
5. **Crowding raises the bill area-wide.** Two rivals at 6161 raised our bill from $1.75B to $2.39B, even with a full award. Splitting within the same area did not help, because the whole San Antonio price rose. This is the main S1 risk: **not being cut, but sharing a region with too much class load.**
6. **Tie-breaker batteries are cheap and rivals may use them.** With one grid-only rival on 6161, our grid-only bid was cut to 1,437 MW (7th). A 5 MW battery ($7M) restored the full award (3rd). Expect "cheeky" rivals to add 1–5 MW for the same reason.
7. **Every MW of equipment costs rank.** 100 MW of battery costs $140M, which is more than the bill spread between good buses. 100 MW of generator costs $200M in capital, plus fuel if it must run. In S1, equipment beyond tie-breaker size is very unlikely to pay.
8. **Generator rule is unconfirmed for week 3.** The local evaluator dispatches private generators economically. Under the W2S2 announcement they ran at full output. Rival generators only matter at the margin here, so run them under the economic rule. Re-check the finalists under the full-output rule.

---

## 1. Our strategy families (how to place 1,500 MW)

All families are **grid-only plus a tie-breaker modifier** (§2). Families differ in **how many sites** and **how buses are chosen**.

### Shared bus-screening metrics (Phase 0)
Compute these once per bus for every bus that passes hosting. They feed every family.

- **Hosting:** standalone hosting capacity in the worst period, from `bus_screening_metrics_all_2000.csv`. A site is only allowed where hosting is at least **1.3 × its size**.
- **Base purchase-weighted LMP (λ0):** our LMP in the W2S1-repeat field with our site there, weighted by hours and our purchases. This is the actual $/MWh we would pay.
- **Own-load sensitivity (dλ/dMW):** how much our bus's average LMP rises as our own site grows (run at 100, 500, 1,000 and 1,500 MW). A flat curve is good. A steep curve means we'd be pushing a constraint ourselves.
- **Crowd sensitivity (dλ/dCrowd):** how much our bus's average LMP rises when **another 1,500 MW** of rival load lands in the same region, at the same bus, at a neighbor, or across the region. This is what hurt 6161 in §0.5.
- **Region and corridor labels:**
  - Region is from the bus area.
  - Corridor is a cluster of buses sharing binding branches, by PTDF similarity on the binding branches (`analysis/week2/line_siting.py`, `bus_ptdf_diversified_top20.csv`).
  - Two buses are in different corridors if their PTDF correlation on binding branches is below 0.5.
- **Visibility:** how prominently the bus shows up in the public W2S1/W2S2 maps (large awards, our 6161, and so on). Copiers start from visible buses.

Each bus gets an **expected bill score**. This is λ0 plus a penalty for crowd sensitivity, weighted by how likely crowding is (visibility). The families below pick from this ranking.

### F1. Single site, 1 × 1,500 MW
- **Bus choice:** the lowest expected bill score among buses with hosting ≥ 1,950 MW.
- **Shortlist:** the top 15, with at least 3 regions represented.
- **Strength:** cheapest if our bus is not crowded.
- **Weakness:** all of our MW share one price.

### F2. Two regions, 2 × 750 MW
- **Bus choice:** the best bus in each of two **different regions**.
- **Strength:** hedges a regional price rise.
- **Weakness:** pays the average of two regional prices.

### F3. Three corridors, 3 × 500 MW
- **F3a, cross-region:** the three buses must span at least two regions.
- **F3b, same region:** all three in the cheapest region, in different corridors. This is a control. It tests whether corridor spread helps by itself. §0.5 suggests it won't.
- **Shortlist:** about 20 combinations, taken from the top ~8 corridors by expected bill score.

### F4. Five corridors, 5 × 300 MW
- Same approach as F3a, across at least 3 regions.
- About 20 combinations.

### F5. Fifteen corridors, 15 × 100 MW
- One bus per corridor from the top 15–20 corridors, across at least 4 regions.
- About 10 variants made by swapping the weakest corridors.
- Each site is small, so check **own-load sensitivity at 100 MW** (pocket buses look cheap at this size).

### F6. Weighted split by price
- **Idea:** the bill is roughly Σ MW × λ. Put more MW where λ is low and flat, and less where it is low but steep.
- **Method:**
  1. Take the top ~10 buses by expected bill score across regions.
  2. Solve a small allocation over them in steps of 100 MW, with each site at most its hosting / 1.3. Use λ(MW) from the own-load sensitivity curves.
  3. Run the result in the evaluator to confirm. The curves interact, so the model is only a guide.
- **Strength:** this is the family most directly aimed at the lowest bill.

### F7. Low-price pocket top-up
- **Idea:** start from the best F1–F6 layout. Move 50–300 MW into the cheapest pocket buses, sized below each pocket's flip point.
- **Flip-point test:** our pocket LMP stays below about $12 average in a run with only us added.
- **Keep F7 only** if it beats its parent layout by more than $20M at L1 without hurting L2 (§3).

---

## 2. Equipment modifiers for S1

| Code | Battery per site (4-hour) | Generator | When |
|---|---|---|---|
| E0 | 0 | 0 | Cheapest. Loses a tie to any battery at the same bus. |
| E1 | 1 MW / 4 MWh | 0 | Minimum tie-breaker, $1.4M per site. |
| E5 | 5 MW / 20 MWh | 0 | Tie-breaker with margin against E1 copiers, $7M per site. |
| E-ctrl | 100 MW battery on the largest site | 0 | **One control per finalist only**, to confirm that bigger equipment doesn't pay in S1. |

For splits with many sites, the tie-breaker cost multiplies. 15 sites at E5 cost $105M. So also test **E5 on the largest site only, E1 or E0 on the rest**.

---

## 3. Rival fields for S1

### 3.1 What rivals will mostly do
- Most rivals bid grid-only, because they see a reset grid with plenty of capacity.
- Some will pick buses by the LMPs on the public map. That makes "visible cheap" buses more likely to be crowded.
- Some add tie-breaker batteries (1–5 MW).
- A few add a modest battery (up to about 500 MW total) or a generator (up to about 100 MW).
- Self-powered (C = G) plans are rare, because they score about $37B. Include at most one.

Rival layouts are drawn from the **same families F1–F7**. They are also drawn from repeats of their reconstructed **W2S1** plans (`runs/week2-s2-repeat-battery/reconstructed-w2s1-inputs/`) and, at low weight, their **W2S2** plans.

### 3.2 Rival sampling weights (defaults; tune in §7.6)

**Layout:**

| Layout | Weight |
|---|---|
| W2S1 plan repeated | 25% |
| 10–15 site splits (100–150 MW) | 20% |
| 3–5 site splits | 25% |
| Single 1,500 | 10% |
| Swarm (25–75 small sites) | 10% |
| Map-LMP chaser (the cheapest buses on the public map) | 10% |

**Equipment:**

| Equipment | Weight |
|---|---|
| None | 55% |
| Tie-breaker 1–5 MW per site | 25% |
| Modest battery (50–500 MW total) | 12% |
| Small generator (20–100 MW total) | 6% |
| C = G plan | 2% (at most one per field) |

**Bus pools:**
- 40% screen pool: the same metrics we use, because smart rivals find the same buses.
- 30% visible pool: large public-map awards, including our 6161.
- 30% random among buses with enough hosting.

### 3.3 Stress levels

| Level | Description | Share of runs |
|---|---|---|
| **L0 Baseline** | W2S1 repeat, plus 3–4 hand-built typical fields (mostly grid-only, a few tie-breakers). Fixed, the same for every candidate. | about 5 fields |
| **L1 Realistic** | Nine rivals from §3.2. At most one rival site in any of our corridors. | 50% |
| **L2 Same-region crowding** | L1, plus extra rival load in **our cheapest region**: 1,500–3,000 MW total, at our bus, its neighbors, or spread across the region. This targets the §0.5 bill risk. | 30% |
| **L3 Two rivals on our bus** | L1, plus **two** of the nine rivals placed on our largest site's bus or corridor. One is grid-only, one has a 1–5 MW tie-breaker. This is your "two of nine" stress test. | 20% |
| **L4 Extreme** | Three or more rivals on our bus, or many rivals with big batteries. **Report only.** | small fixed set |

Copiers in L2 and L3 prefer our **largest** site and **visible** buses.

Use the same random seeds across candidates (common random numbers). That way two candidates are compared on identical rival fields.

---

## 4. What to record for every run

Append one row per (candidate, field) to `runs/w3s1-bruteforce/results.csv`. Never overwrite it, so the runner can resume.

`candidate_id, family, modifier, buses, mw_split, field_id, level, seed, our_award_mw, our_alpha_min, our_energy_cost, our_capex, our_score, our_rank, top_score, top_team, score_gap_to_top, class_award_mw, our_lmp_purchase_weighted, our_lmp_by_site, region_load_added_mw, runtime_s, status`

Here `status` is ok, timeout or fail. A timeout means the allocation stage was triggered, so somebody got cut. Record it, and requeue it with a longer limit.

---

## 5. How to score a candidate

The goal is **game points**: rank quintiles (5 to 1) and the top-three bonus. Absolute dollars barely matter beyond rank.

For each candidate and level, compute:
- **P(full)**, the share of fields with award ≥ 1,499 MW
- **mean bill**
- **mean score**
- **P(1st)**
- **P(top 2)**
- **expected rank points**

**Objective:** `J = 0.30·E[pts | L0] + 0.40·E[pts | L1] + 0.20·E[pts | L2] + 0.10·E[pts | L3]`

**Hard rule:** reject any candidate with P(full | L1) < 98% or P(full | L3) < 85%.

**Tie-break:** lower mean bill at L1.

---

## 6. Phases

### Phase 0. Bus metrics (about 2–3 hours)
- Reproduce the W2S1 field in week 3 mode as a sanity check.
- Compute the §1 metrics for all buses with hosting ≥ 300 MW:
  - λ0
  - own-load sensitivity at 4 sizes
  - crowd sensitivity for 3 crowd shapes
  - region and corridor labels
  - visibility

  Most of these runs are fast (about 10 s), because the field is feasible.
- Output `runs/w3s1-bruteforce/bus_metrics.csv` and a ranked list by expected bill score.

### Phase 1. Screen
- Build about 100 layouts:
  - F1: 15
  - F2: 10
  - F3a: 20
  - F3b: 5
  - F4: 20
  - F5: 10
  - F6: 10
  - F7: 10
- Run each with E0, E1 and E5 against L0 (about 1,500 runs).
- Keep the top 3 per family, plus anything within $20M of the best mean L0 score.

### Phase 2. Tournament (successive halving)
- **Round A:** survivors × 40 fields (L1 20, L2 12, L3 8). Keep the top half by J.
- **Round B:** + 80 fields. Keep the top half.
- **Round C:** + 150 fields, plus the L4 report set.

### Phase 3. Evolve between rounds (§7)

### Phase 4. Final check
- Run the top 3 on 100 fresh-seed fields.
- Run each with the E-ctrl battery control.
- Run them under the full-output generator rule where rivals have generators.
- Pick the winner, run `ercot-game-check-csv`, and show the CSV before upload.

---

## 7. Rules for evolving the search

Write a short "what changed and why" entry to `runs/w3s1-bruteforce/evolution_log.md` after every round.

### 7.1 Single vs. split
- If **splits beat F1 on the L1 mean bill by more than $30M**, or on J by more than 0.1:
  - Move 60% of new candidates into splits.
  - Mutate the best split: swap one site's bus, shift 100–250 MW between sites, and try one more or one fewer site.
- If **F1 wins at L0/L1 and stays within 0.1 J at L2/L3**:
  - Focus on F1.
  - Test the top 10 F1 buses with denser crowd stress at their neighbors.
- If splits only win at L2/L3, use F6-style **weighted** splits. Put most MW at the best bus and the rest elsewhere. Search the best-bus share over 50%, 67%, 80% and 90%.

### 7.2 Region vs. corridor
- If same-region splits (F3b) do no better than F1 under L2 (as §0.5 suggests), drop same-region splits. **Require at least two regions** in every split.
- If cross-region splits pay more at L0 than they save at L2, return to the cheapest single region.

### 7.3 How many sites
- Track mean bill against the number of sites (1, 2, 3, 5, 15) at L1 and L2.
- If the curve flattens after k sites, stop testing more than k + 1. Extra sites only add tie-breaker cost and hosting risk.

### 7.4 Tie-breaker size
- Default to E5 on the largest site.
- If E0 shows P(full | L3) ≥ 95%, try E0 everywhere to save the money.
- If E1 rivals on our bus beat our E1, move to E5. If E5 rivals appear often in the results, test 10 MW.
- Never go beyond the E-ctrl test in S1, unless E-ctrl beats E5 on J. That would be a surprise worth reporting.

### 7.5 Pockets (F7)
- Keep pockets only if they beat their parent layout by more than $20M at L1 and hold up at L2.
- If they do, add map-LMP chaser rivals at 20% weight and re-test.

### 7.6 Rival model
- If L0 doesn't reproduce known outcomes (for example, the W2S1 result where everyone was fully served), fix the rival model before the next round.
- If one rival archetype causes most of our losses, raise its weight to its observed share, but no higher than the default + 10 points. The aim is realistic, not paranoid.

### 7.7 Stop
- Stop when the leader's J lead is larger than twice its standard error over two rounds, or at **Thursday 6:00 PM**, whichever comes first.
- Then run Phase 4 and submit by 11:59 PM.

---

## 8. Practical runner notes for Codex

- **Evaluator:** `ercot-game-batch run --week 3 --submission-number 1`, using the 1,500 MW release.
- **Run script:** `/mnt/project-files/w3s1/scripts/run_bid.py` builds a field with our bid replacing `team-000.csv`. Extend it to write the §4 row.
- **Speed:**
  - Feasible fields take about 10 s with HiGHS.
  - Fields with a cut take 5–25+ minutes.
  - Use `--workers 1` with many fields in parallel, a 30-minute timeout, and requeue timeouts last.
  - Use Gurobi on the Mac where possible.
- **Replay:** save every generated field to `runs/w3s1-bruteforce/fields/<field_id>/` with its seed.
- **Do not upload anything.**

---

## 9. Parked for W3S2 (not for S1)

These are dropped from the S1 search. They come back once S1 results are public and the S2 base carries all S1 load:
- big batteries (25%, 75%, 100% of C) and the battery arms race
- local generators and C = G plans
- stress tests where rivals use full or oversized batteries at our bus
- the W2S2-style allocation fights from the previous thread

**One S1 to S2 link to check before submitting S1:** our S1 site keeps using its corridor's headroom in S2. A final S1 candidate that leaves a strong corridor open for our own S2 sites is worth a small premium. Note it in the Phase 4 report.

---

## 10. Open questions for you

1. Do the §5 weights (30/40/20/10) match how you value first place against safety?
2. Should L2 (same-region crowding) be 30% of runs, or less?
3. Should we deliberately avoid the visible 6161 in S1 because copiers know it, or let the search decide?
