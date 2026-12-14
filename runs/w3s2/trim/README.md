# W3S2 • Nine-site battery comparison

The nine sites request 1,500 MW of load throughout. Only storage power and its four-hour energy rating vary. Each complete trial uses [the same 47 rival lineups](../live/all_fields.json), with all nine rivals and the W3S1 carryover fixed within each comparison. The first 46 have rivals at or below 100% storage per site. The last is the deliberate over-100% stress case.

## Decisions

* **1,505.00 MW** keeps bus 1041 at 76 MW. It improves our score in all 47 cases, with mean improvement of $5.63 million and a minimum improvement of $4.04 million. The battery saving on a full award is $5.60 million. [Checked candidate](../choices/trim_1505/team07_week3_sub2.csv)
* **1,504.20 MW** changes just 1041 to 75.20 MW. That site still gets all 75 MW in every simulation. This variant saves $6.72 million on a full award. It is the lowest total tested that improves our score in every scenario and preserves each allocation to 0.01 MW. [Checked candidate](../choices/trim_1504p2/team07_week3_sub2.csv)
* Both retain every baseline win under either ranking method. Holdout 173 changes from a $3.47 million cumulative loss to a win by $0.19 million and $1.30 million, respectively. A small change in rival bids could reverse that gain.
* **1,503.65 MW** was the lowest complete trial to preserve all prior wins, all 44 full awards and stay within 1 MW of every baseline award. The 1 MW tolerance is a way to compare similar outcomes. The three partial awards cost up to $24.74 million in score relative to baseline. The 1,503.48 and 1,503.00 MW layouts were screened on just two difficult cases and gave up 1.05 and 3.22 MW respectively in those cases. [Checked 1,503.65 MW candidate](../choices/trim_1503p65/team07_week3_sub2.csv)

## Results

| Battery MW | Layout | Cumulative wins | W3S2 wins | Full | Worst MW | Mean score change ($M) | Cases with higher score |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1509.00 | Uniform +1.00 MW | 42 | 41 | 44 | 1497.62 | 0.00 | — |
| 1507.56 | Uniform +0.84 MW | 42 | 41 | 44 | 1497.17 | 1.21 | 44 |
| 1504.50 | Uniform +0.50 MW | 42 | 40 | 42 | 1460.89 | -32.40 | 42 |
| 1500.90 | Uniform +0.10 MW | 41 | 37 | 37 | 1387.18 | -150.89 | 37 |
| 1505.70 | Targeted, 1041 at 76.00 MW | 43 | 42 | 44 | 1497.62 | 4.59 | 47 |
| 1505.10 | Targeted, 1041 at 76.00 MW | 43 | 42 | 44 | 1497.62 | 5.49 | 47 |
| 1505.00 | Targeted, 1041 at 76.00 MW | 43 | 42 | 44 | 1497.62 | 5.63 | 47 |
| 1504.50 | Targeted, 1041 at 76.00 MW | 43 | 42 | 44 | 1496.71 | 4.86 | 44 |
| 1504.20 | Targeted, 1041 at 75.20 MW | 43 | 42 | 44 | 1497.62 | 6.74 | 47 |
| 1504.00 | Targeted, 1041 at 75.15 MW | 43 | 42 | 44 | 1496.88 | 6.49 | 46 |
| 1503.65 | Targeted, 1041 at 75.15 MW | 43 | 42 | 44 | 1496.71 | 6.04 | 44 |

Cumulative wins assume zero advantage over the closest rival and the same starting gaps to the others as in the earlier analysis. W3S2 wins give all teams equal starting scores. A win means sole first. Full means all 1,500 MW awarded. Worst MW is the lowest load award over the 47 cases. Mean score change includes the electricity bill, storage cost and the value of load gained or lost, relative to 1,509 MW. Each case counts once. None of these strategies dropped below third cumulatively.

## Why placement matters

* In holdout 209, bus 7390 alone loses 39.11 MW at uniform +0.50 MW and 112.82 MW at +0.10 MW. At the same 1,504.50 MW total, the targeted bid restores all 1,500 MW in this case. A separate test with only 0.25 MW extra at 8159 moved roughly 49 MW of cuts there even with +1 MW at 7390.
* In the extra-battery case, rival 8 offers 151 MW of storage for 150 MW at 7077. Matching that ratio for 125 MW takes 125.8333… MW. At +0.83 MW uniformly, we received 116.34 MW at 7077 and lost the round. At +0.84 MW, we received 125 MW and won. We remained first cumulatively at both settings. The +0.83 MW test used this one scenario only.
* At 1,509 MW, all three cuts are at 7079 in holdouts 184 and 204 and the diversified live case. The 1,505 and 1,504.20 MW bids keep 501 MW of storage there. Cutting that to 500.72 MW in the leaner layouts lowers the worst award by about 0.91 MW.

## Evidence and reproduction

Use [power by bus](power.csv), [summary](summary.csv), [matched cases](cases.csv), [changes](changes.csv) and [partial trials](pilots.csv). The summary separates all 47 cases, the 46 capped cases and the five new lineups. The last two groups overlap. The partial trials are for sensitivity checks only. The search used the same scenarios for tuning and evaluation. These are conditional results, with no claim of a mathematical minimum or a forecast of win probability.

All 517 records in the complete comparison were checked against the saved rival input and the nine-site bid. The checks cover 120 hourly periods, storage balance, reported site awards, the electricity bill, and all ten teams’ scores. Candidate files were checked with the course CSV validator. The submission directory was left unchanged.

Run from the project repository with its existing W3S2 inputs, baseline results and solver environment. Existing successful runs are reused.

```sh
export PYTHONPATH=analysis/week3:ercot-connection-game
bids=(
  U84
  U50
  U10
  F25_1047x45_7077x90_7079x100_7390x85_8159x75
  F21_1047x41_7077x85_7079x100_7390x78_8159x48_2091x16
  F20_1047x40_7077x84_7079x100_7390x78_8159x43_2091x15
  F15_1047x30_7077x84_7079x72_7390x79_8159x44_2091x11
  U20_1047x40_7077x84_7079x100_7390x78_8159x43_2091x15
  U15_1047x35_7077x84_7079x100_7390x78_8159x43
  U15_1047x30_7077x84_7079x72_7390x79_8159x44_2091x11
)
.venv/bin/python analysis/week3/w3s2_trim.py "${bids[@]}" --workers 6
.venv/bin/python analysis/week3/w3s2_trim_report.py "${bids[@]}" --pick \
  F20_1047x40_7077x84_7079x100_7390x78_8159x43_2091x15 \
  U20_1047x40_7077x84_7079x100_7390x78_8159x43_2091x15 \
  F15_1047x30_7077x84_7079x72_7390x79_8159x44_2091x11 \
  U15_1047x30_7077x84_7079x72_7390x79_8159x44_2091x11 \
  U84
```
