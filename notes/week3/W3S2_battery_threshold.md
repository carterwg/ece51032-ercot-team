# W3S2 · How low can we size the battery?

> **Earlier W3S2 study.** Team 07 later submitted the [ten-site, 1,505 MW battery bid](../../submission_archive/week_3_submission_2). This note records the decisions and assumptions at this stage of testing.

**I would use the targeted 1,495 MW bid when 100% is a cap.** On the 49 mixed cases it won 45 times and earned 43 full awards. The 1,508 MW ten-site reference won 43 times and earned 40 full awards. No loss below third occurred for either. When **all nine rivals buy exactly 1,500 MW**, the 1,508 MW bid and the targeted 1,495 MW and 1,470 MW bids each won 14/14. The 1,508 MW bid delivered the most complete service in that setting. It was always within 1.02 MW of 1,500 MW. These scenarios do not establish a universal minimum or a guaranteed rank. The existing eight-site submission remains unchanged.

[Interactive comparison](../../runs/w3s2/one_results/compare.html) · [1,495 MW targeted candidate](../../runs/w3s2/choices/one_local_1495/team07_week3_sub2.csv) · [1,508 MW proportional candidate](../../runs/w3s2/choices/one_split_1508/team07_week3_sub2.csv) · [Earlier capped-rival study](W3S2_capped_rivals.md)

## Every rival at exactly 100%

Each of the nine rivals requested 1,500 MW of new load and 1,500 MW of storage. Battery power equals **gross** load at each new site. The original generators, site requests, carryover and starting gaps stay fixed. Some of that storage can be unusable behind a generator. The simulator permits sharing at the same team's bus with carried load where applicable. We test the all-grid version separately below. Our own 1,500 MW request uses the same ten buses and no private generation throughout.

| Battery MW | Full | Mean MW | Worst MW | First | 4th or worse | W3S2 alone, first | Mean score |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1,508 proportional | 10/14 | 1,499.71 | 1,498.98 | 14 | 0 | 14 | $50.762B |
| 1,500 at 100% | 2/14 | 1,057.72 | 653.39 | 8 | 1 | 3 | $35.837B |
| 1,499 proportional | 1/14 | 615.15 | 84.73 | 1 | 10 | 1 | $20.870B |
| 1,470 proportional | 1/14 | 356.37 | 77.61 | 1 | 13 | 1 | $12.109B |
| 1,425 proportional | 0/14 | 308.59 | 77.26 | 0 | 13 | 0 | $10.506B |
| **1,495 targeted** | 9/14 | 1,496.52 | 1,478.90 | 14 | 0 | 13 | $50.660B |
| 1,495 capped by site * | 2/14 | 1,054.35 | 653.63 | 4 | 1 | 3 | $35.726B |
| 1,499 targeted * | 9/14 | 1,489.93 | 1,400.30 | 14 | 0 | 14 | $50.445B |
| 1,470 targeted * | 8/14 | 1,495.40 | 1,476.52 | 14 | 0 | 13 | $50.657B |

Full means all ten sites received 100% after the course adjustment. First means outright cumulative first given no lead over our nearest challenger. We inferred other prior gaps. W3S2 alone sets every team's starting score equal. Fourth or worse is the severe loss used in our two-for-one rule. These are paired simulated counts. The actual rival portfolios and standings are unknown.

**The key is how the batteries are distributed.** At 1,470 MW, proportional sizing won one of 14 and averaged 356.37 MW of awarded load. Concentrating the reduction at 1041 won 14, averaging 1,495.40 MW. Both total 98% of load. The targeted design assigns battery power equal to 101% of load at each of the other nine sites, leaving 30.75 MW at 1041. At 1,495 MW that bus gets 55.75 MW. The follow-up 1,499 MW version uses 100.2% elsewhere.

Against the 1,508 MW reference, the 1,495 MW strategy saved $0.41M on average for grid purchases plus $18.20M of storage on nine shared full awards. It had one fewer full award and a mean score $101.67M lower when partial awards are counted. The 1,470 MW strategy saved $0.47M for energy plus $53.20M in capital on eight common full awards. It lost two full awards and averaged $104.63M less in score.

Against 1,500 MW evenly allocated, the 1,495 MW bid added seven full awards and six wins. On just two common full awards, the targeted bid cost $0.16M more on grid purchases on average. Its $7M lower battery cost more than covered that increase.

[Per-case results and affected buses](../../runs/w3s2/one_results/exact_cases.csv) · [Every paired comparison](../../runs/w3s2/one_results/exact_pairs.csv)

## Where the extra protection comes from

At 1,495 MW we tested two ways to equip the 75 MW load at bus 1041. With 70 MW of batteries there, the other nine sites match their loads exactly. With 55.75 MW at 1041, we can give each other site 101% coverage. Both cost the same if fully awarded. In case 106, moving those 14.25 MW changed the award from 911.93 MW to 1,500 MW. In all five partial awards for the targeted bid in the 14 cases, the only cut occurred at 1041. Each new site receives a single fraction across the full 120-hour horizon. A small battery shift can change which sites get served when the class competes for the same hours of generation and the same lines.

| Bus | New load MW | 1,495 targeted MW | 1,470 targeted MW | 1,499 targeted MW |
|---|---:|---:|---:|---:|
| 1047 | 175 | 176.75 | 176.75 | 175.35 |
| 6076 | 100 | 101.00 | 101.00 | 100.20 |
| 7077 | 65 | 65.65 | 65.65 | 65.13 |
| 7080 | 500 | 505.00 | 505.00 | 501.00 |
| 7150 | 200 | 202.00 | 202.00 | 200.40 |
| 7187 | 60 | 60.60 | 60.60 | 60.12 |
| 8159 | 125 | 126.25 | 126.25 | 125.25 |
| 1041 | 75 | 55.75 | 30.75 | 71.15 |
| 7390 | 150 | 151.50 | 151.50 | 150.30 |
| 7126 | 50 | 50.50 | 50.50 | 50.10 |
| **Total** | **1,500** | **1,495** | **1,470** | **1,499** |

Even without transmission limits there is an energy constraint. After 15,000 MW of carryover, periods 104–119 have 93,057.77 MWh of headroom. A four-hour battery must finish half full. Over that interval it can discharge at most twice its power rating in net MWh. If there is no private generation and every rival’s total battery power is at most its own load, serving 1,500 MW for us with a battery shortfall of D MW gives an upper bound on total new class MW of (93,057.77 + 2 × 124 − 2 × D) / 14. This is about 6,664.7 MW at D = 0. The 124 MW comes from existing batteries. Real lines can lower the bound. This class limit does not say who is cut, and it does not assume the same bound for rivals with storage above their net demand after generation.

## When storage is a ceiling

All 49 original rival groups use up to 100% of load **after** generation at every site. We reused the two original reference bids on these exact cases after checking their input hashes. The 14 exact-ratio groups above reuse the first 14 layouts. The panels overlap and should never be added together.

| Battery MW | Full | Mean MW | Worst MW | First | 4th or worse | W3S2 alone, first | Mean score |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1,508 proportional | 40/49 | 1,494.51 | 1,414.69 | 43 | 0 | 38 | $50.625B |
| 1,500 at 100% | 27/49 | 1,403.89 | 980.41 | 37 | 1 | 28 | $47.572B |
| 1,499 proportional | 26/49 | 1,210.83 | 82.11 | 25 | 13 | 20 | $41.043B |
| 1,470 proportional | 24/49 | 1,086.98 | 75.15 | 21 | 19 | 18 | $36.884B |
| 1,425 proportional | 22/49 | 1,068.23 | 74.74 | 20 | 20 | 16 | $36.293B |
| **1,495 targeted** | 43/49 | 1,495.30 | 1,416.22 | 45 | 0 | 38 | $50.663B |
| 1,470 targeted * | 41/49 | 1,495.03 | 1,416.22 | 45 | 0 | 40 | $50.689B |

Compared with 1,508 MW, the targeted 1,495 MW bid gained three full awards and two outright wins without losing any of the reference bid's full awards or wins. Its matched grid bill was cheaper in 30 of 40 shared full awards. The mean savings were $1.04M in electricity plus $18.20M in capital. Average score including partial awards rose by $37.79M.

The targeted 1,470 MW bid kept all 45 wins of the 1,495 MW design. It gave up two full awards. On the 41 common full awards it saved an additional $35M in battery cost and an average $0.064M in electricity. Its mean score across all cases rose by $25.72M. For the highest count of full awards I favor 1,495 MW. For a lower capital bill with the same simulated win count, [1,470 MW](../../runs/w3s2/choices/one_local_1470/team07_week3_sub2.csv) is the more aggressive choice. The extra capital savings cover about one MW of lost award at the approximate value of a served MW.

[Case data](../../runs/w3s2/one_results/mixed_cases.csv) · [Paired bills](../../runs/w3s2/one_results/mixed_pairs.csv)

## All rivals at 100% with private generators removed

We set rival generation to zero and equip every rival bus with one MW of battery per MW requested. This uses the first seven rival layouts, one per family. This changes the amount of competition for grid power.

| Battery MW | Full | Mean MW | Worst MW | First | 4th or worse | W3S2 alone, first | Mean score |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1,508 proportional | 2/7 | 1,499.33 | 1,499.01 | 7 | 0 | 7 | $50.688B |
| 1,500 at 100% | 1/7 | 967.74 | 742.76 | 6 | 0 | 5 | $32.729B |
| 1,499 proportional | 1/7 | 380.19 | 73.90 | 1 | 6 | 1 | $12.883B |
| 1,470 proportional | 1/7 | 345.66 | 66.97 | 1 | 6 | 1 | $11.729B |
| 1,425 proportional | 0/7 | 203.41 | 66.58 | 0 | 7 | 0 | $6.919B |
| **1,495 targeted** | 2/7 | 1,488.24 | 1,476.61 | 7 | 0 | 7 | $50.281B |

In the no-generator check the targeted 1,495 MW bid also won all seven cases and matched both full awards of the 1,508 MW reference. It lost 11.10 MW on average relative to that reference. Its largest cut was 23.39 MW. This reinforces the choice of 1,508 MW when we expect widespread matching and prioritize the last few MW.

[Case data](../../runs/w3s2/one_results/grid_cases.csv) · [Paired bills](../../runs/w3s2/one_results/grid_pairs.csv)

## Verification

All 511 reported evaluations passed the 120-hour [settlement and battery checks](../../analysis/week3/w3s2_review.py). This includes 98 previously verified comparison cases reused for the mixed group. Bills recomputed from rounded hourly purchases and prices agreed within $0.11. Several nearly tied allocations failed on the first attempt. For 12 no-generator cases we [recentered the quadratic objective](../../analysis/week3/w3s2_one_centered.py) to reduce numerical error. All reported cases met the original absolute tie-break gap below 0.000001. That tolerance bounds the objective and does not imply that each individual site is accurate to a millionth of a MW. All nine bids passed the revised course CSV checker. The file in the submissions folder was neither changed nor uploaded.

The 14 cases use two groups per scenario family, with historical, heavy storage, low-price, public hosting, dispersed, generation and optimized siting patterns. The first six bids were compared in all three panels. Three follow-up bids marked * explored concentrating the battery cut after seeing early results. They reuse the same 14 cases, so their results are exploratory. The targeted 1,470 MW version also ran on all 49 capped fields. No stress case with an oversized rival portfolio enters these results. Every reported grid bill saving uses only shared full awards, with prices, charging and the course weights over ten years. A smaller bill caused by losing load is excluded. The [original methodology](W3S2_method.md) describes dispatch, cost reconciliation and remaining uncertainty.

Reproduce from the team root with the previous [capped-rival inputs and references](W3S2_capped_rivals.md) available. Output files are in `runs/w3s2/one_results`. The numerical retry code leaves the objective-gap requirement unchanged.

```sh
.venv/bin/python analysis/week3/w3s2_one.py
run_storage_case() {
  .venv/bin/python analysis/week3/w3s2_campaign.py "$1" --bids "runs/w3s2/$2.json" --fields "runs/w3s2/$3.json" --workers 4 --verify-raw
}
run_storage_case one_exact one_bids one_exact
run_storage_case one_grid one_bids one_grid
run_storage_case one_mixed one_lower cap_eval
run_storage_case one_tune one_tune one_exact
run_storage_case one_discount one_discount cap_eval
.venv/bin/python analysis/week3/w3s2_one_retry.py one_exact one_grid one_mixed one_tune one_discount --workers 3
.venv/bin/python analysis/week3/w3s2_one_centered.py --workers 3
.venv/bin/python analysis/week3/w3s2_one_adopt.py
.venv/bin/python analysis/week3/w3s2_one_report.py
.venv/bin/python analysis/week3/w3s2_one_view.py
.venv/bin/python -m pytest --noconftest -q tests/test_w3s2*.py
```
