# Team 07 · W3S2 with rival storage capped at load

> **Earlier W3S2 study.** Team 07 later submitted the [ten-site, 1,505 MW battery bid](../../submission_archive/week_3_submission_2). This note records the decisions and assumptions at this stage of testing.

**For the stated priority of exact full awards followed by the electricity bill, the [ten-site 1,508 MW split](../../runs/w3s2/choices/capped_split_1508/team07_week3_sub2.csv) leads the eight choices on the 49-case test.** It received 1,500 MW in 40/49 cases and saved an average $1.41M on grid energy on the 33 common full awards. Battery capital fell by another $16.80M. **For rank protection and total MW served, I would keep the original eight-site 1,520 MW file.** It won 45 times versus 43, with zero fourth-place or worse finishes for either. It averaged 1,499.34 MW versus 1,494.51 MW. Neither met the 95% first-place and 100% full-award targets. No file was switched or submitted.

**The choice depends on the rival mix.** Outside the seven cases with five fully backed rivals, the original led 36 to 33 on full awards in 42 cases. Within those seven the split led 7 to 3. If the relative composition of each group stays fixed and the five-rival group gets more than 1/9 of the weight, the split leads on full awards. Below that threshold the original leads. The test used 7/49. That threshold compares just these two bids. We do not know the actual chance of that rival mix.

[Interactive comparison](../../runs/w3s2/cap_results/compare.html) · [Earlier eight-site CSV](../../runs/w3s2/choices/lp_trim_1520/team07_week3_sub2.csv) · [Ten-site 1,508 MW CSV](../../runs/w3s2/choices/capped_split_1508/team07_week3_sub2.csv) · [Original model and checks](W3S2_method.md)

## The Week 2 lesson

A 1,500 MW award with 1,125 MW of batteries explains the reported $53.215B Week 2 winning score. It saves $525M versus equal battery and load. The [published bus totals](../../submission_archive/week_2_submission_2/new_installations_by_bus_w2s2.csv) combine teams. They also fit [another award and battery combination](../../submission_archive/week_2_submission_2/rival_strategies.md), and 13 buses had more storage power than awarded load. A team can oversize individual sites and still stay at or below 100% in aggregate. We modeled the stricter assumption that each competing site has battery power at or below net new load.

Week 2 carried forward 12,750 MW of net load and [billed no grid energy](../../submission_archive/week_2_submission_2/result.md). Week 3 carries 15,000 MW, leaving about 3,114 MW at period 109 before storage. Week 3 charges for purchases, including battery charging. A fully served MW is worth roughly $34M in ten-year score at these prices, so a cut of about 15–16 MW can erase $525M of storage savings.

**A quiet bus can still lose load.** In [development case 001](../../runs/w3s2/cap_geo/fields.json), none of the other teams requested grid-dependent new load on our ten bypass buses. At the same sites and with the same rivals, 1,125 MW of storage earned 113.35 MW, 1,500 MW earned 1,374.39 MW and 1,515 MW earned all 1,500 MW. Class-wide power and energy limits across several hours and shared transmission constraints matter. A single award fraction applies across all hours. The allocator maximizes class service before breaking ties. There is no explicit priority queue sorted by battery ratio.

## Main comparison

All 49 synthetic fields have nine rivals. Six cases each sample historical, heavy storage, low-price, hosting, dispersed, generation and optimized strategies. Seven extra cases each include five rivals with 1,500 MW of batteries on 1,500 MW of load, a 75% rival, a partially self-powered rival and two fully self-powered rivals. The starting lead is zero over the nearest rival. Other gaps are inferred. First means outright first on cumulative score. A fourth-place finish or worse costs two wins. The cases are examples, so the counts give no guarantee of future rank.

| Sites and storage MW | Full | ≥1,499 MW | Mean MW | Lowest MW | First | 4th+ | Both full | Grid saving | Saving incl. storage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 original · 1,520 | 39 | 48 | 1,499.34 | 1,471.37 | 45 | 0 | — | — | — |
| 10 Week 2 style · 1,125 | 5 | 5 | 518.19 | 0.00 | 7 | 36 | 5 | −$57.98M | $495.02M |
| 10 split · 1,500 | 27 | 27 | 1,403.89 | 980.41 | 37 | 1 | 26 | $0.39M | $28.39M |
| 10 split · 1,508 | 40 | 43 | 1,494.51 | 1,414.69 | 43 | 0 | 33 | $1.41M | $18.21M |
| 10 avoid 7080 · 1,515 | 27 | 33 | 1,431.69 | 828.94 | 41 | 3 | 25 | −$18.98M | −$11.98M |
| 10 mixed · 1,489 | 34 | 34 | 1,479.99 | 983.95 | 44 | 1 | 33 | −$1.69M | $41.71M |
| 8 original · proportional 1,508 | 36 | 46 | 1,497.50 | 1,441.52 | 44 | 0 | 36 | $0.17M | $16.97M |
| 8 original · 75% at 1041, 1,489 | 35 | 38 | 1,495.21 | 1,461.68 | 45 | 0 | 35 | −$0.79M | $42.61M |

The first six bids were fixed before this comparison. The last two revisit these same fields after inspecting the first results. The 25-case sizing test on fresh rival bids below reports them separately. Bills and costs are discounted ten-year values. Each saving is relative to the current 1,520 MW bid on cases where **both** got exactly 1,500 MW. Negative savings mean a larger bill. Different pairs can have different cases in common.

* The 75% bid uses ten hypothetical 150 MW sites. It won all five of its full awards, but had 17 zero awards. In four other layouts at 75%, none of the [28 development trials](../../runs/w3s2/cap_pilot/summary.md) got a full award.
* With the current bid, nine cuts were under 0.5 MW and consistent with the allocation tie-break. Forcing a full award in each changed the maximum class allocation by less than 0.000001 MW. The one larger loss was 28.63 MW at 7187. All ten shortfalls still count. Bus 1041 averaged $14.01/MWh at full award versus $20.12–20.56/MWh at our seven other sites, including charging. That local result is specific to the 100 MW block.
* The ten-site 1,508 MW split reduces bus 7080 from 675 to 500 MW, adds 7390 and 7126 and sizes battery power proportionally. Compared with the current bid it gained seven full awards, lost six and lost two outright wins. It saved $1.41M in electricity and $16.80M in batteries on the 33 common full awards. Its grid bill was lower in 19 of those 33. The two average bills on that matched set were $1,836.18M for the split and $1,837.59M for the original. It lost a maximum of 85.31 MW, compared with 28.63 MW on the current bid.
* In the seven cases with five fully backed rivals, the ten-site split at 1,508 MW got all 1,500 MW seven times. At 1,500 MW of storage, the same ten buses got zero full awards. The eight-site reference got three full awards and at least 1,499.5 MW in all seven. Both bids above 100% won all seven.

[Main cases](../../runs/w3s2/cap_results/main_cases.csv) · [Paired bills](../../runs/w3s2/cap_results/main_paired.csv) · [Bus-level charges](../../runs/w3s2/cap_results/main_buses.csv) · [Rival mixes](../../runs/w3s2/cap_results/main_families.csv) · [17 standings assumptions](../../runs/w3s2/cap_results/main_standings.csv)

## Fresh sizing comparison

We kept the eight sites fixed for the first five bids. The +1 MW bid puts exactly 1 MW extra at each bus. The proportional 1,508 MW bid instead gives every site about 0.533% extra. The selective bid sizes storage at 75% of the 100 MW load at bus 1041 and 101% elsewhere. The final bid moves the 75 MW from 7187 to 7150 (+65 MW) and 1041 (+10 MW) and sets 101% everywhere. These 25 fresh cases include three per sampled family and four with five fully backed rivals.

| Sites and storage MW | Full | ≥1,499 MW | Mean MW | Lowest MW | First | 4th+ | Both full | Grid saving | Saving incl. storage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 original · 1,520 | 22 | 25 | 1,499.95 | 1,499.50 | 22 | 0 | — | — | — |
| 8 original · 1,500 | 16 | 16 | 1,433.47 | 1,166.49 | 22 | 0 | 16 | $0.29M | $28.29M |
| 8 original · +1 each, 1,508 | 18 | 18 | 1,498.61 | 1,491.24 | 22 | 0 | 18 | $0.29M | $17.09M |
| 8 original · proportional 1,508 | 21 | 23 | 1,499.59 | 1,492.69 | 22 | 0 | 21 | $0.63M | $17.43M |
| 8 original · 75% at 1041, 1,489 | 21 | 21 | 1,497.32 | 1,475.15 | 20 | 0 | 21 | $0.05M | $43.45M |
| 7 move 7187 · 1,515 | 22 | 25 | 1,499.93 | 1,499.38 | 22 | 0 | 22 | −$5.80M | $1.20M |

Adding 1 MW per site, adding 8 MW proportionally and using the original 1,520 MW produced the same 22 wins out of 25. Full awards were 18, 21 and 22 respectively. At the largest site, 7080, the +1 rule provides 676 MW of battery power for 675 MW of load, versus 678.6 MW proportionally. That difference matters when shared constraints bind. Moving off 7187 matched the original's exact full-award count and raised the matched grid bill by $5.80M. The 1,489 MW selective bid saved $43.40M in battery capital and $0.05M in grid charges on shared full awards. It gained one win, gave up three and had a 24.85 MW worst cut. The 75% idea is worth considering at one site, but these results favor keeping the small buffer across sites.

[Fresh cases](../../runs/w3s2/cap_results/refine_cases.csv) · [Paired bills](../../runs/w3s2/cap_results/refine_paired.csv) · [Bus-level charges](../../runs/w3s2/cap_results/refine_buses.csv) · [Standings sensitivity](../../runs/w3s2/cap_results/refine_standings.csv)

## Oversized rivals and verification

Only in the [separate seven stress cases](../../runs/w3s2/cap_results/stress_summary.csv), one of the five fully backed rivals increases its battery to 120%, with all locations, loads and starting gaps unchanged. The original eight-site 1,520 MW bid and the ten-site 1,508 MW split won all seven. They got three and seven exact full awards respectively. The 75% reconstruction had no full awards or wins. These seven cases have zero weight in the recommendation.

The study used 276 development evaluations followed by 392 comparisons on the main set, 150 on fresh fields and 42 on stress fields. Each of the 584 reported evaluations completed all 120 hours. The [verification code](../../analysis/week3/w3s2_review.py) checked award scaling, battery limits, state of charge, prices, score and rank. Reconstructed bills differed from saved bills by less than $0.16. Numerical retries kept the original tie-break accuracy requirement. In a separate check of case 141 one alternate scaling failed that requirement for the proportional bid. The reported run passed with a different scaling. The 11 distinct candidate CSVs passed the revised course checker. The results depend on the modeled rival bids, the assumed standings and the [allocation and pricing approximations](W3S2_method.md).

[Checker record for the split](../../runs/w3s2/choices/capped_split_1508/team07_week3_sub2.csv.check.json) · [Proportional eight-site 1,508 MW](../../runs/w3s2/choices/capped_prop_1508/team07_week3_sub2.csv) · [Extra 1 MW per site](../../runs/w3s2/choices/capped_plus1_1508/team07_week3_sub2.csv) · [Selective 1,489 MW](../../runs/w3s2/choices/capped_select_1489/team07_week3_sub2.csv)

To reproduce from the team repository, use the [original environment](W3S2_method.md). The [input generator](../../analysis/week3/w3s2_capped.py) saves all portfolios and rival fields. The development runs use the same campaign command with no extra flags and the group, bid and field names listed below. Existing results are reused when the input and options match.

```sh
.venv/bin/python analysis/week3/w3s2_capped.py
run_capped_cases() {
  .venv/bin/python analysis/week3/w3s2_campaign.py "$1" --bids "runs/w3s2/$2.json" --fields "runs/w3s2/$3.json" --workers 4 "${@:4}"
}
run_capped_cases cap_pilot cap_seed cap_dev
run_capped_cases cap_geo cap_geo cap_four
run_capped_cases cap_price cap_price cap_four
run_capped_cases cap_spot cap_spot cap_short
run_capped_cases cap_screen cap_screen cap_trick
run_capped_cases cap_base cap_reference cap_eval --force --verify-raw
run_capped_cases cap_alt cap_alt cap_eval --force --verify-raw
run_capped_cases cap_more cap_more cap_eval --force --verify-raw
run_capped_cases cap_shock cap_all cap_stress --force --verify-raw
run_capped_cases cap_refine cap_refine cap_fresh --verify-raw
run_capped_cases cap_revisit cap_revisit cap_eval --force --verify-raw
case_groups=(cap_pilot cap_geo cap_price cap_spot cap_screen cap_base cap_alt cap_more cap_shock cap_refine cap_revisit)
.venv/bin/python analysis/week3/w3s2_retry.py "${case_groups[@]}"
.venv/bin/python analysis/week3/w3s2_retry.py --attempt 2 "${case_groups[@]}"
.venv/bin/python analysis/week3/w3s2_results.py "${case_groups[@]}"
.venv/bin/python analysis/week3/w3s2_cap_report.py
.venv/bin/python analysis/week3/w3s2_cap_view.py
.venv/bin/python -m pytest --noconftest -q tests/test_w3s2*.py
```
