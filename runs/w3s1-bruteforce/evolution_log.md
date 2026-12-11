# W3S1 search evolution

## Replay and bus screen

The reconstructed W2S1 bids cleared 15,000 MW in W3S1 mode. The previous team bid paid $1.786B and placed 4th. The reported prices at 7076, 6161 and 6197 were reproduced to rounding. The cloud-only runner and log were unavailable on the desktop, so the replacement runner uses the bundled course evaluator with the same 120-hour scenario and a licensed Gurobi backend.

An initial 20-hour reusable DCOPF screen covered the 1,071 buses with a conservative standalone hosting limit of at least 300 MW. It held rival hourly net withdrawals fixed using the exact replay. A subsequent 120-hour screen evaluates more site sizes, and a five-hour crowd screen relocates 1,500 MW to the site, a nearby high-hosting bus or three sites in its area. These are screening instruments. The official evaluator reoptimizes storage and allocation. For example, 7076 cleared 1,500 MW in the joint evaluator even though the frozen-withdrawal probe found a binding hour.

## Baseline calibration and first stress trials

The first randomized nominal baseline fields caused too many cuts and long allocation runs. Keep those rows for audit and use the exact repeat plus four repeat-based fields with single-rival substitutions as L0. This choice favors comparability and gives narrower L0 variation than four wholly independent fields. Continued rival draws and targeted stresses address that limitation.

The initial 750/750 MW split at 6062 and 7209 saved roughly $36M in the repeat and performed well across the four baseline substitutions. It missed the L1 allocation gate in one early field and lost most of the bid in one same-bus stress field. A three-way cheap split at 1047, 1071 and 7079 paid $1.695B in the repeat. It lost one of its 500 MW sites in each of the first two same-bus stresses. The next sweep tests a higher-hosting largest site and retains low-price exposure as smaller blocks.

The approximate tournament uses a grid-only allocation model on sampled hours to reduce calls to the much slower equipment-aware allocator. Rank points in the tournament apply the final cumulative ranking schedule to this round as a proxy. Timeouts remain unresolved and never stand in for an observed cut.

## Allocation proxy, first tournament

The first tournament ran 55 layouts against 14 rival draws. It resolved almost all 770 sampled-hour grid-only cases. Several higher-hosting anchors retained 1,500 MW in all 14 cases, including 6292 with a 1,000 MW anchor, 3048 with a 500 MW anchor and 5358 with a 750 MW anchor. Those bids all keep modest exposure at 7209 and 6197. They move forward because the cheaper West Texas layouts saw meaningful cuts under the same conditions. We tested anchor shares around the three leaders and moved eight candidate layouts to a 40-field round with the one-rival-site-per-own-corridor rule applied before targeted crowding.

## Expanded round, solver retry and final holdout

The 40-field round identified occasional losses or unresolved proxy cases for bids containing 7209. The first proxy cut limit was too low for several fields. An in-out feasibility separation and a combined sampled-hours LP/QP fallback resolved a large share of the earlier missing results. In the final 100-field holdout, the original 6292/7209/6197 layout cleared 50/50 realistic fields and 17/20 two-copier fields, but just 2/30 same-region fields.

Removing 7209 improved the regional stress results. The recommended grid-only layout allocates 850 MW at 5358, 450 MW at 6292 and 200 MW at 6197. It cleared 50/50, 27/30 and 20/20 on the three weighted stress levels. The 8082-based alternative also cleared the two numerical gates and carried a lower mean L1 bill. The 5358 layout had the highest points estimate, with a lead smaller than two paired standard errors. Results from the course evaluator support the nominal cost comparison, with slow stress runs left as unresolved.

## Exact two-copier check

With two 1,500 MW copiers at the anchor, the 5358 bid kept 1,500 MW and ranked 2nd on a $1.788B bill. The 8082 alternative also kept 1,500 MW and ranked 5th on a $1.838B bill. Adding 5 MW of battery at 5358 kept its award and reduced its score after capital spend. The grid-only 5358 bid passed the submission checker.
