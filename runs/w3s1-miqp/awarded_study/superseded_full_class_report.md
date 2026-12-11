# W3S1 minimum-bill siting

Status: **iteration 2 sensitivity refresh**. No gate-verified recommendation recorded yet.

This is a conditional simulation against fixed rival CSVs, not observed instructor feedback or a forecast of the actual class. The W3S1 brief, instructor checker and representative release use 1,500 MW. The distinct historical team release and its rules specify 500 MW. The bid here is not valid under that 500 MW configuration. No files were uploaded.

## Full-award screen

Fields were tested at finalist B by solving the course DCOPF at full award. Infeasibility on one representative day proves allocation is required. Kept priors were globally renormalized without redistributing mass to removed families. The head-to-head manifest has no copier entries, so the three explicit full-bid-copy fields came from the predecessor brute-force campaign.

| Retained field | Prior | Conditional weight |
|---|---:|---:|
| L0-0 | 0.2500 | 0.8333 |
| L3-1014-crowding-replay-full-bid-copies | 0.0167 | 0.0556 |
| L3-1015-crowding-diversified-full-bid-copies | 0.0167 | 0.0556 |
| L3-1107-crowding-heavy-storage-full-bid-copies | 0.0167 | 0.0556 |

**Dropped for A1 (21):** `L1-301` (day 5), `L1-302` (day 5), `L1-305` (day 5), `C1-301-nbr-5279` (day 5), `L1-310` (day 5), `L1-313` (day 5), `L1-311` (day 5), `C1-302-nbr-5279` (day 5), `C1-305-nbr-5279` (day 5), `C1-301-nbr-6292` (day 5), `C1-302-nbr-6292` (day 5), `C1-305-nbr-6292` (day 5), `C1-301-nbr-6056` (day 5), `C1-302-nbr-6056` (day 5), `C1-305-nbr-6056` (day 5), `C1-310-spread-r5` (day 5), `C1-311-spread-r5` (day 5), `C1-313-spread-r5` (day 5), `C1-311-spread-r6` (day 5), `C1-310-spread-r6` (day 5), `C1-313-spread-r6` (day 5).

## Exact course-evaluator comparison

The supplied historical head-to-head means were A $1.748B and B $1.733B. Those means use a different set of fields and weights. The table uses identical fields and weights for all layouts. Scores, ranks and bills come from the official W3S1 batch evaluator, including rival equipment costs.

Other exactly checked layouts (including rejected iterations):

| Layout key | Bus×MW | Bill ($M) | Rank points | Mean rank | P(1st) % | Worst rank | Mean gap to top ($M) | Max gap ($M) | A1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| bc24c8065e0724 | 5358×850, 6292×450, 6197×200 | 1,769.670 | 4.833 | 2.222 | 0.0 | 4 | 13.815 | 23.496 | yes |
| 610d7e82a3f317 | 5358×750, 7209×400, 6197×350 | 1,732.831 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 31935b99657475 | 3041×275, 8071×150, 1047×125, 6197×100, 6254×100, 7018×100, 7042×100, 7076×100, 8057×100, 8067×100, 1033×50, 3018×50, 3082×50, 6102×50, 7186×50 | 1,752.541 | 5.000 | 2.000 | 0.0 | 2 | 0.000 | 0.000 | yes |
| 018d0e07181998 | 1047×375, 1017×300, 5358×250, 7076×250, 3042×200, 3115×75, 1033×50 | 1,704.850 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 30c5c4f8685219 | 1047×375, 1017×300, 7076×275, 5358×250, 3042×175, 3115×125 | 1,707.619 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| d8e778059bfdf4 | 7209×750, 3042×500, 5358×250 | 1,915.247 | 2.833 | 6.278 | 0.0 | 8 | 168.338 | 184.796 | yes |
| b9ac3040c70bff | 7209×775, 3042×475, 5358×250 | 1,868.884 | 2.889 | 6.222 | 0.0 | 8 | 123.983 | 157.269 | yes |
| 168bc21eb2fb19 | 1047×400, 1017×300, 7076×275, 5358×250, 3042×200, 3115×75 | 1,701.137 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 81b18c081ac373 | 3042×500, 7076×450, 1017×300, 5358×250 | 1,886.527 | 2.889 | 6.222 | 0.0 | 8 | 137.290 | 162.886 | yes |
| ba13505435ae9a | 1047×625, 7076×575, 3042×300 | 1,683.762 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| d203a24256cf6e | 1047×625, 7079×350, 1017×300, 1033×75, 3042×75, 3115×75 | 1,682.142 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 9cc36cc701621a | 1048×500, 1017×300, 7079×300, 1047×125, 3042×75, 3115×75, 7208×75, 1033×50 | 1,681.112 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 612926de824bc5 | 1048×500, 7079×400, 1017×300, 3115×100, 1047×75, 3042×75, 1033×50 | 1,682.721 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| a21babee587a05 | 1047×600, 7076×400, 1017×300, 3115×100, 1033×50, 3042×50 | 1,682.819 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 1f8525e0a20f40 | 1047×625, 7076×575, 1017×300 | 1,709.953 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 51b67f6730a67f | 1047×625, 7079×450, 1017×300, 3115×125 | 1,688.091 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |
| 22cb27c443f1ff | 7076×500, 3042×450, 1017×300, 5358×250 | 1,695.827 | 4.778 | 1.500 | 88.9 | 6 | 3.809 | 42.833 | yes |
| 4c814becbd14ba | 1047×625, 7079×475, 1017×300, 3115×100 | 1,684.215 | 5.000 | 1.000 | 100.0 | 1 | 0.000 | 0.000 | yes |

## MIQP and exact-bill trajectory

Used 80 buses, 25 MW increments, a 50 MW minimum site size and H/1.3 hosting as an enforced surrogate safeguard. The baseline and risk-averse variants were solved for K = 3, 4, 6 and 15 from finalist B and the rival-09 location pattern. For K < 15 the rival-09 layout is only a linearization center until a feasible proposal is accepted.

The surrogate uses course-batch LMPs at the reference and pure +100 MW finite differences on the equivalent reusable daily DCOPF. If +100 MW is infeasible, smaller positive steps are audited. Prices are clipped to the instructor's [$0, $5,000] settlement range. Storage is redispatched on every probe. New accepted references refresh columns for every area with a changed site. Exact scores use the separate batch solver, whose degenerate optimal duals can differ from the reusable LP. The acceptance threshold is an exact mean-bill improvement greater than $2M with all retained fields still full.

Discrete hosting cap hit by any solved proposal: 1017, 1048.

| Track | Iter | R MW | Ref bill ($M) | Proposed bill ($M) | Proposal key | Solver | Acceptance |
|---|---:|---:|---:|---:|---|---|---|
| B-K3-beta0 | 1 | 500 | 1732.831 | 1,868.884 | b9ac3040c70bff | optimal | rejected |
| B-K3-beta0.25 | 1 | 500 | 1732.831 | 1,915.247 | d8e778059bfdf4 | optimal | rejected |
| B-K4-beta0 | 1 | 500 | 1732.831 | 1,695.827 | 22cb27c443f1ff | optimal | accepted |
| B-K4-beta0.25 | 1 | 500 | 1732.831 | 1,886.527 | 81b18c081ac373 | optimal | rejected |
| B-K6-beta0 | 1 | 500 | 1732.831 | 1,701.137 | 168bc21eb2fb19 | optimal | accepted |
| B-K6-beta0.25 | 1 | 500 | 1732.831 | 1,707.619 | 30c5c4f8685219 | optimal | accepted |
| B-K15-beta0 | 1 | 500 | 1732.831 | 1,704.850 | 018d0e07181998 | optimal | accepted |
| B-K15-beta0.25 | 1 | 500 | 1732.831 | 1,707.619 | 30c5c4f8685219 | optimal | accepted |
| rival09-K3-beta0 | 1 | 500 | 1752.541 | 1,709.953 | 1f8525e0a20f40 | optimal | accepted |
| rival09-K3-beta0.25 | 1 | 500 | 1752.541 | 1,683.762 | ba13505435ae9a | optimal | accepted |
| rival09-K4-beta0 | 1 | 500 | 1752.541 | 1,684.215 | 4c814becbd14ba | optimal | accepted |
| rival09-K4-beta0.25 | 1 | 500 | 1752.541 | 1,688.091 | 51b67f6730a67f | optimal | accepted |
| rival09-K6-beta0 | 1 | 500 | 1752.541 | 1,682.142 | d203a24256cf6e | optimal | accepted |
| rival09-K6-beta0.25 | 1 | 500 | 1752.541 | 1,682.819 | a21babee587a05 | optimal | accepted |
| rival09-K15-beta0 | 1 | 500 | 1752.541 | 1,681.112 | 9cc36cc701621a | optimal | accepted |
| rival09-K15-beta0.25 | 1 | 500 | 1752.541 | 1,682.721 | 612926de824bc5 | optimal | accepted |

[Campaign state](campaign.json) records every proposed layout. Per-field scoring, rival identity and margins are in `exact/<layout key>/<field>.json`. Full-award proofs and numerical finite differences are in `screen/` and `sensitivities/`.
