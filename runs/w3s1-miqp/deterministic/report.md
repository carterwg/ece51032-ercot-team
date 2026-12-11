# W3S1 cross-field siting and award verification

**Recommend 5358×400, 6102×300, 1048×250, 6067×225, 7080×225, 6292×100 for the 1,500 MW study.** It passed all six full-course checks, had no verified cuts, and saved $9.530M versus B across 21 jointly checked full-award fields. The generated CSV passed the 1,500 MW course checker.

Cross-matrix coverage is 720/720 layout–field cases over 24 usable fields. This is a conditional 1,500 MW course simulation, not a valid bid under the repository’s separate 500 MW release. No upload or changes to submissions.

## Decision table

| Role | Layout | Mean bill ($M) | Max L0-type regret ($M) | Max L1 regret ($M) | Max one-crowd regret ($M) | Full award | Verified scenario cuts | Unverified | Six-field gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A | 5358×850, 6292×450, 6197×200 | 1,739.775 | 118.962 | 88.103 | 94.577 | 24/24 | 0 | 0 | not tested |
| B | 5358×750, 7209×400, 6197×350 | 1,733.527 | 80.602 | 103.414 | 124.715 | 21/24 | 0 | 3 | not tested |
| Best robust | 5358×400, 6102×300, 1048×250, 6067×225, 7080×225, 6292×100 | 1,723.692 | 101.646 | 77.615 | 73.226 | 24/24 | 0 | 0 | PASS 6/6 |
| Best mean bill | 3041×200, 1047×150, 6197×150, 6254×150, 6292×125, 7076×125, 8071×125, 8057×100, 8067×100, 6102×75, 1048×50, 7079×50, 7080×50, 7081×50 | 1,720.433 | 72.697 | 69.496 | 72.345 | 24/24 | 0 | 0 | FAIL (3 confirmed cuts) |

The full-award count combines feasible frozen dispatch and independently verified awards. Mean bill uses only those cells. Regret uses the best exact bill found in each full-award field. For a verified cut, regret is the full-award benchmark score minus the layout’s actual score so the lost award is not rewarded as a low energy bill. Unresolved cells have no regret. The maximum over field types gives equal standing to L0-type (L0-0 plus the three L3 copies), L1, and one-crowd fields.

- A minus B on 21 mutually full fields: $7.308M.
- Best robust minus B on 21 mutually full fields: $-9.530M.
- Best mean bill minus B on 21 mutually full fields: $-12.995M.

## Award truth and six-field gates

- Shortlist `4430de1df9ca17`: L1-301 verified-full (1500.000 MW)
- Shortlist `f039ecc71c7fdd`: L1-301 verified-full (1500.000 MW)
- Shortlist `bc24c8065e0724`: C1-310-spread-r5 verified-full (1500.000 MW), C1-310-spread-r6 verified-full (1500.000 MW)
- Gate `4430de1df9ca17` (PASS 6/6), anchor 5358, one-crowd neighbor 5279.
  - C2-L0-0-two-5358 — verified-full · 1500.000 MW
  - C2-L1-313-two-5358 — verified-full · 1500.000 MW
  - C1-302-nbr-5279 — verified-full · 1500.000 MW
  - C1-301-nbr-5279 — verified-full · 1500.000 MW
  - C2-L1-301-two-5358 — verified-full · 1500.000 MW
  - C1-305-nbr-5279 — verified-full · 1500.000 MW
- Gate `c04bf33f6bf35d` (FAIL (3 confirmed cuts)), anchor 3041, one-crowd neighbor 3046.
  - C1-L1-302-nbr-3046-for-3041 — verified-full · 1500.000 MW
  - C1-L1-301-nbr-3046-for-3041 — verified-full · 1500.000 MW
  - C1-L1-305-nbr-3046-for-3041 — verified-full · 1500.000 MW
  - C2-L1-313-two-3041 — verified-cut · 1378.596 MW
  - C2-L1-301-two-3041 — verified-cut · 1378.557 MW
  - C2-L0-0-two-3041 — verified-cut · 1435.405 MW

## Robust MIQCPs

| Objective | Iteration | Initial radius (MW) | Solver status/gap | Proposal | Full fields | Verified cuts | Accepted |
|---|---:|---:|---|---|---:|---:|---|
| minimax-regret-K3 | 1 | 500 | optimal / 0.00% | 3fbbc490ea6bfc | 11 | 0 | no |
| minimax-regret-K3 | 2 | 250 | optimal / 0.00% | 471864099c7d86 | 21 | 0 | no |
| minimax-bill-K3 | 1 | 500 | optimal / 0.01% | 2af560ae34cd90 | 17 | 0 | no |
| minimax-bill-K3 | 2 | 250 | optimal / 0.00% | 471864099c7d86 | 21 | 0 | no |
| minimax-regret-K6 | 1 | 500 | optimal / 0.00% | ad29abf1b6acdc | 17 | 0 | no |
| minimax-regret-K6 | 2 | 250 | optimal / 0.00% | cdc3b830bba262 | 19 | 0 | no |
| minimax-bill-K6 | 1 | 500 | optimal / 0.01% | 896f1e5f2a91e4 | 11 | 0 | no |
| minimax-bill-K6 | 2 | 250 | optimal / 0.01% | 4ebc2164b96c4e | 20 | 0 | no |

Incumbents after exact checks:
- K=3, 6292×575, 6197×475, 5358×450. Worst verified or frozen-full bill $1,771.149M, maximum regret $111.840M.
- K=6, 5358×400, 6102×300, 1048×250, 6067×225, 7080×225, 6292×100. Worst verified or frozen-full bill $1,764.543M, maximum regret $101.646M.

Borrowed Gamma columns (nearest available background): C1-305-nbr-5279 ← C1-305-nbr-6292; L1-305 ← C1-305-nbr-5279, C1-305-nbr-6292.


## Scope and evidence

The fast path holds rival sites at the full evaluator’s A/B-run awards and uses the course dispatch matrices and scoring. Rival allocations may change when Team 07 relocates. A failed frozen dispatch is **unverified-cut**, not a cut. Only full-evaluator awards below 1,499.9 MW count as cuts. The gate uses three candidate-specific same-area neighbor fields and three two-rival anchor fields.

Excluded because award extraction had no successful result: C1-313-spread-r6.

[Bill, rank, regret and award matrix](matrix.csv) · [Reference bill validation](reference_validation.csv) · [State and solver evidence](cross_state.json) · [Milestones](progress.txt)
