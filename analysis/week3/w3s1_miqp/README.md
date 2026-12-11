# W3S1 minimum-bill siting

Run from the worktree root with the adjacent checkout's Python environment.
The adjacent checkout supplies read-only field and bus-screen artifacts.
Set `W3S1_MAIN` if that checkout has a different name or location.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
../ece51032-ercot-team/.venv/bin/python -m analysis.week3.w3s1_miqp.intake --workers 2
../ece51032-ercot-team/.venv/bin/python -m analysis.week3.w3s1_miqp.awarded_campaign --workers 8
```

The corrected study consumes exact per-site awards under
`runs/w3s1-miqp/rival_awards/fields_awarded/` and extraction status from
`rival_awards/extract.log`. Intake can start while extraction is in progress.
It limits compute to two workers, checks each reference replay as it becomes
available, and collects initial sensitivities when capacity is free. The
study then reuses the MIQP and trust-region workflow, keeps Team 07 at 1,500
MW, and holds rivals at their awarded assets rather than reallocating them.

The previous `campaign` and `probe` commands reproduce the superseded
whole-class full-award study. Their caches are separate from
`awarded_study/`. The small model and solver regression tests can be run with
`python -m unittest analysis.week3.w3s1_miqp.test_model -v`.

The 1,500 MW study uses the tracked instructor representative release and
matching scoring rules. The separate 500 MW historical team release is not
the configuration of this experiment. No submission files are changed.

The corrected pipeline redispatches sensitivities with exact daily storage
cycles and no allocation, scores them with the course dispatcher and scorer,
and reruns the full course evaluator for the candidate-specific crowding gate. It writes content
keys and field hashes, per-field scores, model coefficients, trajectory,
gate results, checker output, and a recommendation below
`runs/w3s1-miqp/`. The numerical solvers may choose different optimal LMP
duals in degenerate cases.

By default the iteration cutoff is 20:30 Eastern. The final selection and
gate start separately, and incomplete work is checkpointed to the report.
