Setup facts: worktree /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-w3s1-miqp (branch w3s1-miqp). Main checkout (read-only) /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team. Python: /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/.venv/bin/python; CLIs in /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/.venv/bin/. Read runs/w3s1-bruteforce and runs/w3s1-headtohead from /Users/vardhans/Library/CloudStorage/Box-Box/001_Mybox/ECE51032/Homework/Project_final/ece51032-ercot-team/runs/ by absolute path. Main brief: notes/W3S1_bill_MIQP_codex_note.md. A previous start of this same task was stopped after 2 minutes; any files it left in analysis/week3/w3s1_miqp_det/ are yours to reuse or replace. Your task is the addendum below.

# Addendum: deterministic per-scenario runs (Saket asked, Dec 10)

Another Codex process is ALREADY running the expected-value study in this worktree
(code: analysis/week3/w3s1_miqp/, outputs: runs/w3s1-miqp/). Do not stop, restart or
modify it, and do not edit any existing file under analysis/week3/w3s1_miqp/ or
runs/w3s1-miqp/ (except inside runs/w3s1-miqp/deterministic/). Import its modules
read-only and reuse its cached data (screen/, exact/, coefficient files) when present;
compute what is missing yourself.

- New code: analysis/week3/w3s1_miqp_det/. Outputs: runs/w3s1-miqp/deterministic/.
- Use at most 3 parallel workers (the other process uses the rest of the 10 cores).
- Same assumptions A1-A6 and same constraints as the main brief (notes/W3S1_bill_MIQP_codex_note.md).

Tasks:
1. Per-scenario optimum: for each scenario s (L0-0, the 6 L1 fields, the one-crowd fields),
   solve the same MIQP with p_s = 1 for that scenario only (c and Q from that scenario's
   own lambda0/Gamma, not averaged), for K = 3 and K = 6, with the same trust-region
   exact-check loop (max 2 iterations each). Skip fields infeasible at full award (A1)
   and list them.
2. Cross-evaluation: evaluate every per-scenario optimal layout, plus the expected-value
   winners (from runs/w3s1-miqp/ when available) and finalists A (5358x850/6292x450/6197x200)
   and B (5358x750/7209x400/6197x350), exactly in every scenario (fast dispatch runs).
   Build a layout x scenario matrix of bill, rank and regret (bill minus best bill found
   for that scenario). Save it as CSV.
3. Report (runs/w3s1-miqp/deterministic/report.md), with the robust layouts from task 4 first: buses that recur across per-scenario
   optima; layout with the lowest maximum regret; lowest worst-case bill (minimax); best
   average bill; how these compare with the expected-value pick and with A and B.
4. REQUIRED - robust choice (Saket wants this as a first-class result):
   a. Min-max-regret MIQP: after task 1 gives best_s (lowest exact bill found for scenario s),
      solve min z s.t. z >= bill_s(m) - best_s for every scenario s, where
      bill_s(m) = c_s^T m + m^T Qbar_s m (convex quadratic constraints; Gurobi MIQCP), with the
      same constraints (sum m = 1500, site-size bounds, sum y <= K, 25 MW steps), K = 3 and 6,
      plus the same trust-region exact-check loop (2 iterations; judge acceptance by the exact
      max regret).
   b. Plain minimax-bill MIQP: same, with z >= bill_s(m).
   c. Exact-check both robust layouts in every scenario and add them as rows of the regret matrix.
   Do tasks 1 and 4 before spending time on extra cross-evaluation rows.
5. Gate: the best robust layout (and any layout you put forward) must keep the full award in the three
   "two rivals on our largest bus" fields on the full course evaluator (timeout 1800 s;
   a timeout is unresolved, not a cut).

Never upload, never push, never touch submissions/. Stop computing by 8:45 PM US Eastern
and finish the report by 9:15 PM Eastern; partial results are better than none.
