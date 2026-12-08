# Week 2 Submission 1 experiments

[Week 2 Submission 2 scenarios and results](results/submission2/README.md)

[Saket's findings](../../notes/Saket%20Week%202%20S1%20Findings%201.5%20gw.md)
summarize these conditional simulations. The saved tables cover the bus screen,
grid-only site splitting, mixed-rival line siting, the 198 MW threshold at
`b02389`, and the bus 5033 equipment studies. The matched inputs are described
by the runners and verified with per-rival hashes. Study outputs are under
[results](results/). Fresh runs write to the ignored `runs/` directory. The
[maximin](results/maximin/) and [middle-ground](results/middle_ground/)
tables record additional strategy comparisons. See their coverage columns for
which modeled fields each candidate completed.

The [five-bus verification](results/five_bus_search/final-5358/) includes the
frozen bid, exact rival requests, allocation results and CSV audit. The result
archive also includes the [15 follow-up cases](results/five_bus_search/followup-15/),
[14 battery-only cases](results/five_bus_search/rival-storage-14/) and
[12 generation-plus-battery cases](results/five_bus_search/rival-hybrid-12/).

## Reproduce the grid-only studies

Use the instructor's grid revision 2 at
[`7a402e7`](https://github.com/MhaoMou/ercot-connection-game/commit/7a402e772a10d018755f866f45c4112f04b0ce3a)
and a working Gurobi license. Check out that revision separately from this
repository. Set `ERCOT_WEEK2_EVALUATOR` to its absolute path and run from this
repository's root. The separate checkout supplies the exact instructor code,
1,500 MW rules, and grid revision used for the recorded simulations.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e "$ERCOT_WEEK2_EVALUATOR" -e . gurobipy scipy
export PYTHONPATH="$ERCOT_WEEK2_EVALUATOR"
python analysis/week2/site_split_stress.py --output runs/week2-site-split/main
python analysis/week2/site_split_stress.py --output runs/week2-site-split/main --transmission-check
python analysis/week2/line_siting.py
python analysis/week2/line_siting.py --lines-only
python analysis/week2/line_siting.py --ramp-only
python analysis/week2/line_threshold.py
```

## Reproduce the five-bus stress tests

Use the same instructor checkout and Gurobi setup. The runners read the
committed verification inputs and write fresh evaluations under
`runs/week2-five-bus-search/`. Each uses the frozen bid at `2011`, `5015`,
`5179`, `5358`, and `8155`, with 300 MW requested at each bus. The source
scenario fingerprint is `ff415fd011f7af7c11774d53b68086ccc94089ae6230ff614d97dea2ebbc33b9`.

```sh
python analysis/week2/five_bus_followup.py
python analysis/week2/five_bus_rival_storage.py
python analysis/week2/five_bus_rival_hybrid.py
```
