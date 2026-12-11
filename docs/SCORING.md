# Strategy comparison and risk

The team's historical comparison scale uses a **500 MW** budget. It is separate
from the instructor's grade formula:

```text
S = W2S1 + W2S2 + W3S1 + W3S2, in billions of USD
Q(S) = 100 * (S - 49.67) / (73.0525 - 49.67)
```

Negative Q values and values above 100 remain visible. Normalize only complete
graded campaigns. Report inputs are numeric **USD**, converted to billions
internally. Missing scores and evaluator failures must not become zero.

## Meaning of the anchors

Both anchors assume one full new 500 MW budget in each of the four graded
submissions, with S1-to-S2 carryover and a reset between weeks.

- **Lower, $49.67B:** analytical C = G, with generators at full output throughout
  the weighted horizon and no batteries.
- **Upper, $73.0525B:** full allocation, all electricity from the grid at zero
  energy price, and no private generation or storage capital cost. This is an
  idealized scoring bound, not a guarantee of network feasibility. Actual Week 3
  prices come from joint-dispatch LMPs.

The measured `full_generation` strategy can buy cheaper grid electricity despite
C = G. Its actual score is recorded as observed; it is not forced to equal zero
on the normalized scale. The instructor's grading reference builds only in S1,
so it is distinct from this four-build comparison case.

The runtime retains the agreed rounding convention: the raw economics give
approximately $49.672277694B and $73.053148597B for the two analytical cases.
Comparison anchors remain $49.67B and $73.0525B. The profile is recorded in
[`finalized_500mw_reference.json`](../configs/scoring/finalized_500mw_reference.json).

## Active settings

The [Week 2 and 3 release](../configs/rounds/week2_release_1500mw.json) uses a
1,500 MW cap. The team comparison anchors scale by `budget_mw / 500` to
$149.01B and $219.1575B at the full cap. The instructor's grading reference for
the current round is $74.51B.

The [historical release](../configs/rounds/finalized_release_500mw.json) uses the
500 MW rules and archived grid. The saved 500 MW campaigns and notebooks use
that comparison scale.

## Risk and frontier

For matched complete campaign scenarios j:

```text
mean_Q = mean(Q_j)
downside_risk = sqrt(mean(min(Q_j - mean_Q, 0)^2))
worst_Q = min(Q_j)
fraction_below_baseline = count(Q_j < 0) / scenario_count
```

Downside risk is lower semideviation around the strategy's own mean, in
normalized-score points. Its denominator includes every scenario. It describes
variability below the mean; worst-case and below-baseline statistics separately
expose losses against C = G. Scenarios are equally weighted. At least two matched
scenarios per strategy are required; a single solo run does not measure risk.

The Pareto frontier maximizes average Q and minimizes downside risk. A candidate
is dominated only if another is at least as good on both measures and strictly
better on one. Ties remain. There is no weighted composite score or automatic
winner selection. These summaries are not calibrated forecasts.

The separate Part 2 experiment reports a conditional maximin choice within its
primary, resource-matched portfolio menu. It maximizes the worst stress-campaign
Q, retaining the best mean and minimax-regret alternatives separately. Its
C = G benchmark is excluded from the grid-only siting choice because resource
mix differs. Solo campaigns are reference observations, excluded from competitive
risk averages. Equal scenario weights describe the declared stress set, not
estimated probabilities of rival behavior. All summaries require all four graded
submissions with the candidate-specific S1-to-S2 history and weekly resets.

## Report input

Supply JSON with `capacity_per_submission_mw: 500`. Each strategy must have the
same campaign scenario IDs. Each scenario contains numeric USD scores for
exactly W2S1, W2S2, W3S1, and W3S2. This example shows the structure; replace
strings with actual numbers and add another matched scenario to calculate risk:

```json
{
  "capacity_per_submission_mw": 500,
  "strategies": {
    "full_generation": {
      "mixed-seed-1": {
        "week-2-submission-1": "numeric USD score",
        "week-2-submission-2": "numeric USD score",
        "week-3-submission-1": "numeric USD score",
        "week-3-submission-2": "numeric USD score"
      }
    }
  }
}
```

Explicit zero is valid for a genuinely scored zero or deliberately empty
new-build round. Practice scores, incomplete campaigns, and nonfinite values
are rejected.

```bash
team-strategy report --input campaign_scores.json --output-dir runs/comparison-001 --plot
```

Outputs are `input.json`, `comparison.json`, `comparison.csv`, and `frontier.png`.
