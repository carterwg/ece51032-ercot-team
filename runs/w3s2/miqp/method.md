# W3S2 optimization and verification

[Decision](report.md) · [Model](../../../analysis/week3/w3s2_miqp_model.py) · [Full evaluation](../../../analysis/week3/w3s2_miqp_eval.py) · [Test on fresh lineups](../../../analysis/week3/w3s2_miqp_validate.py)

## What carried over from W3S1

The [W3S1 deterministic comparison](../../w3s1-miqp/deterministic/report.md) shows a $9.53M mean saving against layout B in 21 jointly full cases. The robust layout cleared six additional award checks. The cheapest mean-bill layout had three confirmed cuts. I reused the [W3S1 quadratic approximation](../../../analysis/week3/w3s1_miqp/model.py), its 25 MW load increments and its process of testing proposals against the full dispatch model.

For W3S2, relocating a site changes who receives service, including which of the nine other players can take a full award. Each full replay therefore solves the allocation and the 120 hours of dispatch again, with the reconstructed W3S1 sites connected and each battery restricted to serving its own site on discharge. Only the new sites are eligible for cuts. Each team is scored at the resulting awards and prices.

## What the model selected

- **Decision variables.** Integer 25 MW connection blocks and binary site openings. The total is 1,500 MW of new demand, with no private generation. Siting trials used up to 8, 9, 10 or 11 sites. The first minimum size was 50 MW and later runs allowed 25 MW. I imposed search bounds for individual site headroom, correlated buses, changes per site and total demand moved. Those are search choices.
- **Battery.** I held total storage at 1,505 MW with four hours of energy, and redistributed the 5 MW above load using fixed rules for each candidate. The selected 11-site layout carries forward the relative extra MW at retained sites. New sites receive weights of 0.5% of their MW, bounded between 0.25 and 1. All weights are rescaled to sum to 5 MW. The underlying optimization selected locations and load. It did not optimize arbitrary battery sizes. The separate 75% sensitivity was a peak-hour screen only.
- **Data.** The first fit used 40 buses across 12 deliberately challenging lineups. Each of the 39 perturbations balanced the load change at 2113. Together with the reference this gave 480 full simulations. Later I recentered on a promising ten-site proposal for 18 more directions and a reference across ten lineups, another 190 full simulations.
- **Approximation.** At occupied sites I computed cost from priced purchases per awarded MW. For unused sites a price-taking four-hour storage calculation supplied an initial value. I estimated how those rates changed with load, symmetrized the response and projected it onto the positive semidefinite cone. Centering the quadratic at the reference preserves the estimated gradient there. For score-oriented runs a separate first-order shortfall estimate charges approximately $34M per lost MW.
- **Objectives.** I used mean-cost and single-lineup MIQPs, then robust models with a maximum across quadratic scenario costs. The latter are convex mixed-integer quadratically constrained programs. The 11-site result minimizes the worst modeled increase in the electricity bill relative to the reference plus 5% of the mean increase, within [one set of siting bounds](../../../analysis/week3/w3s2_miqp_balance.py). Other runs tested worst bill, worst score shortfall from the best observed probe, and worst margin. None directly certifies a globally optimal rank for the nonlinear game.
- **Stopping rule.** Each proposal had a two- or three-second Gurobi limit, a 0.2% relative gap or a $350,000 absolute gap in the approximate objective. The eight stages attempted 240 solves and generated 227 distinct bids across 224 different load layouts. Three constrained runs returned no candidate. One hit the time limit with the original layout. I stopped further siting changes once the 11-site option had won all 46 original comparisons, then finished independent checks.

## How I steered the run

1. I ruled out an early ten-site option after it recovered 196 and 201 but lost 173 and 190. In 190 it received only 1,079.45 MW. The award fell by 272.46 MW at 2113, 125 MW at 8159 and 23.09 MW at 3056.
2. I screened smaller allocations in the affected areas. Adding 25 MW at 6076 to the early layout changed 201 back into a loss. Large blocks at 3041 introduced cuts in 176 and 209. I removed those exposures from later runs.
3. I reduced exposure at 7079 in the price-crowding case and varied the split between 8159 and the other 8000-series buses. The final 11-site alternative shifted 650 MW of requests from the original locations. Its margin in case 173 stayed positive. Its exact [solver record](balance/log.json) is named `balance_bill_regret1`.
4. A warm-start peak-day linear screen helped decide where to spend simulation time. That screen omits the quadratic allocation tie-break and uses reference price estimates. All rankings in the decision report use complete 120-hour results. Results from incomplete panels are excluded from the decision tables.

## How to read the evidence

- The 46 original lineups include 42 synthetic fields and four hand-constructed scenarios. They informed the search. I froze the [five bids](validation_bids.json) before testing them in [28 additional lineups](validation_fields.json), four per rival family, using fresh seeds.
- Three challengers tied at 73 overall wins in the first 74 tests. I ran one [tie-break panel](tiebreak_fields.json) of 28 more lineups, with the next 28 seeds from the same generator. It included the original and all three tied bids, with no changes to any site. The lower-cost option finished at 70 wins and did not enter the tie-break. The separate panels preserve the sequence of decisions. The 56 new lineups were excluded from optimization. These are designed tests, so frequencies do not estimate the probability of winning the actual submission.
- Each rival requested 1,500 MW. At each rival site, battery power was capped at connection capacity less private generation. Our own battery power can exceed load. Holding it at 1,505 MW was a modeling choice.
- Overall means we start level with the modeled nearest competitor and use the scenario's estimated deficits for the others. The round-only calculation sets all deficits to zero. First means outright first to a one-cent computational tolerance. The risk rule scores one point for an overall first and deducts two for each overall rank of fourth or lower. [Standings sensitivity](checks.csv) swaps the zero deficit with every possible rival while leaving the physical outcomes unchanged. Its nine repetitions per lineup are dependent comparisons.
- Award MW measure the constant connection amount granted. Full service requires every requested site to be fully awarded. Effective price divides the discounted game bill by awarded MW times weighted hours. Load-weighted LMP uses the constant demand profile. Price comparisons use only cases where both bids were served in full. A lower bill caused by a cut is not counted as a price saving.
- The [independent W3S2 tests](tests_w3s2.log) passed with `--noconftest`. The repository-wide [test setup](tests.log) fails on an existing undefined `FINALIZED_CAPACITY_MW` in `src/team_strategy/contracts.py`. The simulation, score reconciliation and course CSV validator do not import that setup.

## Recheck the results

The [finalist metrics](finalists.csv) and [paired results](all_cases.csv) can be read without a solver. For a fresh replay, run the commands below from the team repository with the project dependencies and a Gurobi license. The commands regenerate the grid matrices and any missing dispatch files. They can take considerable time. The original and submitted CSVs are checked separately.

```sh
export PYTHONPATH=.:analysis/week3:ercot-connection-game/src
export W3S2_RETRY=2
.venv/bin/python -c "from w3s2_grid import prepare; prepare()"
.venv/bin/python analysis/week3/w3s2_miqp_eval.py run --bids balance_bill_regret1 balance_bill_regret5 balance_bill_regret3 target_bill_regret8 target_regret1 wide_spare wide_regret8 flow_bill_4_0 pivot_regret3 --tag final
.venv/bin/python analysis/week3/w3s2_miqp_validate.py --bids balance_bill_regret1 balance_bill_regret5 pivot_regret3 wide_spare --workers 6 --seconds 620
.venv/bin/python analysis/week3/w3s2_miqp_validate.py --bids balance_bill_regret1 balance_bill_regret5 pivot_regret3 --tiebreak --workers 7 --seconds 620
.venv/bin/python analysis/week3/w3s2_miqp_report.py --bids balance_bill_regret1 balance_bill_regret5 balance_bill_regret3 target_bill_regret8 target_regret1 wide_spare wide_regret8 flow_bill_4_0 pivot_regret3 --fresh --export balance_bill_regret1 balance_bill_regret5 pivot_regret3
.venv/bin/python analysis/week3/w3s2_miqp_194.py
```

The archive retains the bid definitions, solver decisions, reference outcomes and paired tables. Generated probe arrays and intermediate dispatch caches remain local. The [submitted file](../../../submission_archive/week_3_submission_2/team07_week3_sub2.csv) matches the ten-site candidate in the balance_bill_regret5 folder.
