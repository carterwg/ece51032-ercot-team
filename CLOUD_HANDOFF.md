# ERCOT team project: cloud handoff

**State recorded** December 13, 2026. Update this note when new official feedback or a selected submission changes the state below. This document is for a fresh Codex Cloud workspace and uses tracked project files.

## Where to start

- GitHub repository: `carterwg/ece51032-ercot-team`, final archive on **`main`**. Check the branch and pull its latest commits before running an analysis. The course code in `ercot-connection-game/` is already tracked in this repository.
- Read [README.md](README.md#current-submission-2-rules) for the latest instructor rules. Use the [1,500 MW release](configs/rounds/week2_release_1500mw.json) for the Week 2 and 3 cap, grid revision, and scoring inputs. Use the [500 MW release](configs/rounds/finalized_release_500mw.json) for historical Week 1 runs.
- The [bundled course evaluation guide](ercot-connection-game/docs/OFFICIAL_EVALUATION.md) and evaluator describe the earlier carryover and dispatch behavior. Check for the instructor implementation of the latest announcement before running the updated round.
- Treat public results, reconstructed rivals, and modeled counterfactuals as three different evidence levels. A numerical match to public bus totals does not reveal the original private CSVs.

## Final submission

Team 07 confirmed that it submitted [Week 3 Submission 2](submission_archive/week_3_submission_2/) with 1,500 MW of load and 1,505 MW / 6,020 MWh of storage on ten new sites. The archive includes the exact CSV, validation, analysis and stress tests. Official W3S2 feedback was unavailable at closeout. The reported 101 first places in 102 scenarios are model results.

## Earlier rounds

Week 1 is practice and excluded from the final game score. The four scored rounds are Week 2 Submissions 1 and 2 and Week 3 Submissions 1 and 2. Weeks 1–2 do not charge for grid energy. Week 3 does. The system resets to the representative base between weeks.

**Week 2 Submission 2 history.** The instructor announced that Submission 1's awarded loads, generators, and batteries stay connected. Only new Submission 2 sites may be cut. Both submissions' batteries are dispatched together, with each battery's discharge limited by load at its own site. Private generators run at their full awarded output every hour and incur fuel costs in every hour. The published Submission 1 scores and ranking stand.

The [revised instructor CSV](analysis/week2/public_results/new_installations_by_bus_w2s1.csv) totals **12,750 MW** of carried grid load before battery dispatch, from **15,000 MW** of load and **2,250 MW** of local generation. Use its `grid_load_mw` column with the [revised-rule campaign runner](analysis/week2/w2s2_revised_battery_campaign.py). The older public CSV copy, carried grid, and Week 2 Submission 2 results remain useful for historical comparisons. Count the local-generation offset once, then dispatch the retained and new batteries together. Submit only new sites with unused IDs.

The selected Week 2 Submission 2 bid is one 1,500 MW site at bus `6161` with a 1,500 MW / 6,000 MWh battery and zero local generation. The exact CSV passed the course checker and the unused-site-ID check. The analysis records 186 full awards in the original 186 cases and 338 in all 348, including added rival stress tests. [Final CSV](submissions/week2/team07_week2_sub2.csv) · [6161 vs. 6197 comparison](notes/week2/Saket_Week_2_Submission_2_Findings.md#matched-comparison-of-buses-6161-and-6197)

### Historical Week 1 results

The instructor's Week 1 Submission 1 (W1S1) announcement says **9 of 10 teams submitted**, every submitting team requested 500 MW, and 4,355.4 of 4,500 MW was allocated. Our private feedback: **rank 3/9**, **$17.930B**, and **500/500 MW** allocated. Our actual site was 500 MW at bus `6141`, generator 97 MW, storage 99 MW / 396 MWh. The original submitted CSV is archived at [our W1S1 CSV](submissions/week1/team07_week1_sub1.csv). Preserve this archive; its historical `team_id` format differs from the `team07` label used by the local reconstruction.

The **Week 1 Submission 2** deadline was **Sunday, November 29, 2026, 11:59 p.m.** Its announcement required new site IDs and a validated UTF-8 CSV named `teamXX_week1_sub2.csv`, with `teamXX` in every `team_id` cell. A new site could use the same bus as an earlier one.

No final W1S2 CSV is identified in this handoff. Do not mistake a modeled candidate for a selected or uploaded plan.

## Historical evaluator from Week 1 Submission 2

The bundled evaluator uses the instructor's allocation and dispatch update at commit `8bbc45ac`. Allocation weights are each site's grid request, `C − G`, with a quadratic tie-break toward full service. The dispatch tie-break shares equally priced generation in proportion to capacity where the network permits. Saket proposed the allocation change and reported the site-ID scoring bug.

Use the released W1S1 result for the official W1S2 base. The checked-in public bus totals and the carried base in the reproduction bundle are available locally. The bundle's hourly withdrawals come from the nine-team reconstruction. Supply the instructor's carried artifact or withdrawal data if available. The batch CLI accepts prior evaluator output via `--base-load-from`.

The archived W1S1 results and pre-update simulations were produced with the old evaluator. To reproduce them, use a checkout of team commit `adc95b06e6b6894028d163431a7384a430086a3b`. To test W1S2 under the new rules with the existing reconstructed base, pass that fixed base to the [candidate runner](analysis/w1s1_public_reconstruction/week1_s2_candidate.py) and use a fresh output directory. New team run summaries record the evaluator revision.

## What our W1S1 analysis established

The instructor's [public installation CSV](analysis/w1s1_public_reconstruction/new_installations_by_bus_w1s1.csv) and [interactive map](analysis/w1s1_public_reconstruction/grid_map_w1s1.svg) are committed here. The CSV has **post-allocation totals at each bus across all teams**. It contains no team or site IDs. Our [reconstruction](analysis/w1s1_public_reconstruction/results/s1_baseline.json) uses eight inferred rival plans plus ours. It matches the published 4,355.4 MW class total, bus totals to rounding, and the published score order/precision. It is a strong **working hypothesis**, not a unique identification of rival bids. Its modeled generator operating cost for us also differs slightly from the private feedback.

The inferred first-place plan is 25 sites of 20 MW, each with 1 MW local generation. Its modeled score is $18.211B. Our submitted site scored $17.930B. In that reconstructed field, a **500 MW grid-only** request at bus `6141` would have received only **418.914 MW** and scored $15.301B. A C500/G1/no-storage request would have received **499.742 MW** and scored $18.252B. These are jointly reallocated model counterfactuals, not alternate historical results. The [36-case retrospective](analysis/w1s1_public_reconstruction/results/s1_36_case_audit.json) explains why the earlier equipment sizing protected full admission yet spent too much capital for this realized field.

The editable [ten-team S1 runner](analysis/w1s1_public_reconstruction/run_my_ten_team_s1.py) models eight inferred rivals, an imaginary tenth team that copies the 25 × 20 MW inferred leader, and an editable `OUR_SUBMISSION_CSV` string for `team07`. It prints the score, rank, and allocated MW for all ten teams. It is a scenario tool, not a prediction that the absent team will choose that plan.

Before the rule update, one conditional W1S2 simulation carried the **reconstructed** S1 hourly net withdrawals into the base and let rivals repeat their S1 methods. In that field, only about **99 MW** of new class load was admitted. Repeating our G97/P99 S1 plan received zero. A new single C500/G500/no-storage site at `6141` received **500 MW** and scored **$17.259B**. See the [repeat field](analysis/w1s1_public_reconstruction/results/s2_repeat.json) and [G500 candidate](analysis/w1s1_public_reconstruction/results/s2_g500_6141.json). The [five-site study](analysis/w1s1_public_reconstruction/results/s2_five_site_location_report.md) documented the site-ID bug before the fix.

The W1S1 map exposes average bus LMPs, but Weeks 1–2 do not bill energy. The [post-result note](notes/week1/saket_findings_after_w1s1_results.md) contains a labeled Week-3-style hourly-LMP counterfactual; do not apply a simple map-average LMP as an actual Week 1 charge.

## Repository map

| Path | Purpose |
| --- | --- |
| [`analysis/w1s1_public_reconstruction/`](analysis/w1s1_public_reconstruction/) | Committed public files, reconstruction scripts, counterfactual runners, compact result JSON/CSV. |
| [`analysis/week1/carter_week1_material/bus_screening_metrics.csv`](analysis/week1/carter_week1_material/bus_screening_metrics.csv) | Earlier bus screening; a standalone screen, not a guarantee of multi-team admission or score. |
| [`analysis/week1/carter_week1_material/hosting_capacity_all_buses.csv`](analysis/week1/carter_week1_material/hosting_capacity_all_buses.csv) | Standalone hosting-capacity estimates on the earlier base. |
| [`notes/week1/saket_findings_after_w1s1_results.md`](notes/week1/saket_findings_after_w1s1_results.md) | Detailed interpretation, numeric results, caveats, and reproduction commands. |
| [`configs/rounds/week2_release_1500mw.json`](configs/rounds/week2_release_1500mw.json) | Week 2 and 3 cap, grid revision, and scoring inputs. The carryover description predates the latest instructor update. |
| [`configs/rounds/finalized_release_500mw.json`](configs/rounds/finalized_release_500mw.json) | Historical Week 1 team release and 500 MW cap. |
| [`configs/scoring/dispatch_scoring_rules_500mw.json`](configs/scoring/dispatch_scoring_rules_500mw.json) | Matching score settings. |
| [`submissions/`](submissions/) | Deliberately selected/archived submission files; inspect before assuming a candidate was submitted. |
| [`ercot-connection-game/`](ercot-connection-game/) | Full imported instructor evaluator and synthetic scenario package. |
| [`runs/`](runs/) | Selected study evidence is tracked. Generated run caches stay local. |

## Fresh Cloud environment and reproducibility

Use **this GitHub repository and the `main` branch** in a Codex Cloud environment. A separate copy of the repo is unnecessary. A named, reusable Cloud environment is useful for work across desktop, web, and mobile; the existing desktop project may also work with the default environment when its GitHub repo is connected. The [official Cloud environment guide](https://learn.chatgpt.com/docs/environments/cloud-environments) describes the setup. During setup, have Codex use Python 3.11 or newer and run the commands below from the team repository root. The environment needs access to the private GitHub repo and Python package installation. It does not need the Mac's Box folder path.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ./ercot-connection-game
python -m pip install -e '.[test,plot]'
python -m pytest -q
```

To rerun the editable ten-team S1 scenario, edit only `OUR_SUBMISSION_CSV` in [the runner](analysis/w1s1_public_reconstruction/run_my_ten_team_s1.py), then run:

```bash
.venv/bin/python analysis/w1s1_public_reconstruction/run_my_ten_team_s1.py
```

The [post-result note](notes/week1/saket_findings_after_w1s1_results.md#scope-and-reproduction) has the baseline and W1S2 commands. They regenerate data under ignored `runs/`, which can be compute-intensive. Prefer the committed compact result files for initial reading. The course engine evaluates 120 representative hourly periods (five weighted days), not a single-hour proxy.

For an actual submission, use the exact seven-column header:

```text
team_id,site_id,bus_id,connection_capacity_mw,generator_capacity_mw,storage_power_mw,storage_energy_mwh
```

For a four-hour battery, `storage_energy_mwh = 4 × storage_power_mw`. Generator capacity cannot exceed connection capacity. The cap is **1,500 MW per team per submission in Weeks 2 and 3**, and 500 MW in the historical Week 1 release. Validate the final exported file with the course checker and the current team rules, and inspect the CSV itself before upload. Candidate generation or simulation does **not** upload anything to the course portal.

## Working across Cloud tasks

The durable state is Git, not a specific Cloud task's virtual machine. The final W3S2 submission and evidence are on `main`. Check for newer remote changes before pushing. `runs/` and `.venv/` are ignored. Local `Downloads/` files and this chat's screenshots are unavailable in a fresh Cloud task unless committed or reattached. The actual W1S1 feedback values and course announcement from those screenshots are recorded above, while the public CSV/SVG are in Git. Later private instructor feedback or a new official S2 base must be provided to the Cloud task when received. Revisit the original Cloud task to continue its uncommitted work; a new task has its own workspace. See [Using Codex Cloud](https://help.openai.com/en/articles/20001545-using-codex-cloud).

Historical Week 2 Cloud prompt:

> Work in `carterwg/ece51032-ercot-team` on branch `Saket`. Read `AGENTS.md`, the current Submission 2 rules in `README.md`, and this handoff. For Week 2 Submission 2, use the revised instructor CSV and evaluator, retaining Submission 1 assets and applying full private generation and joint battery dispatch. Keep the old carryover results labeled as historical. Show the exact candidate CSV and validation result before recommending upload.
