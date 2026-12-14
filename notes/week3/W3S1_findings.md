# Week 3 Submission 1 strategy

December 9, 2026

## Bid

Submit **1,500 MW grid-only** in three blocks. Use the weighted split below for the candidate CSV. It passed the course CSV checker, the 1,500 MW cap check, and the plan's standalone hosting margin check. [Validated CSV](../../submissions/week3/team07_week3_sub1.csv) · [Checker output](../../runs/w3s1-bruteforce/submission_validation.json)

| Bus | Requested MW | Worst-period standalone hosting lower bound |
| --- | ---: | ---: |
| 5358 | 850 | 6,882 MW |
| 6292 | 450 | 6,557 MW |
| 6197 | 200 | 4,125 MW |

The bid received 1,500 MW and placed **2nd of 10 in all five exact 120-hour baseline fields**. The original Week 2 replay in Week 3 mode produced a **$1.768B** modeled ten-year electricity bill and a **$53.022B** score. In the targeted exact field with two 1,500 MW rivals at 5358, the bid again received **1,500 MW**, placed **2nd**, and paid **$1.788B**. With full-output private generation for rivals, it again cleared at rank 2 in both fields, with bills of **$1.741B** in the replay and **$1.749B** in the two-copier field. [Exact evaluator rows](../../runs/w3s1-bruteforce/results.csv)

## Fresh stress comparison

The screening model allocated load and calculated LMPs over ten sampled hours from the five representative days. It omitted battery and small-generator dispatch, and projected scores used the sampled purchase-weighted LMPs. The full horizon and joint equipment dispatch are included in the course evaluator runs. Counts below use the plan's full-award threshold of 1,499 MW.

| Grid-only layout | Realistic fields | Same-region crowding | Two rivals on largest bus | Mean realistic bill at full award | Weighted point estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| **5358 × 850, 6292 × 450, 6197 × 200** | **50/50** | **27/30** | **20/20** | **$1.740B** | **7.40** |
| 8082 × 750, 6292 × 550, 6197 × 200 | 50/50 | 29/30 | 20/20 | $1.736B | 7.24 |
| 6292 × 900, 5358 × 400, 6197 × 200 | 49/50 | 29/30 | 20/20 | $1.737B | 7.32 |
| 6292 × 1,000, 7209 × 300, 6197 × 200 | 50/50 | 2/30 | 17/20 | $1.735B | 6.92 |
| 5358 × 750, 7209 × 400, 6197 × 350 | 47/50 | 2/30 | 18/20 | $1.759B | 6.65 |
| 3048 × 500, 7209 × 500, 6197 × 500 | 47/50 | 0/30 | 19/20 | $1.756B | 6.55 |

The 5358 bid had the highest weighted point estimate. Its advantage over the 8082 bid was about 0.16 points across the scored baseline and stress fields. The stress portion of the lead was 0.044 points with a paired standard error of 0.034, so the observed advantage remains uncertain. The 8082 layout cleared two additional same-region screening cases. In the targeted exact two-copier comparison, 8082 also cleared 1,500 MW and placed 5th with a $1.838B bill. The 5358 layout cleared all three extreme screening cases, and the 8082 layout cleared two. The weekly rank schedule is a proxy for final cumulative grade rank. [Holdout summary](../../runs/w3s1-bruteforce/final_holdout_summary.csv) · [Original finalists](../../runs/w3s1-bruteforce/validation_proxy.csv) · [Revised finalists](../../runs/w3s1-bruteforce/validation_hedges.csv)

Replacing the 7209 block raised the recommended layout's realistic-field bill by roughly **$4M** relative to the 1,000/300/200 MW layout, while raising its same-region full-award count from **2/30 to 27/30** on the shared seed schedule. In the original repeat, the lower-bill strategy saved about $30M. That baseline saving was sensitive to where rivals placed their load.

## Equipment and W3S2

Keep the bid grid-only. In the exact repeat, 1 MW of battery at each site added $4.2M of capital and about $0.5M to the bill. A 5 MW battery at 5358 added $7M and left the replay rank at 2. In the exact two-copier field, that battery saved about $0.059M on electricity, still received 1,500 MW, and moved the bid from rank 2 to rank 3. A 100 MW battery saved about $0.022M in electricity, added $140M in capital, and moved the bid to rank 6. Review the raw equipment rows alongside the stress fields when interpreting tie-breaker effects. [Exact evaluator rows](../../runs/w3s1-bruteforce/results.csv)

The 200 MW at 6197 is in the same PTDF cluster as the team's previous Week 2 Submission 2 site at 6161. The 5358 anchor also has a positive signed PTDF correlation of about 0.79 with 5033 on the screened constraints. Treat both links as possible carryover constraints when the W3S1 awards arrive. The actual W3S2 headroom depends on the class's accepted sites and joint battery dispatch. [Bus metrics](../../runs/w3s1-bruteforce/bus_metrics_final.csv)

## Search and verification

- The 1,071-bus screen used all 120 periods of the W3S1 replay and the standalone hosting lower bounds. It measured own-load prices at allowable sizes from 100 to 1,500 MW, PTDF similarity on binding branches, and public visibility. A five-hour screen measured colocated, neighboring and distributed crowding.
- The exact sweep included the previous Week 2 multi-site bids, earlier single-bus controls, and layouts across all seven W3S1 families. The original reconstructed class received the full 15,000 MW and our previous five-site bid paid $1.786B. The cheap 1047/1071/7079 three-way split paid $1.695B in that repeat, then fell to about 1,000 MW in each of two exact same-bus stress fields.
- Randomized nominal fields initially cut more of the class than expected. The exact nominal comparison uses the repeat and four fixed single-rival substitutions. The stress draw weights remained aligned with the plan. From the expanded round onward, extra rival sites in our corridors were relocated before the targeted stress was added, using the same seed sequence across bids.
- The full-horizon course evaluator frequently exceeded the first-pass limit when it needed joint allocation. The 100-field holdout per finalist therefore used the faster screening model, supported by exact 120-hour checks. This is a reduced search relative to the full exact schedule in the plan. Exact timeouts remain unresolved and the exact-run data do not establish the two numerical award gates by themselves.
- The forced full-output generation check nets each rival's local generation against its site load and restores its fuel, capacity and score effects. The week 3 generator rule was treated as uncertain. The Week 2 reconstruction provides plausible rival bids and the public files provide visibility. They do not reveal private team plans.
- The course batch, allocation and scoring tests passed **58/58**. The course checker accepted the exact staged CSV. The 120-hour local evaluator, bus and proxy scripts, seed specifications, result rows, and field inputs are available for replays. [Evolution log](../../runs/w3s1-bruteforce/evolution_log.md) · [Tests](../../runs/w3s1-bruteforce/tests.log) · [Runner](../../analysis/week3/w3s1_campaign.py)

To retry an exact field from the repository root, run the campaign with the saved candidate JSON and field-seed JSON. Completed results are reused and the results log is append-only.

```sh
.venv/bin/python analysis/week3/w3s1_campaign.py run \
  --candidates runs/w3s1-bruteforce/final_baseline_candidates.json \
  --fields runs/w3s1-bruteforce/final_baseline_fields.json \
  --workers 4 --timeout 1800
```

## Additional full-horizon crowding tests

The unchanged submission was tested against 43 additional 10-team fields, each with 15,000 MW requested. The course evaluator used all 120 hours and the economic private-generator dispatch setting. The evaluator returned a joint result for 39 fields. The remaining four were unresolved after retries. Of the 39 resolved fields, 36 cleared 1,500 MW to within 0.001 MW and 37 cleared the plan's 1,499 MW threshold. [Per-field results](../../runs/w3s1-bruteforce/crowding_followup_summary.csv)

| Field type | Attempted | Resolved | 1,500 MW | Ten-year bill range for awards of at least 1,499 MW |
| --- | ---: | ---: | ---: | ---: |
| Paired controls | 3 | 3 | 3 | $1.773B–$1.782B |
| Regional crowding | 14 | 12 | 12 | $1.725B–$1.782B |
| Colocation or bid overlap | 19 | 18 | 17 | $1.731B–$1.788B |
| Extreme crowding | 7 | 6 | 4 | $1.735B–$1.836B |

Two 1,500 MW rivals at 5358 left all 1,500 MW available in each of the three controlled backgrounds. Bills were $1.784B–$1.788B, $5.4M–$11.2M above their paired controls. This includes a background that retained 506 MW of reconstructed rival storage. The only resolved non-extreme shortfall was 0.024 MW, with two rivals at 6197. The total bill there was $1.784B.

Three colocated 1,500 MW rivals at 5358 left the full award in place at a $1.836B bill. Three at 6292 yielded 1,458.126 MW with a $1.788B bill. Three at 6197 yielded 1,438.144 MW with a $1.689B bill. The scenario fractions describe this stress suite. [Controlled input manifest](../../runs/w3s1-bruteforce/crowding_followup_manifest.csv)

A separate retry of the earlier unresolved two-rival field at 5358 cleared 1,500 MW and paid $1.723B. That replay is outside the 43 new fields. [Complete run log](../../runs/w3s1-bruteforce/results.csv)
