"""Report prices only on matched, full-service comparisons."""

from statistics import fmean, median

from w3s2_service_price import ADJ, DEST, EIGHT, POWER, VOLUME, read, write_csv
from w3s2_service_price_fields import SCENARIOS, SEED, eligible


def value(r, k="paid"):
    return float(r[k])


def basic():
    all_rows = read(DEST / "no_rivals.csv")
    out = []
    for power in POWER:
        matches = [r for r in all_rows if int(r["battery"]) == power]
        assert len([r for r in matches if r["bus"].isdigit()]) == 2000
        by_bus = {r["bus"]: r for r in matches if r["status"] == "full"}
        single = sorted((r for k, r in by_bus.items() if k.isdigit()), key=value)
        cheapest = single[0]
        e = by_bus[EIGHT]
        assert all(value(r, "mw") == 1500 for r in single + [e])
        if power == 1505:
            assert abs(value(by_bus[ADJ]) - value(e)) < 0.0001
        out.append(
            {
                "battery": power,
                "feasible": len(single),
                "eight": value(e),
                "single_min_bus": cheapest["bus"],
                "single_min": value(cheapest),
                "single_median": median(map(value, single)),
                "single_mean": fmean(map(value, single)),
                "single_max": value(single[-1]),
                "b6161": value(by_bus["6161"]),
                "eight_lmp": value(e, "load_weighted_lmp"),
                "min_single_lmp": min(value(r, "load_weighted_lmp") for r in single),
                "eight_saving_m": value(cheapest, "bill_m") - value(e, "bill_m"),
                "singles_cheaper": sum(value(r) < value(e) for r in single),
            }
        )
    write_csv(DEST / "solo_summary.csv", out)
    return out


def fields():
    rows = read(DEST / "matched_prices.csv")
    groups = ["distributed", "lowest_solo", "week2", "random", "week2_1501"]
    byplan = {g: {r["scenario"]: r for r in rows if r["plan"] == g} for g in groups}
    ids = [f["id"] for f in SCENARIOS]
    assert len(rows) == len(groups) * len(ids)
    assert all(set(table) == set(ids) for table in byplan.values())
    assert len({v["bus"] for v in byplan["random"].values()}) == len(ids)
    d = byplan["distributed"]
    totals = []
    pairs = []
    for k, table in byplan.items():
        full = [i for i in ids if table[i]["full"] == "1"]
        matched = [i for i in full if d[i]["full"] == "1"]

        def avg(data, ii, key="paid"):
            return fmean(value(data[j], key) for j in ii) if ii else None

        costs = []
        for i in matched:
            diff = value(table[i]) - value(d[i])
            saving = value(table[i], "bill_m") - value(d[i], "bill_m")
            assert abs(diff * VOLUME / 1e6 - saving) < 1e-4
            costs.append(diff)
            if k != "distributed":
                pairs.append(
                    {
                        "case": k,
                        "scenario": i,
                        "bus": table[i]["bus"],
                        "single": value(table[i]),
                        "eight": value(d[i]),
                        "eight_advantage_per_mwh": diff,
                        "eight_saving_m": saving,
                        "single_lmp": value(table[i], "load_weighted_lmp"),
                        "eight_lmp": value(d[i], "load_weighted_lmp"),
                    }
                )
        totals.append(
            {
                "case": k,
                "scenarios": len(table),
                "full": len(full),
                "avg_mw": avg(table, ids, "mw"),
                "paid_own_full": avg(table, full),
                "both_full": len(matched),
                "single_paid_matched": avg(table, matched),
                "eight_paid_matched": avg(d, matched),
                "single_lmp_matched": avg(table, matched, "load_weighted_lmp"),
                "eight_lmp_matched": avg(d, matched, "load_weighted_lmp"),
                "eight_cheaper": sum(x > 1e-6 for x in costs),
                "single_cheaper": sum(x < -1e-6 for x in costs),
                "mean_saving_m": fmean(costs) * VOLUME / 1e6 if costs else None,
                "median_advantage": median(costs) if costs else None,
            }
        )
    write_csv(DEST / "matched_summary.csv", totals)
    write_csv(DEST / "equal_service.csv", pairs)
    return totals


def report():
    solo = basic()
    matched = fields()
    eight, top, week = read(DEST / "price_breakdown.csv")
    site = read(DEST / "contributions.csv")
    local = next(r for r in site if r["bus"] == "1041")
    savings = value(local, "load") / 1500 * (value(top) - value(local))
    best = eligible()[0][1]
    assert best == top["case"]
    m = solo[0]
    d = matched[0]
    rival = matched[1]
    lines = [
        "# W3S2 electricity cost for 1,500 MW",
        "",
        f"**The eight sites paid ${m['eight']:.3f}/MWh. The cheapest full-size single bus was {best} at ${m['single_min']:.3f}/MWh.** Both used 1,505 MW of four-hour storage, with no other new bids. The difference is ${m['eight_saving_m']:.2f} million on the discounted ten-year electricity bill.",
        "",
        "## Same load and battery size",
        "",
        "We retained W3S1 and tested each W3S2 layout separately. Every row represents 1,500 MW of load, zero new private generation and the same battery power for both alternatives. Prices are in $/MWh. The single-bus mean and median weight each feasible bus equally.",
        "",
        "| Battery MW | Feasible single buses | Eight sites | Cheapest single | Bus | 6161 | Median single | Mean single |",
        "|---:|---:|---:|---:|---|---:|---:|---:|",
    ]
    for r in solo:
        lines.append(
            f"| {r['battery']:,} | {r['feasible']:,} of 2,000 | {r['eight']:.4f} | {r['single_min']:.4f} | {r['single_min_bus']} | {r['b6161']:.4f} | {r['single_median']:.4f} | {r['single_mean']:.4f} |"
        )
    lines += [
        "",
        "## How the price changes with load",
        "",
        "The first two price columns use the requested MW at each site and the model’s hourly weights. The final column uses actual purchases, including battery charging. The difference between the last two columns shows the benefit of shifting purchases across hours.",
        "",
        "| Layout | Before adding W3S2 load | After adding W3S2 load | Effective price paid |",
        "|---|---:|---:|---:|",
    ]
    for r in (eight, top, week):
        label = "Eight sites" if r["case"] == EIGHT else r["case"]
        lines.append(
            f"| {label} | {value(r, 'initial_lmp'):.3f} | {value(r, 'after_lmp'):.3f} | {value(r):.3f} |"
        )
    lines += [
        "",
        f"Only {sum(int(r['could_serve_1500_alone']) for r in site[:8])} of the eight sites can serve 1,500 MW individually. Bus 1041 serves 75 MW in this portfolio at ${value(local):.3f}/MWh. Relative to the best single-bus rate, that 5% portion contributes ${savings:.3f}/MWh of the ${value(top) - value(eight):.3f}/MWh overall advantage. This is a breakdown of the bill. Moving that portion would itself change prices.",
        "",
        "## Consistency when nine rivals also bid",
        "",
        f"The same 46 lineups were used for each layout, leaving out the extra-battery stress case. Each run contains just one of our alternatives and the same nine original rival bids. Allocation and dispatch are solved again. The eight sites received 1,500 MW in **{d['full']} of 46** lineups. Each row below compares prices only where both alternatives received all 1,500 MW. Rows can therefore cover different lineups.",
        "",
        "| Single-site alternative | Single full / 46 | Both full | Single paid | Eight paid | Eight cheaper | Average eight-site bill savings |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r, label in zip(
        matched[1:],
        [
            f"{best}, best without rivals",
            "6161",
            "Random feasible bus",
            "6161 with 1,501 MW",
        ],
        strict=True,
    ):
        n = r["both_full"]
        amounts = (
            f"{r['single_paid_matched']:.3f} | {r['eight_paid_matched']:.3f} | {r['eight_cheaper']}/{n} | ${r['mean_saving_m']:.2f}M"
            if n
            else "— | — | — | —"
        )
        lines.append(f"| {label} | {r['full']} | {n} | {amounts} |")
    lines += [
        "",
        f"The first three rows use 1,505 MW of storage. For the random row we drew 46 distinct buses uniformly without replacement from the {m['feasible']} feasible buses, one per lineup (seed {SEED}). The last row separately checks the earlier 1,501 MW proposal against our 1,505 MW bid. The rival bids are hypothetical. We did not optimize across all 2,000 buses again for each rival lineup.",
        "",
        f"The distributed plan averaged ${d['eight_lmp_matched']:.3f}/MWh in load-weighted LMP and ${d['eight_paid_matched']:.3f}/MWh in actual purchases over its {d['full']} full awards. Its mean award across all 46 was {d['avg_mw']:,.1f} MW, versus {rival['avg_mw']:,.1f} MW for {best}.",
        "",
        f"Bus {best} was cheaper in {rival['single_cheaper']} of {rival['both_full']} equal-service cases. Its average load-weighted LMP was slightly lower (${rival['single_lmp_matched']:.3f} versus ${rival['eight_lmp_matched']:.3f}/MWh). Battery dispatch shifted purchases enough to give the eight sites a small edge on average cost. The small sample gives little evidence of a consistent price advantage for either layout in these particular lineups.",
        "",
        "[Matched summary](matched_summary.csv) · [Standalone summary](solo_summary.csv) · [LMP before and after new load](price_breakdown.csv)",
        "",
        "## How to reproduce the comparison",
        "",
        "All 2,000 single buses were tested at 1,505 MW by fixing full service and solving the five representative days, stopping on a proven infeasible day. A smaller battery cannot restore feasibility with the same load, because its operating range is a subset of the larger one. All feasible buses were checked at the smaller sizes. The distributed 1,500 and 1,501 MW controls place storage in proportion to load. The main 1,505 MW plan uses 76 MW at 1041 and 300.1325 MW at 2113. The 0.10 MW redistribution has the same standalone effective price to four decimals.",
        "",
        f"The effective price is the discounted bill divided by discounted MWh purchased. We multiply each site's hourly settlement LMP by its own grid purchases and the period weight, then sum across sites and 120 hours. Full-service purchases total {VOLUME:,.2f} discounted MWh because storage returns to its starting charge every day. Battery capital costs are excluded. Check [site prices](contributions.csv), [all buses](buses.csv), [storage controls](no_rivals.csv), [every rival lineup](matched_prices.csv) and [equal-service pairs](equal_service.csv).",
        "",
        "Run from the team repository with the saved W3S2 inputs and previous eight-site and 6161 results.",
        "",
        "```sh",
        "export PYTHONPATH=analysis/week3:ercot-connection-game/src",
        *[
            ".venv/bin/python analysis/week3/w3s2_service_price" + suffix + ".py"
            for suffix in ("", "_breakdown", "_fields", "_report")
        ],
        "```",
    ]
    (DEST / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
