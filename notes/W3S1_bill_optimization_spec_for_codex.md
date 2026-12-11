# W3S1 bid as an optimization problem: implementation spec for Codex

Written December 10, 2026. Deadline for the W3S1 upload: **tonight, Dec 10, 11:59 PM Eastern**. This is a decision aid. Do not upload anything and do not touch `submissions/`.

## 0. Where to work

- Create a **separate git worktree** from branch `Saket`:
  `git worktree add ../ece51032-w3s1-opt -b codex/w3s1-bill-opt Saket`
  Work only there. Set up its venv as in `CLOUD_HANDOFF.md` (or reuse the main checkout's `.venv` by absolute path). Gurobi (academic licence) is installed.
- This note and everything under `runs/` are **untracked or gitignored**, so they are **not** in the new worktree. Read inputs by absolute path from the main checkout:
  `MAIN=/Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team`
- Write all outputs to `$MAIN/runs/w3s1-opt/` (new folder). Do not modify existing files, existing `runs/*` folders, `results.csv` files or anything in `submissions/`.
- Commit code only to `codex/w3s1-bill-opt`. Do not push unless the owner asks.

## 1. Context: why the problem reduces to bill minimisation

- Score = IT value of served load − energy bill − site cost (− storage/generator capex, zero here).
- 1 MW of award is worth about **$35M** of score (≈ $53B / 1,500 MW). The whole energy bill is about **$1.15M per MW** (≈ $1.73B / 1,500 MW).
- The exact head-to-head (`$MAIN/runs/w3s1-headtohead/summary.md`, `results.csv`) found the following:
  - The current pick A (5358 x850, 6292 x450, 6197 x200) kept the full award in all 19 resolved own fields. It ranked 2nd in 9 of them.
  - In every one of those 9 fields the winner was a grid-only rival with a lower **bill**, by $7–42M. No winner beat A by taking award from it.
  - B (5358 x750, 7209 x400, 6197 x350) was full in all 17 resolved fields and ≈ $18M/field cheaper than A.
  - D (single 6161) and E (B with 7422) were cut in crowd fields.
- **Owner's modelling assumptions** for this study:
  1. **No batteries and no local generators** anywhere: ours and all rivals' storage and generator values are set to 0. A rival's grid load is its connection capacity C.
  2. **α = 1 for every site of every team.** Every requested MW is served, because there is enough generation in week 3. No allocation step is modelled.
- With those assumptions, our IT value and site cost are fixed constants (1,500 MW × fixed rates). Maximising score is therefore exactly **minimising our expected energy bill**. Rank 1 in a field means having the lowest bill among the full-award teams.

## 2. The optimization problem

### Sets and data
- `B`: candidate buses. Start from `$MAIN/runs/w3s1-bruteforce/bus_metrics_final.csv`. Keep buses with `hosting_mw ≥ 130` that are feasible for 120/120 hours at 100 MW. Take the ≈150 buses with the lowest `lmp_500`, and always include 5358, 6292, 6197, 7209, 6003, 1081, 6161 and 7422.
- `T`: the 120 representative hours. `w_t` is the hour weight from `load_scoring_rules(RULES, artifact_dir=ARTIFACT, horizon=120).weight_for(t)`, the same weights the evaluator uses for the bill.
- `S`: rival scenarios, with probability `p_s`. Use the field folders in `$MAIN/runs/w3s1-headtohead/fields/` (`field_manifest.csv`). Each has nine `team-00k.csv` rival files.
  - Recommended weights: L1 (6 fields) 50 %; one-crowd C1 (12 distinct fields) 30 %; L0 (5 fields, which are near-duplicates, so they count as one) 10 %; C2 two-rival (9 fields) 10 %.
  - For each scenario, rival load at bus b is `d_{b,s} = Σ C` over rival sites at b, with all G and S set to 0.
- `H_b`: standalone hosting (`hosting_mw`).
- `k(b)`: PTDF corridor (`corridor` column).
- `cap = 5000 $/MWh`: the LMP settlement cap. Settled price = min(max(λ, 0), cap).

### Decision variables
- `y_b ∈ {0,1}`: open a site at bus b.
- `m_b ≥ 0`: MW requested at bus b. Generator and storage are both 0.

### Exact problem (bilevel)
```
min_{y,m}  Σ_s p_s Σ_t w_t Σ_b λ_{b,t,s}(m) · m_b
s.t.       Σ_b m_b = 1500
           m_min · y_b ≤ m_b ≤ min(1500, H_b / 1.3) · y_b     (m_min = 100)
           Σ_b y_b ≤ K                                         (sweep K = 1..5)
           Σ_{b: k(b)=k} m_b ≤ M_corr                          (optional, sweep M_corr ∈ {1500, 1000, 850})
           y binary, m ≥ 0
where λ_{·,t,s}(m) = capped bus-balance duals of the hourly DC-OPF
           min Σ_g c_g P_g
           s.t. nodal balance at every bus with load D_base_t + d_s + m,
                line limits, generator limits
```
- The lower level is the evaluator's own DC-OPF for hour t, with base load plus rival load plus our load and no storage.
- Each hour is independent once storage is removed, so this is 120 LPs per scenario.
- Hard constraint: the DC-OPF must be **feasible** in every (t, s). Otherwise α = 1 is not credible. Reject any m that makes some hour infeasible, or that leaves LMPs at the cap there.

### Tractable surrogate (solve this)
Approximate the price response around a reference load with a sensitivity matrix:
```
λ_{b,t,s}(m) ≈ λ⁰_{b,t,s} + Σ_{b'∈B} S_{b b' t s} · m_{b'}
```
The objective then becomes a quadratic in m:
```
min  c'm + m'Q m,
c_b    = Σ_s p_s Σ_t w_t λ⁰_{b,t,s}
Q_bb'  = Σ_s p_s Σ_t w_t ½(S_bb'ts + S_b'bts)
```
This is a mixed-integer QP with the constraints listed above. Solve it with Gurobi.
- `Q` should be PSD, because LMP is the gradient of a convex cost-to-serve function. Finite-difference noise can break that, so project to the nearest PSD matrix (clip negative eigenvalues), or set `NonConvex=2` and report it.
- Prices are step functions of load (LP duals), so a single-point linearisation is weak. Use **sequential linearisation with a trust region**:
  1. Start from m⁰ = A's layout.
  2. Compute λ⁰ and S at m^j by finite differences: add +Δ = 100 MW at each candidate bus in turn, re-solve the hourly DC-OPFs, and set S = Δλ/Δ. Restrict this to the shortlisted buses. A cheaper option is to use only S_bb plus same-corridor pairs.
  3. Solve the MIQP with the extra constraint |m − m^j| ≤ R_j (start with R = 300 MW).
  4. Evaluate the new m **exactly**: re-solve the DC-OPFs and compute the true expected bill. Accept it if the bill drops. Otherwise halve R.
  5. Stop when R < 25 MW or the improvement is under $1M.
- Run several starts: A, B, C (6003 x500, 7209 x450, 6197 x350, 1081 x200), and the top MIQP solution from a diagonal-only S.

### Outputs
- `$MAIN/runs/w3s1-opt/pareto.csv` with one row per K and corridor cap. Columns:
  - layout and expected bill
  - bill per scenario class (L0, L1, C1, C2)
  - worst-scenario bill and CVaR₉₀ of the bill
  - number of infeasible (t, s), which must be 0
  - Δ vs A and Δ vs B
- A short markdown report: `$MAIN/runs/w3s1-opt/report.md`.

## 3. Validation: required before any recommendation

1. **Calibrate the fast evaluator.**
   - Write a fast bill evaluator with no storage, α = 1, DC-OPF only. Reuse `ercot-connection-game/tools/activsg2000/dcopf.py` (`solve_dcopf`, `solve_dcopf_horizon`), and use `capped_lmp` and `site_net_withdrawal_rows` from `ercot_game.batch_evaluation` / `base_load` for settlement.
   - For A and B, compare its bill with the exact rows in `$MAIN/runs/w3s1-headtohead/results.csv` (`our_energy_cost`). Those rows came from the full course evaluator, where rivals had tiny batteries. Expect agreement within about 1 %. Report the error and investigate anything larger before optimising.
2. **Re-check the top 3–5 layouts with the exact course evaluator.**
   - Use `analysis/week3/w3s1_campaign.py` machinery. A wrapper that redirects output, like `$MAIN/runs/w3s1-headtohead/headtohead.py`, is fine.
   - Run them on the same 20 own fields plus the cross crowd fields, with timeout 1800 s and 7 workers. A timeout counts as unresolved, never as a cut.
   - This step drops the α = 1 assumption, so it is the real test of award robustness.
3. **Acceptance rule.** Recommend switching from A only if the new layout meets all of these:
   - full award (≥ 1,499.9 MW) in every resolved realistic L0/L1 field;
   - full award in at least 5 of 6 own one-crowd fields;
   - no cut in the two-rival fields;
   - a lower mean bill than both A and B on the commonly resolved fields.
4. Check the chosen CSV:
   - build it with `w3s1_campaign.candidate_rows` (team `team07`, site IDs `w3-s1-000k`, G = S = 0);
   - write it to `$MAIN/runs/w3s1-opt/recommended.csv`;
   - run `ercot-game-check-csv` on it and save the output.

## 4. Known caveats to state in the report

- The α = 1 assumption ignores allocation cuts. D and E were cut in crowd fields under the exact evaluator, so the exact validation step is mandatory.
- Removing rivals' small tie-break batteries slightly changes the LMPs and drops tie-break priority, which the exact evaluator does model.
- Sensitivities are local. LMP steps when a line binds, so a trust region and exact re-evaluation are required.
- Scenario weights are judgement calls. Report results per scenario class as well as the weighted mean.
- Time budget: exact runs take 1–30 min each. Have candidates into exact validation by about 7 PM Eastern so results are in before 11 PM.
