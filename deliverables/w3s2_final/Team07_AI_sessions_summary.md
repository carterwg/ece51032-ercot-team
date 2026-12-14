# Team 07 · AI chat and coding sessions used in the ERCOT project

Prepared December 14, 2026. This file summarizes the Claude and Codex sessions behind Team 07's six submissions in the ECE 51032 Data-Center Connection Planning Game. It is a record of what each session was asked, what it did and what came out of it.

**How to read it**
- *Claude* = Claude sessions in the "ece51032 project" workspace. Several ran commands on Saket's Mac through Remote Control or folder access, where the repo, Gurobi and the course evaluator live.
- *Codex* = OpenAI Codex sessions working in the team repository. Codex picked up written specs (`AGENTS.md`, `CLOUD_HANDOFF.md`, `notes/week3/*_for_codex.md`, brute-force plans) and ran the long campaigns.
- Session details for Codex come from the files and commits it left in the repo. Codex chat transcripts aren't in this workspace.
- All CSVs were uploaded by hand by Saket. No AI session uploaded a submission.

## 1. Timeline at a glance

| Dates (2026) | Tool | Session | Main output |
|---|---|---|---|
| Nov 15–19 | Agent (Carter) | Week 1 hosting-capacity and bottleneck prompts | `diversified_top20.csv`, binding-branch tables (`notes/week1/carter_week1_notes/Carter_Agent_Notes.md`) |
| Nov 16–25 | Codex* | W1 strategy framework, ten-team runner, W1S1 reconstruction, W1S2 bundle | `src/team_strategy`, `findings/`, `analysis/w1s1_public_reconstruction` |
| Nov 25 | Codex | Codex Cloud handoff | `CLOUD_HANDOFF.md`, `AGENTS.md` |
| Dec 1–7 | Codex* | W2S1 findings, five-bus stress tests, W2S2 scenario campaigns | `notes/week2/Saket_Week_2_*`, `runs/week2-*` |
| Dec 7–8 | Claude | Choose the W2S2 bid strategy | Battery-size study at 6161, 40 gap cases, final W2S2 CSV |
| Dec 8 | Codex* | Post-W2S2 analysis | `notes/week2/post_week_two_submission_two_analysis.md` |
| Dec 8–10 | Claude | Plan the week 3 submission 1 bid | First W3 probes, brute-force plan v1/v2, head-to-head, bilevel formulation, MIQP spec |
| Dec 9–10 | Codex* | W3S1 brute force and MIQP | `runs/w3s1-bruteforce`, `analysis/week3/w3s1_miqp`, `W3S1_final_submission_report.md` |
| Dec 11 | Claude | Sync local main with teammates' commits | Confirmed local and remote main both at `59fdd3d` |
| Dec 11 | Claude | Make the project story slide deck | 27-slide deck, W1S1 to W3S1 |
| Dec 11–13 | Claude | Build W3S2 rival scenarios from base load | S1 reconstruction, 7 S2 fields, S2 grid probes, W3S2 brute-force plan, 10 × 150 MW test |
| Dec 12–13 | Codex* | W3S2 campaign and MIQP siting | `runs/w3s2/**`, `analysis/week3/w3s2_*.py`, `submission_archive/week_3_submission_2` |
| Dec 14 | Claude | Write W3S2 slides, report and AI summary | W3S2 slides, merged deck, project report, this file |

\* Inferred from commits and file names. Codex transcripts aren't in this workspace, so check these rows against your Codex history.

## 2. Claude sessions

### 2.1 Choose the W2S2 bid strategy (Dec 7–8)
- **Asked:** understand the project. Then find the W2S1 result and rival reconstruction, and recommend a W2S2 bid before the 11:59 PM deadline.
- **Did:**
  - Read the repo and summarized the game, the scoring and the open gaps.
  - Found the reconstructed W2S1 rival bids.
  - Weighed 3 × 500 against Saket's single 1,500 MW site at 6161.
  - Ran, on Saket's Mac, battery sizes 0, 5, 150, 751, 1,001 and 1,500 MW over 186 fields, plus stress cases with rivals at 6161.
  - Built and ran 40 new rival behaviors (crowding, electrical neighbors, battery race, swarms, W2S1 repeats, oversized batteries).
- **Key findings:**
  - 751 MW was the smallest battery that survived a rival at 6161, but it lost the whole award in 4 of 186 fields.
  - 1,500 MW was full in all 186 fields.
  - The CSV checker accepts a battery larger than its site (P > C).
- **Outcome:** submitted 6161 × 1,500 MW with a 1,500 MW / 6,000 MWh battery. It got the full award and $52.690B, tied 2nd.

### 2.2 Plan the week 3 submission 1 bid (Dec 8–10)
- **Asked:** plan W3S1 now that energy is billed at LMP. Then write a brute-force plan for Codex, refocus it on bus choice and bill (Saket's correction), review the bid the plan produced, and formulate the problem as an optimization.
- **Did:**
  - Set up Week 3 mode and replayed the W2S1 class (everyone fully served, bills $1.70–1.80B).
  - Swept about 80 buses.
  - Found that cheap West Texas buses are traps, that a cut costs billions, that copiers raise regional prices, and that a 5 MW tie-breaker battery restores a lost award.
  - Wrote `W3S1_bruteforce_test_plan.md` (v1, then v2 after Saket's feedback).
  - Ran a full-evaluator head-to-head of five finalists on Saket's Mac.
  - Wrote the stochastic bilevel formulation and the MIQP specification that Codex implemented (`W3S1_bill_optimization_spec_for_codex.md` / `W3S1_bill_MIQP_codex_note.md`).
- **Outcome:** layout A (5358 × 850, 6292 × 450, 6197 × 200) was the only bid never cut. Official result: $53.035B, 5th.

### 2.3 Sync local main with teammates' commits (Dec 11)
- **Asked:** pull teammates' commits into main and sync with origin.
- **Did:** ran a Remote Control session on Saket's Mac. Local and origin main were already identical at `59fdd3d`, so there was nothing to merge or push.

### 2.4 Make the project story slide deck (Dec 11)
- **Asked:** a presentation telling the story W1S1 → W3S1, with numbers, charts, the algorithms used and the key findings.
- **Did:** built `deck/Team07_ERCOT_submission_story.pptx`: 27 slides with native charts and speaker notes. It covers the brute-force loop flowchart, the W2S2 sizing hindsight, and the W3S1 brute force, MIQP and head-to-head. Gaps it flagged rather than guessed: W3S1 result pending, and the 750 MW hindsight is an inference.

### 2.5 Build W3S2 rival scenarios from base load (Dec 11–13)
- **Asked:**
  - build rival scenarios from the W3S1 class CSV
  - work out what F would have scored
  - explain why other teams beat us in W3S1
  - write a new brute-force plan for W3S2 to run with Codex
  - test Saket's 10 × 150 MW / 55 MW-battery idea
  - reconcile 1.9 GW against Saket's 3,114 MW headroom
- **Did:**
  - Split the class CSV into ten bids that reproduce all 147 bus totals.
  - Built seven S2 fields (`w3s2/rival_fields/`).
  - Replayed W3S1: it reproduced our $53.035B to the dollar. The winners avoided North Central and used Far West and Coast pockets.
  - Built the S2 grid and found that grid-only got 0 MW.
  - Swept battery share at 6161 and found award ≈ H/(1 − f).
  - Wrote `W3S2_bruteforce_plan.md`.
  - Tested 10 × 150 MW. With 55 MW batteries it won the light fields but got 0 MW against all-75% rivals. 120 MW × 4 h won that field back, and 2 h or 3 h failed.
- **Corrections along the way:** the claim that short batteries would suffice was retracted once runs disproved it. The 1.9 GW figure was explained as a joint award in one field, not a hosting capacity.

### 2.6 Write W3S2 slides, report and AI summary (Dec 14, this session)
- **Asked:** slides for W3S2 to add to the deck, a full project report with a section on AI use, and this summary.
- **Did:**
  - Read the W3S2 archive on main and the earlier threads.
  - Built 11 slides in the deck's style: the W3S1 result, a W3S2 divider, the grid-is-full probes, the 10 × 150 test, sizing, the test bench, the eight-site candidate, the MIQP formulation, the MIQP finalists, the final bid and lessons.
  - Merged them into a copy of the deck after slide 25.
  - Wrote the Word report.

## 3. Codex sessions (from repository evidence)

| Area | What Codex produced | Where |
|---|---|---|
| Week 1 framework | 500 MW strategy framework, ten-team runner, W1S1 public reconstruction, battery/generator campaign comparison, W1S2 reproduction bundle | `src/team_strategy`, `findings/`, `analysis/w1s1_public_reconstruction` |
| Handoff for cloud runs | Rules, carryover data and evidence standards so a fresh Codex Cloud workspace can continue | `AGENTS.md`, `CLOUD_HANDOFF.md` |
| Week 2 | W2S1 findings and five-bus allocation stress tests; W2S2 scenario results; post-W2S2 analysis and winner inference | `notes/week2/Saket_Week_2_*`, `runs/week2-*`, `analysis/week2` |
| W3S1 brute force | Ran the Claude-written plan: 1,071-bus screen, strategy families, successive halving | `runs/w3s1-bruteforce` |
| W3S1 MIQP | Implemented the bill surrogate in a separate worktree. Price linearization from finite differences, trust region, feasibility cuts confirmed on the evaluator, robust regret pick F | `analysis/week3/w3s1_miqp`, `runs/w3s1-miqp`, `notes/week3/W3S1_bill_MIQP_deterministic_addendum.md` |
| W3S2 campaign | Siting screen (2,000 buses), development rounds (86 bids, 644 evaluations), 105-lineup frozen comparison, capped-rival sizing, 1,500 vs 1,505 MW, selective 75%, rival 194 copy tests | `analysis/week3/w3s2_*.py`, `runs/w3s2/**`, `notes/week3/W3S2_*.md` |
| W3S2 MIQP siting | 25 MW integer blocks, PSD-projected quadratic bill per lineup, robust regret MIQCPs, 240 solves → 227 bids, fresh 56-lineup validation | `analysis/week3/w3s2_miqp_*.py`, `runs/w3s2/miqp/` |
| Archive | Exact W3S2 CSV, validator output, SHA-256 hashes, study index | `submission_archive/week_3_submission_2/` |

## 4. How the two tools worked together

1. **Claude planned and checked; Codex built and ran.** Claude wrote the plans and specs (W3S1 brute-force plan, W3S1 MIQP spec, W3S2 brute-force plan, rival fields). Codex turned them into code and multi-hour campaigns in the repo. Results came back to Claude threads for review and decisions.
2. **Saket set the direction and made the calls.** Three examples:
   - He refocused W3S1 on bill and bus choice.
   - He brought the "75% won W2S2" idea and the 10 × 150 MW plan to W3S2.
   - He chose the safe W2S2 battery and the ten-site W3S2 bid.
3. **The course evaluator was the judge throughout.** Proxies and MIQPs only proposed bids.

## 5. Practices that kept AI output trustworthy

- Keep official results, reconstructions and simulations separate in every note.
- Campaigns write only to new folders; never touch `submissions/` or earlier results.
- Record timeouts as unresolved, never as cuts.
- Freeze finalists before testing them on unseen lineups.
- Validate every CSV with `ercot-game-check-csv`; upload by hand.

## 6. Where AI got it wrong, and how it was caught

| Claim | What happened | Caught by |
|---|---|---|
| 2–3 hour batteries are enough in W3S2 | 120 MW × 2 h and × 3 h got 0 MW against all-75% rivals | Evaluator runs the same evening |
| W3S1 rivals will copy and crowd | The real class was calm; layout A finished 5th, F would have been 2nd | Official result and replay |
| The 10-hour proxy and frozen-rival MIQP rank bids correctly | Cheapest layouts were cut on the full evaluator | Head-to-head on the full evaluator |
| 1.9 GW is the grid's free capacity | It was one field's joint grid-only award; battery-heavy fields fit 2.4–4.45 GW | Saket's question and a re-check |
