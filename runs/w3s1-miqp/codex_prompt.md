You are implementing the brief below. Practical setup facts (from Claude, who prepared this worktree):
- The worktree /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-w3s1-miqp already exists on branch w3s1-miqp. Work only inside it. The brief is at notes/W3S1_bill_MIQP_codex_note.md.
- Main checkout (read-only for you): /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team
- Python: use /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/.venv/bin/python (ercot_game installed editable; Pyomo and gurobipy, academic Gurobi licence). CLIs: /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/.venv/bin/ercot-game-batch and /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/.venv/bin/ercot-game-check-csv.
- analysis/week3/*.py were copied from the main checkout (they are untracked there). Their ROOT resolves to this worktree, so runs/w3s1-bruteforce/ and runs/w3s1-headtohead/ will NOT be found relative to ROOT. Read those by absolute path: /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/runs/w3s1-bruteforce/ (bus_metrics_final.csv, bus_metrics_120h.csv, baseline/) and /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/runs/w3s1-headtohead/ (fields/, field_manifest.csv, results.csv, summary.md, headtohead.py). Do not write into the main checkout.
- Write all outputs to /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-w3s1-miqp/runs/w3s1-miqp/ (recommended.csv, report.md, logs, intermediate data). Code goes in /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-w3s1-miqp/analysis/week3/w3s1_miqp/.
- Finalist bills for comparison (exact course evaluator, head-to-head): A 5358x850/6292x450/6197x200 mean bill $1.748B; B 5358x750/7209x400/6197x350 $1.733B.
- Never upload anything, never touch submissions/, never push. Commit your code to branch w3s1-miqp only at the end.
- Hard time limit: stop iterating by 8:30 PM US Eastern and finish the report by 9:15 PM Eastern. If time runs short, write partial results to report.md rather than nothing.

=== BRIEF ===
# W3S1: minimum-bill siting as an optimization problem (Codex implementation note)

December 10, 2026. W3S1 is due tonight, 11:59 PM Eastern. Aim to have verified results by about 9:30 PM Eastern.

## 0. Where to work
- Create a separate worktree from the Saket branch: git worktree add ../ece51032-w3s1-miqp -b w3s1-miqp. Work only there. Don't touch submissions/, runs/w3s1-bruteforce/, runs/w3s1-headtohead/ or the existing notes.
- Code goes in analysis/week3/w3s1_miqp/ and outputs go in runs/w3s1-miqp/. runs/ is git-ignored, so read inputs from the main checkout by absolute path, or copy what you need.
- Environment: the repo .venv, Pyomo, and Gurobi (licensed on this Mac).
- Never upload anything. Finish by writing runs/w3s1-miqp/recommended.csv and a short runs/w3s1-miqp/report.md.

## 1. Assumptions (agreed with Saket)
1. A1, full award for everyone: alpha_s = 1 for every site of every team. W3S1 starts from a reset grid with enough generation and transfer capability for the class's 15 GW. The allocation step is not modeled; the evaluator reduces to the 120-hour economic DCOPF dispatch.
2. A2, grid-only: no battery and no generator for us (G = P = E = 0). Our grid purchase equals our awarded load in every hour.
3. A3, fixed income terms: IT value and site cost are identical for every fully served 1,500 MW team ($92.290B - $37.5B). Our score is a constant minus our ten-year energy bill, and ranking among fully served teams is decided by the bill.
4. A4, rivals as scenarios: rival bids are exogenous, represented by a finite set of scenarios s in S with weights p_s built from the existing rival fields. They do not react to our bid.
5. A5, prices change with our load: LMPs are the duals of the hourly DCOPF and move with our load. We linearize that response around a reference point and refine it iteratively against the exact evaluator.
6. A6, hosting safeguard (soft): keep each site under H_b/1.3, H_b = worst-period standalone hosting lower bound. Report whether this bound is ever active.

## 2. Notation
- B: candidate buses (section 4), about 60-80. T: the 120 representative hours; w_t = day weight (represented days), sum_t w_t = 8760. A = 7.0236 (ten-year annuity factor at 7%). S: rival scenarios with weights p_s (sum 1).
- Decisions: m_b >= 0 MW we request at bus b; y_b in {0,1} whether we open a site at b.
- lambda_{b,t,s}(m): LMP at b, hour t, scenario s given our load m, clipped at 0 as the evaluator does. lambda0 = LMP at reference point m0. Gamma_{b,b',t,s} = d lambda_{b,t,s} / d m_{b'} at m0.
- U_b = H_b/1.3; L = minimum site size (default 50 MW); K = max number of sites; Delta = size granularity (default 25 MW).

## 3. The optimization problem
Exact problem (not solved directly): minimize over m,y: sum_s p_s * A * sum_t w_t * sum_b lambda_{b,t,s}(m) * m_b
subject to sum_b m_b = 1500; L*y_b <= m_b <= U_b*y_b; sum_b y_b <= K; m_b in Delta*Z>=0; y_b binary. lambda(m) is defined by the duals of each hourly DCOPF, so this is a bilevel program (MPEC).

Surrogate solved each iteration (convex MIQP): linearize lambda_{b,t,s}(m) ~ lambda0_{b,t,s} + sum_{b'} Gamma_{b,b',t,s} (m_{b'} - m0_{b'}). Collapse over hours and scenarios:
c_b = A * sum_s p_s sum_t w_t (lambda0_{b,t,s} - sum_{b'} Gamma_{b,b',t,s} m0_{b'})
Q_{b,b'} = A * sum_s p_s sum_t w_t Gamma_{b,b',t,s}; Qbar = (Q + Q^T)/2.
Minimize c^T m + m^T Qbar m + beta * CVaR_0.9(bill_s(m)) subject to the same constraints, plus a trust region |m_b - m0_b| <= R (default R = 500 MW, halved whenever the exact check doesn't improve).
- Convexity: check Qbar is PSD; if not, clip negative eigenvalues to 0 and log it.
- Risk term: beta = 0 by default; also run beta = 0.25. CVaR in Rockafellar-Uryasev linear form, per-scenario bill linearized at m0.
- Granularity: m_b = Delta * n_b, n_b integer.

## 4. Candidate buses B
Union of: the 40 buses with lowest purchase-weighted LMP at 300 and at 500 MW in runs/w3s1-bruteforce/bus_metrics_final.csv (or bus_metrics_120h.csv) among buses with H_b >= 400; every bus used by a rival that beat us in the head-to-head (rival-09's 15 buses; rival-06: 5236, 1079, 6038; rival-07: 3048, 6161, 7267, 7351; rival-02: 6067, 6030, 6243, 1033); finalists' buses 5358, 6292, 6197, 7209. Cap at 80 buses; drop buses where U_b < L.

## 5. Scenarios S
Use the exact-field definitions already on disk; keep only fields where the class is fully served (A1).
- L0: W2S1 replay field L0-0, weight 0.25 (the other four L0 fields are near-copies).
- L1: the six realistic fields from the head-to-head (seeds 301, 302, 305, 310, 311, 313), total weight 0.45.
- Crowd: the one-crowd and copier fields from runs/w3s1-headtohead/, total weight 0.30.
Each scenario is a fixed set of nine rival CSVs; our team slot holds m. If a field triggers allocation at m0, drop it and list it in the report.

## 6. Computing lambda0 and Gamma (finite differences on the exact dispatch)
Under A1/A2 an evaluator run is just the 120-hour dispatch (~10 s): ercot-game-batch run --week 3 --submission-number 1 --output-mode full; read periods[t].balance_dual_by_bus, clip at 0.
- Reference run: per scenario, run with m0 and record lambda0 for all b in B.
- Sensitivity: per candidate b' and scenario, run with m0 + delta*e_b' (delta = 100 MW); Gamma = (lambda+ - lambda0)/delta. About 80 x 10 = 800 runs; run 6-8 in parallel (~20-25 min). If short on time, compute Gamma on L0 plus 3 L1 fields and reuse the average.
- Keeping 1500 MW total: either subtract delta proportionally from m0's sites or use pure +delta; be consistent and note which.
- Starting point m0: finalist B (5358x750, 7209x400, 6197x350). Also a second start from rival-09's 15-site layout to check the iteration isn't stuck in one region.

## 7. Iteration (sequential MIQP with trust region)
1. Solve the MIQP -> m^{k+1}.
2. Exact check: run the evaluator for m^{k+1} in every scenario; record exact bill, rank, top rival and gap, and alpha (must be 1).
3. If exact expected bill improved by > $2M: accept, set m0 = m^{k+1}, recompute lambda0, and recompute Gamma for buses within 500 MW of a changed site or in a changed region. Otherwise reject and halve R.
4. Stop after 4 iterations, when R < 100, or at 8:30 PM Eastern.
5. Do this for K in {3, 4, 6, 15} and beta in {0, 0.25} (8 runs, parallel where possible).

## 8. Final selection
- Pool: best layout from each (K, beta) run, plus finalists A and B.
- Re-score every layout exactly in every scenario. Rank by expected rank points (5/4/3/2/1 by rank quintile among 10 teams), then P(1st), then expected bill.
- Robustness gate (the one place we step outside A1): run the top 2 layouts in the three "two rivals on our largest bus" fields from the head-to-head; reject any layout that is cut.
- Write the winner to runs/w3s1-miqp/recommended.csv (team07, site IDs w3-s1-0001..., G/P/E = 0); run ercot-game-check-csv; write runs/w3s1-miqp/report.md with a table of every candidate: buses and MW, exact mean bill, mean rank, P(1st), worst rank, gap to top.

## 9. What to report back
The final MIQP for the chosen run (c, Qbar, K, beta, active constraints); whether Qbar needed PSD projection and whether any U_b bound was active; the exact-bill trajectory; comparison with A ($1.748B mean bill) and B ($1.733B); any field dropped for violating A1.
