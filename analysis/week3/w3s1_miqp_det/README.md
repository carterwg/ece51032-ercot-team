# W3S1 deterministic and robust siting

Run from the worktree root using the adjacent checkout’s Python environment.
The campaign reads the shared MIQP source and cache without writing to them.
`-B` and the environment below suppress bytecode in the imported source tree.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
../ece51032-ercot-team/.venv/bin/python -B -m analysis.week3.w3s1_miqp_det.campaign --workers 3
```

The representative **1,500 MW** course experiment is distinct from the
repository’s finalized **500 MW** release. A study CSV is not a submission under
the 500 MW cap.

Output is isolated under `runs/w3s1-miqp/deterministic/`. Start with `report.md`
or `matrix.csv`. `campaign.json` contains case status, provenance, the solver
trajectory, the task-1 regret baselines and the crowding gate. Model inputs and
PSDs are saved by layout hash and field in `coefficients/`. New exact cases and
course evaluator gate cases save their complete scores in `exact/`. The
head-to-head input fields and parent MIQP cache remain untouched.

The budget is at most two process workers while the rival-award extraction is
active, rising to three once all 21 fields have a terminal extraction status,
with one thread per Gurobi model. The CLI uses 22:00 Eastern as its final
computation cutoff and checkpoints the report and matrix on partial completion.
It may wait for the parent study's expected-
value finalists, without running extra solves during that wait. For an
immediate comparison against only currently published parent results, use
`--wait-expected-minutes 0`.

Frozen-award fields use the exact course scaling of all rival assets using
the per-site fractions in the extractor evidence. B is the primary
reference, with A used for validating the fields that were extracted at
A instead. Only Team 07 has to be served at 1,500 MW. The three C2 gate
fields still run the full evaluator with common allocation enabled.

After the campaign, check the matrix against its exact records and run
the course CSV checker on the gate targets:

```sh
../ece51032-ercot-team/.venv/bin/python -B -m analysis.week3.w3s1_miqp_det.verify
```
