# W3S1 final head-to-head (December 10, 2026, 6:30 PM Eastern)

All results come from the full course evaluator: 120 hours, week 3, submission 1, economic generation, original rival fields, timeout 1800 s. A run below 1,499.9 MW counts as a cut. A timeout counts as unresolved, never as a cut.

| | Layout | Own fields (20) | Cross crowd | New-site crowd (5) | Cuts | Mean bill, own full fields | Bill vs A on shared fields |
|---|---|---|---|---|---|---|---|
| **A (staged)** | 5358x850, 6292x450, 6197x200 | 19/19 full, 1 unresolved | 9/9 | 5/5 | **0** | $1,747.6M | — |
| B | 5358x750, 7209x400, 6197x350 | 17/17 full, 3 unresolved | 8/8, 1 unresolved | 3/5 | **2** (1,100 MW with a rival at 7076; 1,181 MW with a rival at 6066) | $1,733.4M | −$12.2M per field |
| F (MIQCP robust) | 5358x400, 6102x300, 1048x250, 6067x225, 7080x225, 6292x100 | 20/20 full | 7/8 | 2/5 | **4** (1,275 / 1,336 / 1,399 / 1,343 MW) | $1,725.2M | −$18.7M per field |

The five new-site crowd fields each add one 1,500 MW grid-only rival:
- at 6004, next to 6102 (background L1-310)
- at 1081, next to 1048 (L1-310)
- at 7076, next to 7080 (L1-311)
- at 6066, next to 6067 (L1-311)
- directly on 6102 (L1-311)

Rule for comparing cuts with bills: 1 MW of award is worth about $35M of score. The smallest cut observed (about 100 MW) costs about $3.5B. That is roughly 200 times the $12–19M per-field bill advantage of B or F. A cheaper layout pays off only if the chance of a rival landing next to one of its sites is below about 0.5%.

**Recommendation: keep A.**
- A is the only finalist with no cut in any resolved field: 33 of 33.
- That covers the crowd fields aimed at its own anchor, at other finalists' anchors, and at the buses that cut B and F.
- B and F are cheaper only when nobody crowds their smaller sites. Each was cut as soon as a single rival landed next to one of them.

`recommended.csv` is byte-identical to `submissions/week3/team07_week3_sub1.csv`. It passes `ercot-game-check-csv`; the output is in `recommended_check.txt`.

Caveats:
- Rival fields are modelled, not observed.
- The MIQCP search (`../../../ece51032-w3s1-miqp/runs/w3s1-miqp/deterministic/report.md`) used rivals frozen at reference-run awards. That understated F's L0 bill by about $10M and did not see its cut risk.
