# Week 2 Submission 2 scenario results

The [research notes](../../../../notes/week2/Saket_Week_2_Submission_2_Findings.md)
trace the decision from one large site through the site splits and the final
single-site screen. All awards and ranks here are simulation results. Each
field has nine modeled rivals requesting 1,500 MW apiece. Their site locations,
local generation, and storage vary by scenario.

| Plan | Full awards in 186 scenarios | First-place finishes | Average score rank |
| --- | ---: | ---: | ---: |
| Three 500 MW sites | 169 | 138 | 1.48 |
| One 1,500 MW site at bus 6161 | 186 | 141 | 1.29 |

## Scenario sets and results

| Set | Full rival bids | Scenario-level results | Supporting evidence |
| --- | --- | --- | --- |
| Original 54 | [Scenario library](original_54/scenario_library.json) | [Site-split comparison](original_54/scenario_comparison.csv) | [Three-site selection](original_54/three_site_selection.json) |
| Expanded 100 | [Scenario library](expanded_100/expanded_scenario_library.json) | [Site-split comparison](expanded_100/scenario_comparison.csv) | [Family summary](expanded_100/family_summary.csv), [generation manifest](expanded_100/generation_done.json), [evaluation checks](expanded_100/verification.json) |
| Three-site stress, 32 | [Scenario library](three_site_stress_32/scenario_library.json) | [Stress results](three_site_stress_32/scenario_stress_results.csv) | [Forced-full replays](three_site_stress_32/force_full_comparison.json) |
| All 186 | [Combined scenario library](single_site_186/scenario_library.json) | [Single-site and three-site comparison](single_site_186/scenario_awards_and_ranks.csv) | [Ten-bus screen](single_site_186/screen_summary.json), [finalist selection](single_site_186/selection.json), [summary](single_site_186/comparison_summary.json) |

The single-site CSV includes the modeled first-place team and each of our
two bids' award and score rank in every case. Its scenario group and name
identify the corresponding entry in the combined scenario library.

The validated bids used in these simulations are available as CSVs
for [one site at 6161](candidates/1x1500_bus_6161.csv),
[three sites](candidates/3x500.csv), [five sites](candidates/5x300.csv),
and [fifteen sites](candidates/15x100.csv).

## Carryover and allocation

The [revised instructor CSV](../../public_results/new_installations_by_bus_w2s1.csv)
reports 15,000 MW of Submission 1 load and 2,250 MW of local generation.
The simulations use its **12,750 MW** of net grid load before battery
dispatch. The [retained-site reconstruction](inputs/inferred_s1_retained_site_assets.json)
uses site-level storage assignments checked against the
[published bus totals](inputs/s1_public_bus_totals.json).

Submission 1 assets remain connected, and only new Submission 2 sites can
be cut. The simulations dispatch both submissions' batteries together and
limit discharge to what each site's load can absorb. Private generators run
at their full awarded capacity every hour and incur fuel charges for every
modeled hour. Fully backed sites receive their full allocation. The published
Submission 1 scores and ranking stand.

The expanded and final comparisons use the same revised carryover, scoring
rules, and native grid. Their manifests record the input fingerprints and
the 120-hour horizon. The [historical results](historical/) support earlier
sections of the notes, including runs made before the carryover revision.
