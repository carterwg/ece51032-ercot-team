"""What makes W3S2 prices cheap, and how much demand keeps them cheap?

Run from the team root with PYTHONPATH=analysis/week3:ercot-connection-game.
Use tasks explain, sweep, compare, smaller, remaining, edge, then summarize after
the benchmark and price swap study have run. The sweep uses static withdrawals
only. The matched tests rerun allocation and joint storage dispatch.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from w3s2_grid import NATIVE, WEIGHT, Day, Study, grid, model, optimize, read
from w3s2_layouts import loads, rivals
from w3s2_lmp_benchmark import DEST, inputs
from w3s2_price_swap import BASE, FRESH, S, bid, execute, piece, records, report
from w3s2_results import write_csv

OUT = S / "corridors"
TABLE = read(DEST / "buses.csv")
CHEAP = [r["bus"] for r in TABLE if float(r["mean_settlement_lmp"]) < 17]
SIZES = (0, 0.5, 1, 2, 3, 5, 8, 10, 12, 15, 20, 25, 35, 50, 75)
W = WEIGHT / WEIGHT.sum()


def sweep_hour(t):
    from w3s1_bus_screen import PeriodScreen

    # Fixed comparison background from the W3S2 screening study.
    sc = PeriodScreen(t, loads() + rivals(3500 if t < 96 else 0))
    own = Counter({b: c for b, c, g, p in BASE})
    values = []
    try:
        assert own["1041"] == 75 and own["2091"] == 75 and sum(own.values()) == 1500
        for bus in CHEAP:
            if bus in own:
                continue
            for mw in SIZES:
                change = own.copy()
                change["2091"] -= mw
                change[bus] += mw
                price = sc.price(change, list(change))
                if price is None:
                    values.append([np.nan] * 3)
                else:
                    values.append(
                        [price[-1], price[7], np.dot(list(change.values()), price)]
                    )
    finally:
        sc.model.dispose()
    return values


def sweep(workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        data = np.asarray(list(pool.map(sweep_hour, range(120))))
    average = np.einsum("h,hbf->bf", W, data)
    base = average[0]
    own = {x[0] for x in BASE}
    pairs = [(b, q) for b in CHEAP if b not in own for q in SIZES]
    rows = []
    for (b, q), (p, old, bill), ok in zip(
        pairs, average, np.isfinite(data[:, :, 0]).sum(0), strict=True
    ):
        if not q:
            assert abs(bill - base[2]) < 1e-4
        rows.append(
            {
                "bus": b,
                "mw": q,
                "feasible_hours": ok,
                "site_lmp": p,
                "lmp_1041": old,
                "delta_1041": old - base[1],
                "electricity_saving_m": (base[2] - bill) * WEIGHT.sum() / 1e6,
            }
        )
    write_csv(OUT / "static.csv", rows)
    for b in CHEAP:
        group = [r for r in rows if r["bus"] == b and r["feasible_hours"] == 120]
        if group:
            best = max(group, key=lambda r: r["electricity_saving_m"])
            print(
                b,
                best["mw"],
                round(best["electricity_saving_m"], 2),
                *[round(r["site_lmp"], 2) for r in group],
            )


def duals(case):
    """Recover the line component of each *raw* LMP from daily dispatch duals."""
    f, r = case
    s = Study([r["team"]] + f["teams"])
    alpha = np.concatenate(r["alphas"])
    z = s.z
    values = np.zeros((120, len(z.lines)))
    ref = np.zeros(120)
    for day in range(5):
        with model("dispatch") as m:
            d = Day(s, m, day, alpha, alloc=False)
            optimize(m, [d])
            ref[d.hours] = d.bal.Pi
            for row, hour, line in d.rows:
                np.add.at(values, (d.hours[hour], line), row.Pi)
    active = np.flatnonzero(np.max(np.abs(values), axis=0))
    raw = ref[:, None] + values[:, active] @ z.h[active, :]
    with np.load(DEST / (f["id"] + ".npz")) as prior:
        error = np.max(np.abs(raw - prior["prices"]))
        assert error < 1e-5, (f["id"], error)
    return W @ values, error


def explain(workers):
    cases = [(f, r) for f, r in inputs() if r["full"]]
    assert len(cases) == 39 and all(r["team"] == BASE for f, r in cases)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(duals, cases))
    z = grid()
    lines = {r["branch_id"]: r for r in read(NATIVE / "branch_limits.csv")}
    # Use equal weights across grid buses to remove the reference price.
    h = z.h - z.h.mean(axis=1, keepdims=True)
    dual = np.vstack([r[0] for r in results])
    contribution = h * dual.mean(axis=0)[:, None]
    raw = np.zeros(len(z.ix))
    for r in TABLE:
        raw[z.ix[r["bus"]]] = float(r["mean_raw_lmp"])
    err = abs(raw - raw.mean() - contribution.sum(axis=0)).max()
    assert err < 1e-6
    print(
        "max hourly error", max(r[1] for r in results), "mean decomposition error", err
    )
    rows = []
    for r in TABLE:
        if float(r["mean_settlement_lmp"]) >= 20:
            continue
        b = r["bus"]
        j = z.ix[b]
        k, second = np.argsort(contribution[:, j])[:2]
        line = z.lines[k]
        branch = lines[line]
        count = np.count_nonzero((dual * h[:, j]).argmin(axis=1) == k)
        rows.append(
            {
                "bus": b,
                "settlement_lmp": float(r["mean_settlement_lmp"]),
                "raw_lmp": raw[j],
                "primary_line": line,
                "from_bus": branch["from_bus_id"],
                "to_bus": branch["to_bus_id"],
                "primary_discount_vs_raw_mean": -contribution[k, j],
                "primary_cases": count,
                "total_cases": len(results),
                "second_line": z.lines[second],
                "second_discount_vs_raw_mean": -contribution[second, j],
                "flow_b00043_for_plus75_mw": -75 * h[z.lines.index("b00043"), j],
                "flow_b00364_for_plus75_mw": -75 * h[z.lines.index("b00364"), j],
                "flow_b00398_for_plus75_mw": -75 * h[z.lines.index("b00398"), j],
            }
        )
    write_csv(OUT / "groups.csv", rows)
    for cap in (13, 15, 17, 18, 19, 20):
        print(
            "under",
            cap,
            Counter(r["primary_line"] for r in rows if r["settlement_lmp"] < cap),
        )


def smaller(workers):
    # Keep exactly 1495 MW total power, and transfer it 1-for-1 with load.
    execute(
        "independent_small",
        {
            "S3038_5": piece(3038, 5, 0),
            "S3056_08": piece(3056, 0.8, 0),
            "S3022_20": piece(3022, 20, 0),
            "S3085_15": piece(3085, 15, 0),
        },
        FRESH,
        workers,
    )


def remaining(workers):
    # Complete all eight sub-$13 alternatives, plus first distinct line above $17.
    execute(
        "independent_more",
        {f"B{b}": bid(b) for b in (3080, 3085, 3086, 3087, 3137)},
        FRESH,
        workers,
    )


def compare(workers):
    execute(
        "independent",
        {
            "B3038": bid(3038),
            "B3056": bid(3056),
            "B3038_5": piece(3038, 5),
            "B3056_05": piece(3056, 0.5),
        },
        FRESH,
        workers,
    )


def edge(workers):
    execute("independent_edge", {"S3056_1": piece(3056, 1, 0)}, FRESH, workers)


def summarize(_workers):
    """Pair LMPs with the same background and allocation status in both bids."""
    import csv
    from statistics import fmean

    cases = {
        **records("first"),
        **records("independent"),
        **records("independent_small"),
        **records("independent_more"),
        **records("independent_edge"),
    }
    report(cases, "independent")
    baseline = cases["base"]
    with (NATIVE / "bus.csv").open() as f:
        ix = {r["bus_id"]: i for i, r in enumerate(csv.DictReader(f))}
    rates = {}
    for key in baseline:
        with np.load(DEST / (key + ".npz")) as x:
            rates[key] = W @ x["prices"].clip(0, 5000)

    def collect(name, cases_by_field):
        sample = next(iter(cases_by_field.values()))
        bus = sample["site"]
        common = [
            k for k, v in cases_by_field.items() if v["full"] and baseline[k]["full"]
        ]

        def full_mean(func):
            return fmean(func(k) for k in common) if common else None

        rows = list(cases_by_field.values())

        def average(col):
            return fmean(r[col] for r in rows)

        return {
            "bid": name,
            "bus": bus,
            "load": sample["site_load"],
            "battery": sample["site_power"],
            "n": len(rows),
            "matched_full": len(common),
            "lmp_before": full_mean(lambda k: rates[k][ix[bus]]),
            "lmp_after": full_mean(lambda k: cases_by_field[k]["site_lmp"]),
            "paid_after": full_mean(lambda k: cases_by_field[k]["site_paid"]),
            "lmp_1041_before": full_mean(lambda k: baseline[k]["old1041_lmp"]),
            "lmp_1041_after": full_mean(lambda k: cases_by_field[k]["old1041_lmp"]),
            "paid_1041_after": full_mean(lambda k: cases_by_field[k]["old1041_paid"]),
            "paid_1041_change": full_mean(
                lambda k: (
                    cases_by_field[k]["old1041_paid"] - baseline[k]["old1041_paid"]
                )
            ),
            "full_score_delta_m": full_mean(
                lambda k: cases_by_field[k]["score_delta_m"]
            ),
            "full_saving_m": full_mean(lambda k: cases_by_field[k]["bill_saving_m"]),
            "full": sum(r["full"] for r in rows),
            "first": sum(r["win"] for r in rows),
            "score_delta_m": average("score_delta_m"),
            "better": sum(r["score_delta_m"] > 1e-6 for r in rows),
            "worst_delta_m": min(r["score_delta_m"] for r in rows),
            "mean_mw": average("award"),
            "cuts_1041": sum(r["old1041_mw"] < 74.99999 for r in rows),
            "cuts_target": sum(r["site_mw"] < sample["site_load"] - 1e-5 for r in rows),
            "direct_rival_cases": sum(
                any(str(r[0]) == bus for t in f["teams"] for r in t) for f in FRESH
            ),
        }

    allrows = [collect(name, c) for name, c in cases.items()]
    write_csv(OUT / "comparisons.csv", allrows)
    cheap = read(OUT / "groups.csv")
    candidates = {
        r["bus"]
        for r in cheap
        if float(r["settlement_lmp"]) < 13 and r["primary_line"] != "b00043"
    }
    assert len(candidates) == 8 and candidates <= {
        r["bus"] for r in allrows if r["load"] == 75
    }
    assert all(
        abs(baseline[k]["site_lmp"] - rates[k][ix["2091"]]) < 1e-5 for k in baseline
    )
    assert all(r["direct_rival_cases"] == 0 for r in allrows)
    by_name = {r["bid"]: r for r in allrows}
    assert all(by_name[f"B{b}"]["score_delta_m"] < 0 for b in candidates)
    move = by_name["S3038_5"]
    tiny = by_name["S3056_08"]
    edge_case = by_name["S3056_1"]
    other = by_name["B3137"]
    page = [
        "# W3S2 · Which buses share 1041’s discount?",
        "",
        "**Keep the 75 MW site at 1041.** Eight buses below $13/MWh get most of their discount from other lines. Moving all 75 MW from 2091 to any of the eight lowered the average score in the matched simulations.",
        "",
        "A low marginal price measures the next increment of demand at the original dispatch. Adding load can use up local surplus generation and raise the price on every MWh purchased at the site.",
        "",
        f"**3137 merits further testing for a full 75 MW.** It started at $17.44/MWh in the 39-case screen. Its average score gain of ${other['score_delta_m']:.2f}M came mostly from smaller cuts at 1041 in two scenarios. The gain averaged just ${other['full_score_delta_m']:.2f}M when both bids received the full 1,500 MW. Each bid finished first in 12 of 14 cases.",
        "",
        f"Moving 5 MW of load and 5 MW of battery to 3038 improved the score in {move['better']}/14 cases, by ${move['score_delta_m']:.2f}M on average across all 14. Moving 0.8 MW of each to 3056 gained ${tiny['score_delta_m']:.2f}M on average. The 3056 paid rate went from ${tiny['paid_after']:.2f}/MWh at 0.8 MW to ${edge_case['paid_after']:.2f}/MWh at 1 MW. Neither smaller move increased first-place finishes.",
        "",
        "## Sources of the discount",
        "",
        "The 2,000-bus mean settlement price was $20.80/MWh. Each of the 23 buses below $13/MWh had a consistent main source of its discount across the 39 simulations where the original nine sites received all 1,500 MW. The groups below describe the binding lines in those simulations.",
        "",
        "| Constrained line | Buses below $13/MWh | Price range ($/MWh) |",
        "|---|---|---:|",
    ]
    for key in ["b00043", "b00364", "b00398"]:
        g = [
            r
            for r in cheap
            if float(r["settlement_lmp"]) < 13 and r["primary_line"] == key
        ]
        assert all(int(r["primary_cases"]) == 39 for r in g)
        low = float(g[0]["settlement_lmp"])
        high = float(g[-1]["settlement_lmp"])
        span = f"{low:.2f}–{high:.2f}" if len(g) > 1 else f"{low:.2f}"
        page.append(
            f"| {g[0]['from_bus']}–{g[0]['to_bus']} | {', '.join(sorted(r['bus'] for r in g))} | {span} |"
        )
    page += [
        "",
        "These three lines also account for all 39 buses below $17/MWh. The next distinct line, 3083–3082, appears at bus 3137 ($17.44/MWh). That bus also shares some of 3038’s discount.",
        "",
        "To isolate the electrical overlap, I balanced 75 MW of demand with generation spread equally across all buses before redispatch. At 1041, that demand reduces exports over 1025–1020 by 21.62 MW. At 1061, the reduction is 21.65 MW. At 3038, the change is only 0.02 MW in magnitude. The 1041 and 1061 sites use the same local surplus.",
        "",
        "## Matched allocation and dispatch tests",
        "",
        "Each variant moves demand out of 2091 while keeping 75 MW and a 55.75 MW battery at 1041. The original plan requests 1,500 MW with 1,495 MW of batteries. The 75 MW replacements use 76 MW of battery at the new site. For smaller moves we transfer the same MW of storage with the load, adding 1 MW only where shown. All nine modeled rivals have storage power capped at each site’s grid load.",
        "",
        "Prices are in $/MWh. Each row uses the same scenarios before and after the change where both portfolios earned 1,500 MW. LMPs are weighted by the 120 scoring periods. The paid rate reflects actual purchases after storage dispatch. The last four columns cover all 14 scenarios, including cuts. First place assumes a zero lead over the closest rival. A higher score beats the original plan in that scenario, regardless of rank.",
        "",
        "| Site | Load / battery (MW) | Matched | Site LMP before → after | Paid at site | 1041 LMP before → after | Full | First | Higher score | Mean score change ($M) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in sorted(
        allrows, key=lambda r: (r["bid"] != "base", -r["load"], r["bus"], r["battery"])
    ):

        def compare_lmp(key, r=r):
            return (
                f"{r[key + '_before']:.2f} → {r[key + '_after']:.2f}"
                if r["matched_full"]
                else "—"
            )

        paid = f"{r['paid_after']:.2f}" if r["matched_full"] else "—"
        page.append(
            f"| {r['bus']} | {r['load']} / {r['battery']} | {r['matched_full']} | {compare_lmp('lmp')} | {paid} | {compare_lmp('lmp_1041')} | {r['full']} | {r['first']} | {r['better']} | {r['score_delta_m']:+.2f} |"
        )
    page += [
        "",
        "## Checks and limitations",
        "",
        "For each line, I multiplied its signed dispatch shadow price by each bus’s sensitivity to that line relative to the average bus. I then averaged the contributions using the course period weights. Their sum reproduced the raw LMP difference from the grid mean. I used settlement prices clipped to $0–5,000/MWh to select the buses. The line effect explains the raw price, so it can exceed the settlement discount.",
        "",
        "At 3056 a 183.88 MW zero-cost generator has a single 180 MW export path. With 3.048 MW of carryover load and no native demand, only 0.832 MW of nominal surplus remains before storage or new rival demand. A zero price at the original dispatch is sensitive to small changes in demand.",
        "",
        "The 14 scenarios reuse earlier rival assumptions. None of the nine other teams placed new demand directly at these test sites or 1041. Direct competition could eliminate the small savings. The static sweep holds storage idle and uses one fixed background. Use the matched tests above for decisions.",
        "",
        "[Line contributions](groups.csv) · [Matched results](comparisons.csv) · [Individual cases](../independent_cases.csv) · [Static sweep](static.csv) · [Analysis code](../../../../analysis/week3/w3s2_cheap_pockets.py)",
    ]
    (OUT / "README.md").write_text("\n".join(page) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = {
        f.__name__: f
        for f in (sweep, explain, compare, smaller, remaining, edge, summarize)
    }
    parser.add_argument("task", choices=tasks)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    tasks[args.task](args.workers)
