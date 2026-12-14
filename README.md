# ece51032-ercot-team

Private repository for the ECE51032 project.

For the latest instructor announcement, start with the [current Submission 2 rules](#current-submission-2-rules).

For work from a fresh Codex Cloud workspace, start with the
[cloud handoff](CLOUD_HANDOFF.md). Codex also reads the concise
[repository guidance](AGENTS.md) automatically.

Start with the [step-by-step strategy development guide](docs/STRATEGY_DEVELOPMENT.md)
for setup, what to edit, testing, evaluation, and choosing a submission.
Interpret saved results with [main_template.ipynb](notebooks/main_template.ipynb),
the reusable plot notebook for all strategies. See its [usage guide](notebooks/README.md)
for notebook dependencies, inputs, and exports.
The [ten-team findings](findings/Ten_teams_500_MW_comparison.md) cover the current field of nine opponents.
Executed reports are also available for the [bus 1001 baseline](notebooks/01_full_generation_baseline.ipynb)
and [Carter's bus 6141 strategy](notebooks/02_carter_rank1_cg.ipynb).
See the [strategy findings for team discussion](notes/general/Saket_Strategy_Discussion.md)
for the ten-team corridor, S1 equipment, and S2 carryover results.

## Repository layout

| Folder | What it holds |
| --- | --- |
| [`deliverables/`](deliverables/) | Final hand-ins: the [W3S2 deck, report and AI sessions summary](deliverables/w3s2_final/), PDF reports, and the site-ID reproduction bundle (folder and zip) |
| [`submission_archive/`](submission_archive/README.md) | Every submitted bid by round, with results, rival notes and hashes |
| [`submissions/`](submissions/README.md) | The exact CSVs submitted each week, with short notes |
| [`notes/`](notes/README.md) | Research notes, split into `general/`, `week1/`, `week2/` and `week3/` |
| `analysis/` | Analysis scripts and outputs: `week1/`, `week2/`, `week3/`, plus cross-round studies (`strategy/`, `clustering/`, `garcia_validation/`, audits). `run_database.csv` and `experiment_log.csv` are written by the experiment runner |
| [`findings/`](findings/README.md) | Markdown run records with scores, energy, binding lines and counterfactuals, updated by experiment commands |
| `runs/` | Generated campaign outputs (W3S1 brute force, MIQP, head-to-head, W3S2) |
| `src/team_strategy/`, `src/experiment_runner.py` | Team strategy package and experiment runner |
| `configs/`, `tests/`, `notebooks/` | Round configs, scenarios and scoring rules; tests; plot notebooks |
| `docs/` | Team workflow guides, and the course tutorial in `docs/course/` |
| `ercot-connection-game/` | The course repository, imported as a Git subtree. See its [README](ercot-connection-game/README.md) |

## Current Submission 2 rules

The instructor's Week 2 update changes how Submission 1 carries into Submission 2.

- **Submission 1 assets stay connected.** Keep each original site's awarded load, generators, and batteries at their buses. Only new Submission 2 sites can be cut. The evaluator dispatches batteries from both submissions together, and each battery's discharge is limited by the load at its own site.
- **Private generators run at full awarded capacity every hour.** Their output offsets their own site's load, even when grid energy is cheaper or free. Fuel costs apply every hour. A fully backed site (`G = C`) receives its full allocation. The instructor kept the published Submission 1 scores and ranking.
- **Week 2 starts with 12,750 MW of carried grid demand before battery dispatch.** The revised `new_installations_by_bus_w2s1.csv` reflects 15,000 MW of awarded Submission 1 load minus 2,250 MW of local generation. When using its net load column, apply any subsequent battery dispatch to that net load. When modeling from gross load and explicit generators, derive the same net load by deducting their output once.
- **Submission 2 CSVs contain only new sites.** Use site IDs unused in Submission 1. The evaluator carries the prior sites and assets into the model.

The [revised-rule campaign runner](analysis/week2/w2s2_revised_battery_campaign.py) implements the announcement using the course grid model and scoring inputs. It defaults to the [imported instructor CSV](analysis/week2/public_results/new_installations_by_bus_w2s1.csv), which has both gross `load_mw` and net `grid_load_mw`. The batteries are modeled at inferred Submission 1 sites checked against the published per-bus totals.

Run the 54 fields from the repository root with Gurobi and a fresh output directory.

```bash
python analysis/week2/w2s2_revised_battery_campaign.py \
  --method matrix --workers 2 --output runs/w2s2-15-site-rerun
```

The bundled course CLI and the existing release JSON's carryover description still reflect the previous rules. Earlier Week 2 Submission 2 runs remain historical comparisons.

## Team setup

From this team repository root (Python 3.11+):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ./ercot-connection-game
python -m pip install -e '.[test,plot]'
python -m pytest -q
```

Use this root-level `.venv` for both team and instructor tools. It stays active
when you change directories. In a new terminal, activate it from the team
repository root with `source .venv/bin/activate`.

Generate a Week 2 baseline candidate with C = G and the 1,500 MW cap:

```bash
team-strategy propose \
  --config configs/strategies/full_generation.json \
  --team-id YOUR_TEAM_ID --week 2 --submission 1 \
  --output-dir runs/baseline-w2s1-001
```

This validates and records a candidate; it does not run dispatch or upload a
submission. Existing output directories are never overwritten. The current
local Submission 2 CLI expects a carried-base-load package via `--scenario-dir`
and our actual S1 CSV via `--prior-submission`. See the
[current Submission 2 rules](#current-submission-2-rules) before using local
evaluation output for the updated round.

See [architecture](docs/ARCHITECTURE.md), [adding a strategy](docs/strategies/full_generation.md),
and [normalization and risk reporting](docs/SCORING.md).
The [Carter rank-1 variant](docs/strategies/carter_rank1_cg.md) uses bus `6141`
with the same C = G capacities as the baseline.
The CLI defaults to the [1,500 MW release](configs/rounds/week2_release_1500mw.json)
for Weeks 2 and 3 and the [500 MW release](configs/rounds/finalized_release_500mw.json)
for Week 1. See the [round settings](configs/rounds/README.md) for the grid and
scoring rules each release uses.

The [Week 2 hosting-capacity notes](submissions/week2/week2_notes.md) give the
grid and candidate set used for the refreshed screen.

## Corridor analysis and strategy comparison

[Part 1](analysis/clustering/part1/report.html) records signed bottleneck groups,
PTDF similarity, and directional electrical interactions for 101 candidates.
Its groups describe shared constraints; they do not predict competitors' choices.

The historical Part 2 study evaluates ten teams at **500 MW per team per submission**. It compares
one, two, and five sites using standalone hosting rank and Part 1 bottleneck/PTDF
selection. The matched policies are grid only, C = G in S2, and C = G in both
submissions. A separate sizing comparison tests 125, 250, and 375 MW of S1
generation with full S2 backup. All nine rivals use the same plan within each field.

From the repository root:

```bash
export PYTHONPATH=src:ercot-connection-game:ercot-connection-game/src
.venv/bin/python -m team_strategy.experiments.ten_teams --jobs 7
```

The report verifies the request CSVs and all ten teams' S1 carryover before
writing the [comparison](findings/Ten_teams_500_MW_comparison.md) and each
campaign's findings. Saved game scores and hourly line-relief results appear
with their respective evidence. Regenerating findings preserves personal notes.
Raw evaluations and diagnostic caches live under `runs/`. Links to local
solver evidence work after generating the corresponding runs. To use a new
experiment directory, set `--output` and `--summary`. To regenerate reporting
from saved dispatch, run `python -m team_strategy.experiments.ten_team_report`
and point `--run` at the saved experiment.

The [S1 battery study](findings/Battery_S1_comparison.md) compares generator and
four-hour storage sizes at bus 6141 against fields with rival generation and
storage. The [targeted optimization](findings/Battery_S1_targeted_optimization.md)
compares three finalists and two benchmarks across 36 distinct four-round
campaign fields. The [1 MW refinement](findings/Battery_S1_1MW_local_search.md)
records the cheaper S1 build and its exact allocation in each field. Run the
initial sweep with `python -m team_strategy.experiments.battery_s1` and regenerate
the Markdown from saved evaluations with `python -m team_strategy.experiments.battery_s1_report`.

## Instructor tools and updates

With the root-level environment activated, run course commands from
`ercot-connection-game/` so that data paths resolve. Starting from the team
repository root:

```bash
cd ercot-connection-game
ercot-game-check-csv --file examples/eight_team_round/submissions/team-01.csv
cd ..
```

For the course tutorial notebooks, install the optional dependencies into the
same environment from the team repository root:

```bash
python -m pip install -e './ercot-connection-game[tutorial,test]' pandas
```

For historical reproduction, the bundled evaluator includes the instructor's rule update at commit
[`8bbc45ac`](https://github.com/MhaoMou/ercot-connection-game/commit/8bbc45ac1fc75a058c516ba530abafb13fe5875e).
From Week 1 Submission 2 onward, constrained allocation maximizes served grid
request, `α × (C − G)`, with a quadratic tie-break toward full service.
Batteries remain available for grid dispatch. Under that evaluator, equally
priced team generators share dispatch in proportion to capacity where the
network permits. The [latest instructor rules](#current-submission-2-rules)
require full private generator output.
The [updated tutorial](ercot-connection-game/docs/student_tutorial/tutorial.pdf)
and [assignment source](ercot-connection-game/docs/student_tutorial/assignment.tex)
are in the bundled course directory.

For historical Week 1 simulations, use the matching released result or the
documented reconstructed base and write outputs to a fresh run directory.
The [cloud handoff](CLOUD_HANDOFF.md) identifies the historical evaluator
revision and the provenance of the available base data.

To import future course updates, run from the team repository root on your
working branch, then review and test the changes:

```bash
git subtree pull --prefix=ercot-connection-game https://github.com/MhaoMou/ercot-connection-game.git main --squash
```
