# W3S1 deterministic and robust siting

## Robust layouts

Run status: **scenario iteration 2 coefficients**. Computation cutoff: 22:00 Eastern.

This is a conditional **1,500 MW** experiment using the representative course release and its matching evaluator. It does not produce a valid bid under the repository’s separate finalized 500 MW release. No uploads or changes to submissions.

This one-worker recovery uses the extraction reference or a shared, exact-verified six-site reference with cached sensitivities. It retains the extraction reference as an incumbent when it meets the site cap.

No robust finalist has been exactly validated yet.

### Full-evaluator crowding gate

No completed gate target yet.

## Exact comparison


Expected-value campaign last read: not yet read. Recorded gate winner: `none available`. The head-to-head historical A/B means ($1.748B/$1.733B) used a different field mix. The exact comparison above uses one common set of retained fields.

Incomplete or not A1 in the matrix: bc24c8065e0724, 610d7e82a3f317, c934f431448389, cb86cd7ecd008c, 1e0e486eba43bb, 98455a1747d7bb, f889bc49246a86, ae05376dd8677a, a6dd0ed56be54d, c4bb2182398763, 80206d0b260000, c32de1c32d0b02, 461f6a5ef0d9c5, f039ecc71c7fdd, 4430de1df9ca17, 00d6817276a48b, 22a1b029c70559, fe1b87f3349f1e, 11d264d93a984b, 26b3bb74031bab, 709018957868ef, 472163f314a1fd. Only complete A1 rows are eligible for the aggregate comparisons.

## Deterministic optima and recurrence

| Field | K | Best exact layout found | Exact bill ($M) | Start track |
|---|---:|---|---:|---|
| L0-0 | 3 | 1047×800, 3042×425, 7076×275 | 1,708.354 | L0-0-K3-rival09 |
| L0-0 | 6 | 7076×500, 7130×300, 2061×250, 3116×175, 1017×150, 7081×125 | 1,679.733 | L0-0-K6-B |
| L3-1014-crowding-replay-full-bid-copies | 3 | 7209×650, 5358×500, 6197×350 | 1,723.717 | L3-1014-crowding-replay-full-bid-copies-K3-B |
| L3-1014-crowding-replay-full-bid-copies | 6 | 7076×575, 1017×300, 3042×275, 1047×200, 1033×100, 3115×50 | 1,666.201 | L3-1014-crowding-replay-full-bid-copies-K6-rival09 |
| L3-1015-crowding-diversified-full-bid-copies | 3 | 1047×625, 7076×550, 2010×325 | 1,686.761 | L3-1015-crowding-diversified-full-bid-copies-K3-rival09 |
| L3-1015-crowding-diversified-full-bid-copies | 6 | 7210×575, 7211×500, 1017×150, 2010×100, 3116×100, 1047×75 | 1,667.944 | L3-1015-crowding-diversified-full-bid-copies-K6-B |
| L3-1107-crowding-heavy-storage-full-bid-copies | 3 | 7209×900, 1017×300, 5358×300 | 1,694.919 | L3-1107-crowding-heavy-storage-full-bid-copies-K3-B |
| L3-1107-crowding-heavy-storage-full-bid-copies | 6 | 7320×500, 7323×500, 2061×200, 1017×150, 3042×100, 3116×50 | 1,684.061 | L3-1107-crowding-heavy-storage-full-bid-copies-K6-B |
| L1-301 | 3 | 1047×500, 5358×500, 6254×500 | 1,694.983 | L1-301-K3-shared-26b3bb74031bab |
| L1-301 | 6 | 1047×500, 5358×500, 6254×500 | 1,694.983 | L1-301-K3-shared-26b3bb74031bab |
| L1-302 | 3 | 5358×675, 6292×575, 1087×250 | 1,707.696 | L1-302-K3-shared-26b3bb74031bab |
| L1-302 | 6 | 3018×500, 1033×375, 1087×225, 3042×175, 5358×150, 5236×75 | 1,652.681 | L1-302-K6-shared-26b3bb74031bab |
| L1-305 | 3 | 6292×575, 6197×475, 5358×450 | 1,734.673 | L1-305-K3-shared-26b3bb74031bab |
| L1-305 | 6 | 5358×400, 6102×300, 1048×250, 6067×225, 7080×225, 6292×100 | 1,727.347 | L1-305-K6-shared-26b3bb74031bab |
| L1-310 | 3 | 7080×675, 6243×500, 3042×325 | 1,671.093 | L1-310-K3-shared-26b3bb74031bab |
| L1-310 | 6 | 5358×400, 7080×275, 1069×250, 3042×250, 7076×250, 6292×75 | 1,666.035 | L1-310-K6-shared-26b3bb74031bab |
| L1-311 | 3 | 5358×750, 7209×400, 6197×350 | 1,719.624 | L1-311-K3-shared-26b3bb74031bab |
| L1-311 | 6 | 5358×750, 7209×400, 6197×350 | 1,719.624 | L1-311-K3-shared-26b3bb74031bab |
| L1-313 | 3 | 5358×900, 6292×350, 3042×250 | 1,643.088 | L1-313-K3-shared-26b3bb74031bab |
| L1-313 | 6 | 5358×900, 6292×350, 3042×250 | 1,643.088 | L1-313-K3-shared-26b3bb74031bab |
| C1-301-nbr-5279 | 3 | 1047×500, 1048×500, 5358×500 | 1,724.444 | C1-301-nbr-5279-K3-shared-26b3bb74031bab |
| C1-301-nbr-5279 | 6 | 5358×650, 6292×325, 6197×225, 6254×125, 6102×100, 7080×75 | 1,721.989 | C1-301-nbr-5279-K6-shared-26b3bb74031bab |
| C1-302-nbr-5279 | 3 | 5358×750, 1033×500, 1087×250 | 1,743.291 | C1-302-nbr-5279-K3-shared-26b3bb74031bab |
| C1-302-nbr-5279 | 6 | 3018×500, 1033×425, 1087×200, 3042×175, 5358×150, 5236×50 | 1,653.816 | C1-302-nbr-5279-K6-shared-26b3bb74031bab |

Bus appearances across the field × K winners: 5358 (17/24), 3042 (9/24), 1047 (7/24), 6292 (7/24), 1017 (5/24), 6197 (5/24), 7076 (5/24), 1033 (4/24), 1087 (4/24), 7080 (4/24), 7209 (4/24), 3116 (3/24), 6254 (3/24), 1048 (2/24), 2010 (2/24), 2061 (2/24), 3018 (2/24), 5236 (2/24), 6102 (2/24), 1069 (1/24), 3115 (1/24), 6067 (1/24), 6243 (1/24), 7081 (1/24), 7130 (1/24), 7210 (1/24), 7211 (1/24), 7320 (1/24), 7323 (1/24).

| Field | Frozen task-1 best ($M) | Final matrix reference ($M) | Final layout key |
|---|---:|---:|---|
| L0-0 | — | 1,679.733 | `cb86cd7ecd008c` |
| L1-301 | — | 1,694.983 | `80206d0b260000` |
| L1-302 | — | 1,652.681 | `461f6a5ef0d9c5` |
| L1-305 | — | 1,727.347 | `4430de1df9ca17` |
| L1-310 | — | 1,666.035 | `22a1b029c70559` |
| L1-311 | — | 1,719.624 | `610d7e82a3f317` |
| L1-313 | — | 1,643.088 | `fe1b87f3349f1e` |
| C1-301-nbr-5279 | — | 1,721.989 | `26b3bb74031bab` |
| C1-302-nbr-5279 | — | 1,653.816 | `472163f314a1fd` |
| L3-1014-crowding-replay-full-bid-copies | — | 1,666.201 | `98455a1747d7bb` |
| L3-1015-crowding-diversified-full-bid-copies | — | 1,667.944 | `ae05376dd8677a` |
| L3-1107-crowding-heavy-storage-full-bid-copies | — | 1,684.061 | `c4bb2182398763` |

## Scenario scope and method

Revised A1 requires full award for Team 07 only. Rival sites are fixed at what the full course evaluator awarded against finalist B or, where that extraction did not resolve, finalist A. Changing our sites may change rival allocations in the real game. The frozen-rival calculation does not capture that response. The C2 gate separately re-runs allocation on the original bids. All fields are simulated, not instructor observations.

| Retained field | Conditional comparison weight |
|---|---:|
| L0-0 | 0.319149 |
| L1-301 | 0.095745 |
| L1-302 | 0.095745 |
| L1-305 | 0.095745 |
| L1-310 | 0.095745 |
| L1-311 | 0.095745 |
| L1-313 | 0.095745 |
| C1-301-nbr-5279 | 0.021277 |
| C1-302-nbr-5279 | 0.021277 |
| L3-1014-crowding-replay-full-bid-copies | 0.021277 |
| L3-1015-crowding-diversified-full-bid-copies | 0.021277 |
| L3-1107-crowding-heavy-storage-full-bid-copies | 0.021277 |

### Frozen-award reference validation

The course scales connection, generation, storage power and storage energy by each site's exact fraction. The extraction CSVs round connection MW and only cap equipment, so the replay reconstructs the course plan from the original bids and exact fractions. A-run fields are compared at A since the corresponding B-run award evidence did not resolve. The three unchanged copier fields use the independent reusable-dispatch reference.

| Field | Reference | Course/reference bill ($M) | Replay bill ($M) | Relative error | Class award MW | Equipment sites reconciled |
|---|---|---:|---:|---:|---:|---:|
| L0-0 | B | 1,731.582 | 1,731.582 | +0.000% | 15,000.0 | 0 |
| L3-1014-crowding-replay-full-bid-copies | B | 1,742.209 | 1,742.209 | +0.000% | 15,000.0 | 0 |
| L3-1015-crowding-diversified-full-bid-copies | B | 1,740.108 | 1,739.911 | -0.011% | 15,000.0 | 0 |
| L3-1107-crowding-heavy-storage-full-bid-copies | B | 1,735.381 | 1,735.104 | -0.016% | 15,000.0 | 0 |
| L1-301 | A | 1,719.704 | 1,719.704 | +0.000% | 10,730.7 | 13 |
| L1-302 | B | 1,756.096 | 1,756.096 | +0.000% | 11,889.1 | 0 |
| L1-305 | A | 1,737.637 | 1,737.637 | +0.000% | 13,653.9 | 3 |
| L1-310 | B | 1,725.748 | 1,725.748 | -0.000% | 13,934.7 | 0 |
| L1-311 | B | 1,719.624 | 1,719.624 | +0.000% | 13,107.4 | 17 |
| L1-313 | B | 1,728.832 | 1,728.832 | +0.000% | 11,766.4 | 0 |
| C1-301-nbr-5279 | B | 1,728.808 | 1,728.808 | -0.000% | 11,631.6 | 16 |
| C1-302-nbr-5279 | B | 1,749.827 | 1,749.827 | +0.000% | 11,879.4 | 0 |

The deterministic models put all mass on their own field and use the default beta of zero. The model uses scenario-specific course batch LMPs and finite differences of full-award dispatch with rival storage redispatched. In projected fields each probe offsets its bus increase by a proportional withdrawal from the reference sites, keeping the total at 1,500 MW. The four unchanged fields retain their pure forward-difference caches. The first step is 100 MW and smaller steps are tried if infeasible. On a move of the reference, changed-area columns are refreshed. Verified physical feasibility cuts from the shared awarded study are enforced where they do not contradict any exact feasible case. The robust models impose one convex quadratic epigraph constraint per retained field, subtracting the frozen best bill for regret only. The symmetric quadratic is PSD-projected per field. Trust-region centers move only for exact improvements above $2M. On rejection the per-bus radius halves. An exactly better feasible incumbent may still be retained without moving the center. The rival-09 start has 15 sites and is a linearization center, not a K=3 or K=6 incumbent. A solver 'optimal' status applies to the surrogate and its tolerance, not to the exact bilevel problem.

### Exact trust-region trajectory

| Track | Iter. | Radius MW | Proposal | Exact objective ($M) | Improved ($M) | Center moved | Solver / gap | Hosting cap hit |
|---|---:|---:|---|---:|---:|---|---|---|
| L0-0-K3-B | 1 | 500 | d8e778059bfdf4 | 1,914.847 | -183.265 | no | optimal / 0.005% | — |
| L0-0-K3-rival09 | 1 | 500 | 1f8525e0a20f40 | 1,710.310 | 41.557 | yes | optimal / 0.000% | 1017 |
| L0-0-K6-B | 1 | 500 | b8a8208dd0b6e1 | 1,708.063 | 23.519 | yes | optimal / 0.010% | 1017 |
| L0-0-K6-rival09 | 1 | 500 | 1a5ec2d45ae45b | 1,682.206 | 69.661 | yes | optimal / 0.010% | 1017 |
| L3-1014-crowding-replay-full-bid-copies-K3-B | 1 | 500 | d8e778059bfdf4 | 1,908.317 | -166.108 | no | optimal / 0.000% | — |
| L3-1014-crowding-replay-full-bid-copies-K3-rival09 | 1 | 500 | 31654c7854025a | 1,763.321 | -2.975 | no | optimal / 0.000% | — |
| L3-1014-crowding-replay-full-bid-copies-K6-B | 1 | 500 | c43a4a70548f0f | 1,699.040 | 43.169 | yes | optimal / 0.003% | 1017 |
| L3-1014-crowding-replay-full-bid-copies-K6-rival09 | 1 | 500 | 98455a1747d7bb | 1,666.201 | 94.145 | yes | optimal / 0.004% | 1017 |
| L3-1015-crowding-diversified-full-bid-copies-K3-B | 1 | 500 | 3a6ae9a5c6f1f5 | 1,700.247 | 39.664 | yes | optimal / 0.005% | — |
| L3-1015-crowding-diversified-full-bid-copies-K3-rival09 | 1 | 500 | f889bc49246a86 | 1,686.761 | 70.647 | yes | optimal / 0.000% | 2010 |
| L3-1015-crowding-diversified-full-bid-copies-K6-B | 1 | 500 | f28409482eedff | 1,695.670 | 44.241 | yes | optimal / 0.002% | 1017 |
| L3-1015-crowding-diversified-full-bid-copies-K6-rival09 | 1 | 500 | 62e79319332272 | 1,695.213 | 62.194 | yes | optimal / 0.001% | 1017, 2010 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K3-B | 1 | 500 | a6dd0ed56be54d | 1,694.919 | 40.185 | yes | optimal / 0.000% | 1017 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K3-rival09 | 1 | 500 | 1f8525e0a20f40 | 1,709.178 | 40.795 | yes | optimal / 0.000% | 1017 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K6-B | 1 | 500 | db221de64506ae | 1,698.712 | 36.393 | yes | optimal / 0.000% | 1017, 1048 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K6-rival09 | 1 | 500 | 4a9706c574c908 | 1,695.445 | 54.529 | yes | optimal / 0.000% | 1017 |
| L0-0-K3-B | 2 | 250 | 1e0e486eba43bb | 1,719.684 | 11.899 | yes | optimal / 0.000% | — |
| L0-0-K3-rival09 | 2 | 500 | c934f431448389 | 1,708.354 | 1.955 | no | optimal / 0.002% | — |
| L0-0-K6-B | 2 | 500 | cb86cd7ecd008c | 1,679.733 | 28.330 | yes | optimal / 0.004% | — |
| L0-0-K6-rival09 | 2 | 500 | fa918d1a848d03 | — | — | no | optimal / 0.002% | 1069 |
| L3-1014-crowding-replay-full-bid-copies-K3-B | 2 | 250 | 1e0e486eba43bb | 1,723.717 | 18.492 | yes | optimal / 0.000% | — |
| L3-1014-crowding-replay-full-bid-copies-K3-rival09 | 2 | 250 | — | — | — | no | infeasible_bounds | — |
| L3-1014-crowding-replay-full-bid-copies-K6-B | 2 | 500 | 2ce968e0baa8d7 | 1,683.330 | 15.709 | yes | optimal / 0.001% | — |
| L3-1014-crowding-replay-full-bid-copies-K6-rival09 | 2 | 500 | d3e03a50b75dcf | — | — | no | optimal / 0.008% | 2010 |
| L3-1015-crowding-diversified-full-bid-copies-K3-B | 2 | 500 | a10fa61692441f | 1,702.106 | -1.858 | no | optimal / 0.000% | 1017, 1048 |
| L3-1015-crowding-diversified-full-bid-copies-K3-rival09 | 2 | 500 | 646c4d7fea27c2 | 1,693.548 | -6.787 | no | optimal / 0.003% | — |
| L3-1015-crowding-diversified-full-bid-copies-K6-B | 2 | 500 | ae05376dd8677a | 1,667.944 | 27.727 | yes | optimal / 0.010% | 7210 |
| L3-1015-crowding-diversified-full-bid-copies-K6-rival09 | 2 | 500 | d0f2055a33dd48 | — | — | no | optimal / 0.000% | 3115, 3116 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K3-B | 2 | 500 | 302d674f2c6d25 | 1,698.410 | -3.491 | no | optimal / 0.000% | — |
| L3-1107-crowding-heavy-storage-full-bid-copies-K3-rival09 | 2 | 500 | 8d5cb8a5632c42 | 1,763.576 | -54.397 | no | optimal / 0.000% | 1047 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K6-B | 2 | 500 | c4bb2182398763 | 1,684.061 | 14.650 | yes | optimal / 0.006% | 7323 |
| L3-1107-crowding-heavy-storage-full-bid-copies-K6-rival09 | 2 | 500 | c98db6d004f7e2 | — | — | no | optimal / 0.000% | 1048, 1058, 1069 |
| L1-301-K3-shared-26b3bb74031bab | 1 | 500 | 80206d0b260000 | 1,694.983 | 21.712 | yes | optimal / 0.000% | — |
| L1-301-K6-shared-26b3bb74031bab | 1 | 500 | 0e73fe671f8525 | — | — | no | optimal / 0.001% | 1017, 1048 |
| L1-302-K3-shared-26b3bb74031bab | 1 | 500 | 4033898b05d237 | 1,742.683 | -19.338 | no | optimal / 0.000% | — |
| L1-302-K6-shared-26b3bb74031bab | 1 | 500 | 461f6a5ef0d9c5 | 1,652.681 | 70.664 | yes | optimal / 0.008% | — |
| L1-301-K3-shared-26b3bb74031bab | 2 | 500 | 2a65db78d169bd | 1,697.712 | -2.729 | no | optimal / 0.008% | — |
| L1-301-K6-shared-26b3bb74031bab | 2 | 250 | db48e128d4d5fe | 1,714.087 | 2.608 | yes | optimal / 0.000% | — |
| L1-302-K3-shared-26b3bb74031bab | 2 | 250 | c32de1c32d0b02 | 1,707.696 | 15.649 | yes | optimal / 0.000% | — |
| L1-302-K6-shared-26b3bb74031bab | 2 | 500 | dbc859093fb3c3 | 1,653.403 | -0.722 | no | optimal / 0.007% | 1072, 1073, 1087 |
| L1-305-K3-shared-26b3bb74031bab | 1 | 500 | 4e376b0c38b414 | — | — | no | optimal / 0.000% | — |
| L1-305-K6-shared-26b3bb74031bab | 1 | 500 | 7f208e4db3e6bd | — | — | no | optimal / 0.009% | — |
| L1-310-K3-shared-26b3bb74031bab | 1 | 500 | 1630e19e453863 | 1,677.531 | 54.403 | yes | optimal / 0.005% | — |
| L1-310-K6-shared-26b3bb74031bab | 1 | 500 | 9ef09fc869ec9a | — | — | no | optimal / 0.001% | 1069 |
| L1-305-K3-shared-26b3bb74031bab | 2 | 250 | f039ecc71c7fdd | 1,734.673 | -3.576 | no | optimal / 0.000% | — |
| L1-305-K6-shared-26b3bb74031bab | 2 | 250 | 4430de1df9ca17 | 1,727.347 | 3.749 | yes | optimal / 0.010% | — |
| L1-310-K3-shared-26b3bb74031bab | 2 | 500 | 00d6817276a48b | 1,671.093 | 6.439 | yes | optimal / 0.000% | — |
| L1-310-K6-shared-26b3bb74031bab | 2 | 250 | 22a1b029c70559 | 1,666.035 | 65.899 | yes | optimal / 0.010% | — |
| L1-311-K3-shared-26b3bb74031bab | 1 | 500 | 7a140a57a41c81 | 1,725.910 | 1.074 | no | optimal / 0.006% | — |
| L1-311-K6-shared-26b3bb74031bab | 1 | 500 | 6a6b21f5225be7 | — | — | no | optimal / 0.009% | — |
| L1-313-K3-shared-26b3bb74031bab | 1 | 500 | e451e16a265618 | 1,912.287 | -191.322 | no | optimal / 0.000% | — |
| L1-313-K6-shared-26b3bb74031bab | 1 | 500 | 46b81a0b3908c0 | 1,795.353 | -74.388 | no | optimal / 0.001% | — |
| L1-311-K3-shared-26b3bb74031bab | 2 | 250 | 27a31c134dbed1 | 1,737.980 | -10.996 | no | optimal / 0.000% | — |
| L1-311-K6-shared-26b3bb74031bab | 2 | 250 | b43f6ed63e7b09 | 1,722.445 | 4.538 | yes | optimal / 0.001% | — |
| L1-313-K3-shared-26b3bb74031bab | 2 | 250 | fe1b87f3349f1e | 1,643.088 | 77.877 | yes | optimal / 0.000% | — |
| L1-313-K6-shared-26b3bb74031bab | 2 | 250 | d8d521a9f9d5ac | 1,713.035 | 7.929 | yes | optimal / 0.000% | — |
| C1-301-nbr-5279-K3-shared-26b3bb74031bab | 1 | 500 | 11d264d93a984b | 1,724.444 | -2.455 | no | optimal / 0.000% | 1048 |
| C1-301-nbr-5279-K6-shared-26b3bb74031bab | 1 | 500 | d9d88a26985caa | 1,924.180 | -202.192 | no | optimal / 0.000% | 1017 |
| C1-302-nbr-5279-K3-shared-26b3bb74031bab | 1 | 500 | 709018957868ef | 1,743.291 | -19.271 | no | optimal / 0.000% | — |
| C1-302-nbr-5279-K6-shared-26b3bb74031bab | 1 | 500 | 472163f314a1fd | 1,653.816 | 70.204 | yes | optimal / 0.002% | — |

[Matrix](matrix.csv) · [Campaign and model references](campaign.json) · [Coefficient audits](../coefficients/) · [Extraction log](../../rival_awards/extract.log). Frozen-award exact cases use the joint-dispatch path and course scorer without reallocating; gate cases use the uncropped evaluator with allocation enabled. cache provenance is included in campaign state. Regret references include every exact-checked A1-valid layout that either met the study’s six-site constraint or was a requested comparison row.
