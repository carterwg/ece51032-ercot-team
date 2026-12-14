"""Verify all W3S2 storage comparisons, attribute score differences and report."""

from statistics import fmean, median

import numpy as np
from w3s2_battery_effect import FS, HERE, SHAPES, WATTS, bid, lookup, together
from w3s2_compare_194_report import audit, outcome
from w3s2_grid import S1, WEIGHT, read
from w3s2_live_report import HOURS, PACK, VALUE
from w3s2_results import EPS, ranking, read_case, write_csv

H = sum(HOURS)
assert np.allclose(WEIGHT, HOURS) and PACK == 1.4e6
before = [
    {
        s["bus_id"]
        for s in read(S1 / "inputs" / f"team-{i:03}.csv")
        if float(s["connection_capacity_mw"]) > float(s["generator_capacity_mw"])
    }
    for i in range(10)
]


def checked(shape, mw, f):
    x = lookup(shape, mw, f)
    if mw == "direct":
        f, _ = together(shape, f)
        mw = "1505"
    t = bid(shape, mw)
    # For the older nine-site runs with a shared-site limit, confirm this can't affect the feasible set.
    if not x["options"]["strict"]:
        assert all(
            b not in before[i] or p <= c - g
            for i, team in enumerate([t] + f["teams"])
            for b, c, g, p in team
        )
    audit(x, t, f)
    assert x["hours"] == 120 and x["full"] == outcome(x, 0)["full"]
    assert ranking(x["scores"], x["gaps"])["win"] == x["first"]
    assert x["award"] > 0
    assert abs(np.sum(WEIGHT @ np.array(x["purchases"])) - H * x["award"]) < 0.03
    return x


def paid(x, j=0):
    return x["bills"][j] / (H * x["awards"][j]) if x["awards"][j] > 0 else None


def headline(shape, mw, rs):
    values = [outcome(r, 0) for r in rs]
    return {
        "layout": shape,
        "power_mw": mw,
        "n": len(rs),
        "overall": sum(x["cumulative_win"] for x in values),
        "round_wins": sum(x["round_win"] for x in values),
        "fourth_or_worse": sum(x["severe"] for x in values),
        "full": sum(x["full"] for x in values),
        "mean_award": fmean(r["award"] for r in rs),
        "minimum_mw": min(r["award"] for r in rs),
        "mean_effective_price": fmean(paid(r) for r in rs),
        "mean_score_m": fmean(x["score_m"] for x in values),
        "mean_bill_m": fmean(x["bill_m"] for x in values),
        "mean_storage_cost_m": fmean(r["battery"] * PACK / 1e6 for r in rs),
    }


def compare(shape, a, b, f, r, s):
    x, y = outcome(r, 0), outcome(s, 0)
    # Midpoint identity bills = hourly quantity x nodal price. Includes timing, location and MW served.
    p0, p1 = np.array(r["price"]), np.array(s["price"])
    q0, q1 = np.array(r["purchases"]), np.array(s["purchases"])
    price_effect = float(WEIGHT @ ((q0 + q1) * (p1 - p0) / 2).sum(axis=1))
    qty_effect = float(WEIGHT @ ((p0 + p1) * (q1 - q0) / 2).sum(axis=1))
    delta_bill = s["bill"] - r["bill"]
    assert abs(price_effect + qty_effect - delta_bill) < 4
    delta_score = s["score"] - r["score"]
    extra_value = (s["award"] - r["award"]) * VALUE
    extra_cost = (s["battery"] - r["battery"]) * PACK
    assert abs(extra_value - extra_cost - delta_bill - delta_score) < 0.01
    # Another identity values added MW at the original effective electricity price, including 1:1 storage.
    gain_at_old_rate = (s["award"] - r["award"]) * (VALUE - PACK - paid(r) * H)
    excess_cost = extra_cost - (s["award"] - r["award"]) * PACK
    rate_effect = (paid(s) - paid(r)) * s["award"] * H
    assert abs(gain_at_old_rate - excess_cost - rate_effect - delta_score) < 0.01
    j = ranking(r["scores"], f["gaps"])["leader_rival"]
    return {
        "layout": shape,
        "from_mw": a,
        "to_mw": b,
        "scenario": f["id"],
        "both_full": x["full"] * y["full"],
        "old_award": r["award"],
        "new_award": s["award"],
        "award_change": s["award"] - r["award"],
        "net_allocation_objective_change_mw": s["class_grid"] - r["class_grid"],
        "original_leader_rival": f"R{j}",
        "leader_old_mw": r["awards"][j],
        "leader_new_mw": s["awards"][j],
        "all_rivals_change": sum(s["awards"][1:]) - sum(r["awards"][1:]),
        "old_rank": r["rank"],
        "new_rank": s["rank"],
        "win_delta": s["first"] - r["first"],
        "old_round_rank": x["round_rank"],
        "new_round_rank": y["round_rank"],
        "round_win_delta": y["round_win"] - x["round_win"],
        "old_margin_m": r["margin"] / 1e6,
        "new_margin_m": s["margin"] / 1e6,
        "new_score_above_old_rivals": int(s["score"] > r["score"] - r["margin"] + EPS),
        "old_net_score_m": r["score"] / 1e6,
        "new_net_score_m": s["score"] / 1e6,
        "score_change_m": delta_score / 1e6,
        "old_bill_m": r["bill"] / 1e6,
        "new_bill_m": s["bill"] / 1e6,
        "bill_change_m": delta_bill / 1e6,
        "added_it_less_site_m": extra_value / 1e6,
        "storage_cost_change_m": extra_cost / 1e6,
        "old_paid": paid(r),
        "new_paid": paid(s),
        "paid_change": paid(s) - paid(r),
        "lmp_bill_effect_m": price_effect / 1e6,
        "purchases_bill_effect_m": qty_effect / 1e6,
        "award_value_at_old_rate_m": gain_at_old_rate / 1e6,
        "excess_storage_cost_change_m": excess_cost / 1e6,
        "effective_rate_bill_effect_m": rate_effect / 1e6,
    }


def summary(rows):
    equal = [r for r in rows if r["both_full"]]
    gained = [r for r in rows if r["win_delta"] > 0]
    lost = [r for r in rows if r["win_delta"] < 0]
    result = {k: rows[0][k] for k in ("layout", "from_mw", "to_mw")}
    result.update(
        n=len(rows),
        gained=len(gained),
        lost=len(lost),
        gained_with_more_load=sum(r["award_change"] > 0.00001 for r in gained),
        gained_above_prior_rivals=sum(r["new_score_above_old_rivals"] for r in gained),
        score_better=sum(r["score_change_m"] > EPS / 1e6 for r in rows),
        score_better_with_more_load=sum(
            r["score_change_m"] > EPS / 1e6 and r["award_change"] > 1e-5 for r in rows
        ),
        median_score_change_m=median(r["score_change_m"] for r in rows),
        equal_full=len(equal),
        equal_full_score_better=sum(r["score_change_m"] > EPS / 1e6 for r in equal),
        equal_full_bill_cheaper=sum(r["bill_change_m"] < -EPS / 1e6 for r in equal),
        equal_full_largest_saving_m=max(-r["bill_change_m"] for r in equal),
    )
    for k in (
        "award_change",
        "all_rivals_change",
        "score_change_m",
        "added_it_less_site_m",
        "storage_cost_change_m",
        "bill_change_m",
        "award_value_at_old_rate_m",
        "excess_storage_cost_change_m",
        "effective_rate_bill_effect_m",
    ):
        result[k] = fmean(r[k] for r in rows)
    for k in (
        "old_paid",
        "new_paid",
        "paid_change",
        "bill_change_m",
        "lmp_bill_effect_m",
        "purchases_bill_effect_m",
        "storage_cost_change_m",
        "score_change_m",
    ):
        result["equal_full_" + k] = fmean(r[k] for r in equal)
    return result


def duel(shape, f):
    x = checked(shape, "direct", f)
    _, j = together(shape, f)
    small, large = outcome(x, j), outcome(x, 0)
    ds = x["scores"][0] - x["scores"][j]
    dc = (x["battery"] - x["awards"][j]) * PACK
    db = x["bills"][0] - x["bills"][j]
    assert abs((large["mw"] - small["mw"]) * VALUE - dc - db - ds) < 0.01
    return {
        "layout": shape,
        "scenario": f["id"],
        "replaced": f"R{j}",
        "small_award": small["mw"],
        "large_award": large["mw"],
        "small_full": small["full"],
        "large_full": large["full"],
        "both_full": large["full"] * small["full"],
        "small_score_m": small["score_m"],
        "large_score_m": large["score_m"],
        "small_paid": paid(x, j),
        "large_paid": paid(x, 0),
        "score_change_m": ds / 1e6,
        "bill_change_m": db / 1e6,
        "storage_cost_change_m": dc / 1e6,
        "small_wins": int(ds < -EPS),
        "large_wins": int(ds > EPS),
        "small_first": small["cumulative_win"],
        "large_first": large["cumulative_win"],
    }


def head_to_head_summary(data):
    equal = [x for x in data if x["both_full"]]
    return dict(
        layout=data[0]["layout"],
        n=len(data),
        **{
            k: sum(x[k] for x in data)
            for k in [
                "small_wins",
                "large_wins",
                "small_first",
                "large_first",
                "small_full",
                "large_full",
                "both_full",
            ]
        },
        **{
            k: fmean(x[k] for x in data)
            for k in ["small_award", "large_award", "score_change_m"]
        },
        larger_won_more_load=sum(
            x["large_wins"] and x["large_award"] > x["small_award"] + 1e-5 for x in data
        ),
        larger_won_equal_full=sum(x["large_wins"] for x in equal),
        equal_full_score_change_m=fmean(x["score_change_m"] for x in equal)
        if equal
        else None,
    )


def tests(shapes, direct):
    main, details, totals, paired, dresults, layouts = [], [], [], [], [], []
    for sh in shapes:
        results = {mw: [checked(sh, mw, f) for f in FS] for mw in WATTS}
        for mw, v in results.items():
            main.append(headline(sh, mw, v))
            for bus, c, _, p in bid(sh, mw):
                layouts.append(
                    {
                        "layout": sh,
                        "power_mw": mw,
                        "bus": bus,
                        "load_mw": c,
                        "storage_mw": p,
                        "energy_mwh": round(4 * p, 5),
                    }
                )
        for old, new in [("1500", "1505"), ("1504.20", "1505"), ("1500", "1504.20")]:
            rows = [
                compare(sh, old, new, f, a, b)
                for f, a, b in zip(FS, results[old], results[new], strict=True)
            ]
            totals.append(summary(rows))
            details.extend(rows)
        if sh in direct:
            data = [duel(sh, f) for f in FS]
            dresults.append(head_to_head_summary(data))
            paired.extend(data)
    for name, rows in [
        ("standings", main),
        ("differences", totals),
        ("scenarios", details),
        ("same_market", paired),
        ("same_market_summary", dresults),
        ("bids", layouts),
    ]:
        if rows:
            write_csv(HERE / (name + ".csv"), rows)
    return main, details, totals, dresults


def report(main, details, totals, dresults):
    eligible = [r for r in totals if r["from_mw"] == "1500" and r["to_mw"] == "1505"]
    current = next(r for r in eligible if r["layout"] == "eight")
    marginal = next(
        r for r in totals if r["layout"] == "eight" and r["from_mw"] == "1504.20"
    )
    case = next(
        x
        for x in details
        if x["layout"] == "eight"
        and x["scenario"] == "holdout_209"
        and x["from_mw"] == "1500"
        and x["to_mw"] == "1505"
    )
    assert (
        current["gained"] == current["gained_with_more_load"] == 9
        and not current["lost"]
    )
    assert current["equal_full"] == 26 and not current["equal_full_score_better"]
    assert marginal["gained"] == marginal["lost"] == 0
    extra_wins = [
        r
        for r in details
        if r["layout"] == "eight"
        and r["from_mw"] == "1500"
        and r["to_mw"] == "1505"
        and r["win_delta"] == 1
    ]
    costlier = sum(r["paid_change"] > 0 for r in extra_wins)
    lines = [
        "# W3S2 • What the extra 5 MW buys",
        "",
        f"The latest eight-site layout won nine more cumulative first places with 1,505 MW than with 1,500 MW. All nine improvements came with more load served. We paid more per MWh in {costlier} of the nine. In the 26 cases with a full award at both sizes, the 1,500 MW bid had the higher score every time.",
        "",
        f"**Keep the eight-site 1,504.20 MW version for this comparison.** Adding 0.80 MW at 1041 changed no first places and reduced the mean score by ${-marginal['score_change_m']:.2f} million. It raised the score in {marginal['score_better']} of 47 scenarios. The location of that last 0.8 MW is an assumption.",
        "",
        "## One bid at a time, nine fixed rivals",
        "",
        "Each test requests the same 1,500 MW of load with no private generation. We hold each bus and its requested load fixed within a layout, then reallocate and dispatch the market for all 120 representative hours. Overall wins use the same modeled prior gaps with no starting lead over the closest rival. Round wins use only W3S2 scores. Each of the 47 scenarios counts once, including one live stress case with rival storage above 100%.",
        "",
        "| Sites | Battery (MW) | Overall wins | Round wins | Full awards | 4th or worse overall | Mean MW served | Mean score ($B) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in main:
        lines.append(
            f"| {x['layout'].title()} | {float(x['power_mw']):,.2f} | {x['overall']} | {x['round_wins']} | {x['full']} | {x['fourth_or_worse']} | {x['mean_award']:,.2f} | {x['mean_score_m'] / 1000:,.3f} |"
        )
    lines.extend(
        [
            "",
            "The five sites are the scenario 194 buses with 300 MW of load apiece. They use 300, 300.84 or 301 MW of storage per site. The eight sites are the transfer study’s test 8. The nine sites are the earlier plan. On the eight- and nine-site layouts, 1,500 MW matches each site's load, 1,504.20 MW keeps the existing placement, and 1,505 MW brings 1041 from 75.20 to 76 MW of storage. See [all site settings](bids.csv).",
            "",
            "## Where the change in score comes from",
            "",
            "These are means over all 47 comparisons for each layout. Each row subtracts 1,500 MW from 1,505 MW. Added value is the ten-year IT value less the site charge. The score change equals added value less the two cost changes. Equipment costs rise with the amount actually awarded, including storage attached to newly served MW.",
            "",
            "| Sites | Added MW served | Added value ($M) | Battery cost change ($M) | Bill change ($M) | Score change ($M) | Higher scores | Gained / lost firsts |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in eligible:
        lines.append(
            f"| {r['layout'].title()} | {r['award_change']:+,.2f} | {r['added_it_less_site_m']:+,.2f} | {r['storage_cost_change_m']:+,.2f} | {r['bill_change_m']:+,.2f} | {r['score_change_m']:+,.2f} | {r['score_better']}/47 | {r['gained']} / {r['lost']} |"
        )
    lines.extend(
        [
            "",
            "### Price check with 1,500 MW served in both runs",
            "",
            f"A four-hour battery costs ${PACK / 1e6:.1f}M per MW. An extra 5 MW costs $7M at full service. Covering that through the electricity bill alone requires a ${5 * PACK / (1500 * H):.4f}/MWh drop in effective price. Effective price is the discounted bill divided by discounted grid purchases. This captures hourly purchase timing as well as nodal prices. Lower bills on a smaller award can be misleading.",
            "",
            "| Sites | Both full | Mean paid at 1,500 ($/MWh) | Mean paid at 1,505 ($/MWh) | Mean bill change ($M) | Mean score change ($M) | Larger bid scored higher |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in eligible:
        lines.append(
            f"| {r['layout'].title()} | {r['equal_full']} | {r['equal_full_old_paid']:.5f} | {r['equal_full_new_paid']:.5f} | {r['equal_full_bill_change_m']:+.3f} | {r['equal_full_score_change_m']:+.3f} | {r['equal_full_score_better']} |"
        )
    lines += [
        "",
        f"In the eight-site cases with full awards, {current['equal_full_bill_cheaper']} bills were lower with 1,505 MW. The largest saving was ${current['equal_full_largest_saving_m']:.2f}M. The mean contribution to the bill from hourly LMP changes was {current['equal_full_lmp_bill_effect_m']:+.3f} million dollars. Changes in when and where we bought power contributed {current['equal_full_purchases_bill_effect_m']:+.3f} million dollars. We use average purchases across the two bids to value the price change and average prices to value the purchase change. Together they reproduce the actual bill difference.",
        "",
        "## Why the awards change",
        "",
        "The allocation maximizes the new net load that fits within operating limits, then resolves near ties by minimizing weighted squared cuts. There is no explicit priority rule for a higher battery ratio. Extra usable energy can help cover several constrained hours even where hourly discharge is capped at site load. A small change in total feasible MW can reassign much larger volumes between teams. Electricity settlement follows allocation.",
        "",
        f"In scenario 209 on eight sites, the 1,500 MW battery got us {case['old_award']:,.2f} MW. The 1,505 MW battery got {case['new_award']:,.2f} MW. The effective price went from ${case['old_paid']:.3f} to ${case['new_paid']:.3f}/MWh. The score rose by ${case['score_change_m'] / 1000:.3f}B, changing our cumulative rank from {case['old_rank']} to {case['new_rank']}.",
        "",
        f"The maximum new net load across the market in that case rose by just {case['net_allocation_objective_change_mw']:.2f} MW. Our award rose by {case['award_change']:,.2f} MW because the optimizer changed how the available capacity was shared. Gross awards can also include load served by private generation. The combined change in rivals' gross awards was {case['all_rivals_change']:+,.2f} MW.",
        "",
    ]
    lines += [
        "### Separating charging power from usable energy",
        "",
        "In each new cumulative win on the five and eight sites, we kept the larger bid’s capital charges and limited either our charging rate or our usable energy window to the size of the 1,500 MW bid. The market reallocated and dispatched all 120 hours. These are diagnostic constraints only. A valid bid always has four hours of energy. At full service the extra 5 MW provides 20 MWh more energy capacity. Discharge still cannot exceed the load at each site.",
        "",
        "| Sites | New firsts tested | Mean award at 1,500 (MW) | Extra charge rate only (MW) | Extra energy only (MW) | Both at 1,505 (MW) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    mech = read(HERE / "mechanism.csv")
    diag = []
    fields = {f["id"]: f for f in FS}
    for sh in ("eight", "five"):
        ms = [x for x in mech if x["layout"] == sh]
        gains = {
            x["scenario"]: x
            for x in details
            if x["layout"] == sh
            and x["from_mw"] == "1500"
            and x["to_mw"] == "1505"
            and x["win_delta"] == 1
        }
        assert {x["scenario"] for x in ms} == set(gains)
        for m in ms:
            d = gains[m["scenario"]]
            assert (
                abs(float(m["base_mw"]) - d["old_award"]) < 1e-6
                and abs(float(m["both_mw"]) - d["new_award"]) < 1e-6
            )
            field = fields[m["scenario"]]
            t = bid(sh, "1505")
            for mode in ("charge_only", "energy_only"):
                r, status = read_case(
                    HERE / "diagnostics", f"{sh}_1505_{mode}", t, field
                )
                assert status == "ok"
                audit(r, t, field)
                assert abs(float(m[mode + "_mw"]) - r["award"]) < 1e-6
                site_mw = np.array(r["site_awards"])
                if mode == "charge_only":
                    assert np.max(abs(np.array(r["soc"])) - 2 * site_mw) < 1e-5
                else:
                    assert np.max(np.array(r["purchases"]) - 2 * site_mw) < 1e-5
                m[mode + "_win"] = r["first"]
                m[mode + "_rank"] = r["rank"]
        means = [
            fmean(float(x[k]) for x in ms)
            for k in ("base_mw", "charge_only_mw", "energy_only_mw", "both_mw")
        ]
        lines.append(
            f"| {sh.title()} | {len(ms)} | "
            + " | ".join(f"{a:,.2f}" for a in means)
            + " |"
        )
        diag.append(
            f"On {sh} sites, restoring extra energy alone retained {sum(m['energy_only_win'] for m in ms)} of {len(ms)} new wins. Restoring only extra charging power retained {sum(m['charge_only_win'] for m in ms)}."
        )
    write_csv(HERE / "diagnostic_ranks.csv", mech)
    lines += [
        "",
        " ".join(diag) + " See [individual diagnostic results](diagnostic_ranks.csv).",
    ]
    lines += [
        "",
        "## Direct head-to-head in one market",
        "",
        "For each field, the 1,505 MW bid plays as Team 07 and a 1,500 MW bid on the same buses replaces the nearest rival, starting level. The eight other rivals stay in place. This changes the lineup and creates direct overlap at every selected bus. Beating the other bid can still leave us behind a third team. This is a stress test, separate from the nine-rival comparison.",
        "",
        "| Sites | 1,505 outscores 1,500 | 1,500 outscores 1,505 | Both full | Larger bid wins when both full | 1,505 first overall | 1,500 first overall |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in dresults:
        lines.append(
            f"| {r['layout'].title()} | {r['large_wins']} | {r['small_wins']} | {r['both_full']} | {r['larger_won_equal_full']} | {r['large_first']} | {r['small_first']} |"
        )
    lines += [
        "",
        "## Audit and files",
        "",
        "The [47 simulated lineups](../live/all_fields.json) are the same ones used during bid development. Counts are conditional on these bids and modeled standing gaps. They are not forecasts. We verified the original inputs and checked awards, the stored hourly purchase and price data for our bid, storage balance, and all ten scores. Existing runs were reused where the inputs matched. No submission files were changed.",
        "",
        "[Standings](standings.csv) · [Changes by battery pair](differences.csv) · [Scenario details](scenarios.csv) · [Direct comparison](same_market.csv) · [Charging and energy tests](mechanism.csv)",
        "",
        "In the CSVs, monetary columns ending in _m are in millions of dollars. Power and awards are MW. Paid prices are dollars per MWh. Changes are measured from the smaller battery to the larger battery. Mean scores use the course’s discounted ten-year weights. The price and volume terms in the detail file are two ways of explaining the same bill change and should be used separately.",
        "",
        "Reproduce from the team repository with the existing study data and solver environment.",
        "",
        "```sh",
        "export PYTHONPATH=analysis/week3:ercot-connection-game/src",
        ".venv/bin/python analysis/week3/w3s2_battery_effect.py",
        ".venv/bin/python analysis/week3/w3s2_battery_mechanism.py",
        ".venv/bin/python analysis/week3/w3s2_battery_effect_report.py",
        "```",
        "",
    ]
    (HERE / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    report(*tests(SHAPES, ["five", "eight"]))
