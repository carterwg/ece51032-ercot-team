# Aggregate Week 1 S1 Hosting-Capacity Audit

> **Aggregate-data scenario only — not actual class-wide dispatch.** The available bus-level CSV does not identify teams or provide hourly dispatch. No other-team submissions were reconstructed.

## Executive summary

The aggregate CSV contains 140 unique bus rows, all with bus IDs present in the released representative package. Its reported totals are 4,355.386 MW `load_mw`, 1,107 MW `generator_mw`, 224 MW `storage_power_mw`, and 896 MWh `storage_energy_mwh`. There are no missing or malformed numeric cells, negative numeric values, duplicate buses, or unknown bus IDs.

The aggregate row for bus 6141 exactly matches Team 7's known submission values: 500 MW connection capacity, 97 MW generator capacity, 99 MW storage power, and 396 MWh storage energy. This is strong evidence that the aggregate likely includes Team 7 and that its columns may represent installed or allocated asset quantities. It does **not** establish the source meaning of `load_mw`, the time basis of any field, or team inclusion conclusively. Repository documentation or source metadata defining this CSV was not found.

Under the supplied workflow's stop condition, the aggregate cannot be safely converted into per-period demand. Therefore:

- The aggregate-load artifact was **not constructed**.
- Hosting-capacity analysis on an aggregate-derived artifact was **not run**.
- No other-team CSVs or hypothetical hourly generation/storage schedules were created.
- A separate Team 7-only full-evaluator reference **did complete**. It is not a class-wide score or an aggregate scenario result.

## Assumptions and verified facts

- **Verified:** Team 7's actual CSV is a single 500 MW site at bus 6141 with 97 MW generator capacity and 99 MW / 396 MWh storage.
- **Verified:** The finalized release uses a 500 MW total connection limit, four-hour storage, 120 representative periods, and Week 1 has energy cost disabled.
- **Verified:** The aggregate file is bus-level only and contains no team IDs, site IDs, period index, generation output time series, storage charge/discharge, or SOC.
- **Unverified:** Whether `load_mw` means requested connection capacity, allocated/served load, another load measure, or a time-specific quantity.
- **Unverified:** Whether `generator_mw` is installed capacity, dispatched output, or another aggregate. It is not assumed to be output.
- **Unverified:** Whether Team 7 is included. The exact bus 6141 match strongly suggests inclusion but is not source documentation.
- **Not assumed:** Aggregate generator or storage capacities are not subtracted from `load_mw`; capacities do not specify hourly output or dispatch.
- **Not assumed:** Static `load_mw` values are not copied into every representative period.

## Input audit

### Aggregate CSV

Path: `C:\Users\RZ1M4L\Downloads\new_installations_by_bus_w1s1.csv`  
SHA-256: `fa5bffe9db51aaa97bcbf456609db45e0ce67f7f123e140e06e75a21a9fec2b7`

Header:

`bus_id,bus_name,area,load_mw,generator_mw,storage_power_mw,storage_energy_mwh`

| Measure | Total | Nonzero bus rows | Interpretation |
|---|---:|---:|---|
| `load_mw` | 4,355.386 MW | 140 | Definition and time basis not documented |
| `generator_mw` | 1,107 MW | 36 | Definition not documented; cannot be treated as dispatch |
| `storage_power_mw` | 224 MW | 3 | Aggregate capacity-like field; not dispatch |
| `storage_energy_mwh` | 896 MWh | 3 | Aggregate capacity-like field; not SOC or dispatch |

All 140 bus IDs exist in the released representative scenario. Bus IDs are unique. There are zero missing cells, malformed/non-finite numeric values, and negative numeric values.

### Team 7 submission

Path: `submissions\week1\team07_week1_sub1.csv`  
SHA-256: `73fcd450797c56da88e52fdf7a061cccf034d9acd12c0327aee8d3349f0a2363`

The canonical validator accepted the CSV with no issues. Its sole site is `w1-s1-0001`, bus 6141, connection 500 MW, generator 97 MW, storage 99 MW / 396 MWh.

See [`input_audit.csv`](input_audit.csv) for field-level totals and [`bus_reconciliation.csv`](bus_reconciliation.csv) for the comparison at the known Team 7 bus. Other aggregate bus rows cannot be assigned to teams from this file.

## Team 7-only reference evaluation

This distinct reference run used only Team 7's actual CSV; it did not include the aggregate CSV or any other teams.

- Configuration: Week 1, Submission 1; finalized representative package and scoring rules; HiGHS; full output; 120 periods.
- Accepted: 1 team (`7`); rejected: 0.
- Valid and feasible: yes.
- Competition scope: `joint`; allocation projection: no.
- Team 7 score: **$17,930,687,149.28**.
- Service fraction: **100%**; served load: 4,379,999.999999067 MWh as reported by the evaluator.
- IT value: $30,763,287,149.28.
- Energy cost: $0.
- Generator operating cost: $0.
- Generator capital cost: $194,000,000.
- Storage capital cost: $138,600,000.
- Site cost: $12,500,000,000.
- Full dispatch files: 120; storage charge, discharge, and SOC output fields are present.

These are Team 7-only reference results, **not** the class-wide Week 1 outcome. The evaluator's `site_net_withdrawal.csv` was generated for Team 7 alone and was not treated as the missing aggregate class time series.

Full outputs are preserved under `runs\aggregate_week1_s1_hosting\team7_solo_reference\`. Team 7's source CSV was copied byte-for-byte into the isolated run input folder.

## Why aggregate artifact and hosting-capacity run were stopped

The supplied workflow requires source documentation to establish that `load_mw` is incremental installed load before adding it to every hour. Searches of repository documentation and code found no provenance or field definition for this external aggregate CSV. The numerical match at bus 6141 is informative but cannot establish whether the aggregate is requested capacity, allocated load, served load, or a different measure. It also cannot establish that the same value applies in every representative period.

Adding `load_mw` to all 120 periods would therefore introduce an unsupported modeling assumption. It could also double-count Team 7 if the aggregate already includes its site. Treating generator capacity as constant output or storage capacity as a dispatch schedule would be equally unsupported. Accordingly, no derived artifact was made and the hosting-capacity CLI was not run.

The hosting-capacity tool can calculate additional one-bus hosting capacity over 2,000 buses and 120 periods, but the gating issue here is input semantics, not just runtime. The current machine has approximately 23.8 GB free on C: and an 11th Gen Intel Core i5-11500H (6 cores / 12 logical processors); no estimate justifies running a scenario built on unverified data.

## Existing analyses and comparison

No aggregate-derived hosting-capacity result exists to compare with `analysis/hosting_capacity_all_buses.csv` or `analysis/bus_screening_metrics.csv`. Existing competition manifests describe separate candidate and repeated-plan tests; they are not a substitute for the missing actual class-wide hourly net withdrawals. No claims about local, corridor, regional, or system-wide hosting-capacity changes can be made from this run.

## Recommended next steps

1. Ask the provider of `new_installations_by_bus_w1s1.csv` for its data dictionary and provenance. Specifically clarify each field's definition, whether `load_mw` is requested / allocated / served load, its time basis, and whether Team 7 is included.
2. If the desired question is **actual post-Week-1 hosting capacity**, request the official full-evaluator `site_net_withdrawal.csv` (or equivalent period-by-period bus net withdrawal) from the instructor. That is the appropriate input to construct the derived base-load artifact.
3. If only a static aggregate is available, obtain written approval to treat `load_mw` as a fixed incremental load in every period, and decide how to handle possible Team 7 double-counting. Label the result a gross-load stress approximation.
4. Once the input interpretation is authorized, validate the derived 120-period artifact before running hosting capacity. Start with a clearly selected bus subset if a full 240,000-problem run is not approved.

## Completed, incomplete, and skipped work

**Completed**
- Aggregate file integrity, row-count, bus-ID, numeric-quality, totals, and Team 7 bus 6141 comparison.
- Team 7 CSV validation.
- Separate Team 7-only full-evaluator run, with all 120 full dispatch periods.

**Skipped by design under the prompt's stop condition**
- Reconstructing per-team submissions from aggregate totals.
- Creating the aggregate static-load artifact.
- Class-wide or aggregate full-evaluator run.
- Aggregate-derived hosting-capacity run.
- Numerical comparison of aggregate-derived hosting capacity to existing baselines.
