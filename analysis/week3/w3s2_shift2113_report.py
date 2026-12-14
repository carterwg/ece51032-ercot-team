"""Audit the 46 original rival fields for each complete 2113 transfer replay."""

from decimal import Decimal
from statistics import fmean, median

from w3s2_compare_194_report import audit
from w3s2_grid import read
from w3s2_service_price import VOLUME
from w3s2_shift2113 import (
    CASES,
    DEST,
    KEYS,
    SCENARIOS,
    checked,
    details,
    job,
    key,
    read_case,
    screen,
    team,
    write_csv,
)


def get(tup, f):
    x, y = tup
    t = team(x, y)
    if x == y == 0:
        r = checked("eight", "1505", f)
    else:
        k, t, *_ = job(x, y, KEYS[f["id"]])
        r, status = read_case(CASES, k, t, f)
        assert status == "ok", (x, y, f["id"], status)
        audit(r, t, f)
    assert r["hours"] == 120 and r["options"]["strict"]
    m = details(t, r["price"], r["purchases"], r["site_awards"], r["bill"])
    assert (abs(m["mw"] - 1500) < 1e-6) == bool(r["full"])
    return {
        "case": key(x, y),
        "x": x,
        "y": y,
        "scenario": f["id"],
        "family": f["family"],
        "full": int(r["full"]),
        "first": int(r["first"]),
        "rank": r["rank"],
        "round_first": int(r["score"] > max(r["scores"][1:]) + 0.01),
        "score_m": r["score"] / 1e6,
        "margin_m": r["margin"] / 1e6,
        "cuts": " / ".join(
            f"{b} ({c - q:.3f})"
            for (b, c, _, _), q in zip(t, r["site_awards"], strict=True)
            if c - q > 1e-6
        ),
        **m,
    }


def summary(coord, data, base):
    x, y = coord
    for r, b in zip(data, base, strict=True):
        assert r["scenario"] == b["scenario"]
        r.update(
            base_full=b["full"],
            base_mw=b["mw"],
            base_paid=b["paid"],
            base_lmp=b["load_weighted_lmp"],
            base_first=b["first"],
            delta_mw=r["mw"] - b["mw"],
            delta_score_m=r["score_m"] - b["score_m"],
        )
        if b["full"] and r["full"]:
            r.update(
                paid_reduction=b["paid"] - r["paid"],
                lmp_reduction=b["load_weighted_lmp"] - r["load_weighted_lmp"],
                saving_m=b["bill_m"] - r["bill_m"],
            )
            assert (
                abs(r["paid_reduction"] * VOLUME / 1e6 - r["saving_m"]) < 1e-5
                and abs(r["saving_m"] - r["delta_score_m"]) < 1e-5
            )
    common = [r for r in data if r["base_full"] and r["full"]]
    full = [r for r in data if r["full"]]
    assert len(data) == 46 and len(common) > 0

    def cases(pred):
        return " ".join(r["scenario"].removeprefix("holdout_") for r in data if pred(r))

    def avg(k, rows=common):
        return fmean(r[k] for r in rows)

    return {
        "x": x,
        "y": y,
        "mw_1041": 75 + x,
        "mw_2091": 75 + y,
        "mw_2113": 300 - x - y,
        "n": len(data),
        "both_full": len(common),
        "all_full": len(full),
        "gains": cases(lambda r: r["full"] and not r["base_full"]),
        "losses": cases(lambda r: r["base_full"] and not r["full"]),
        "before_lmp": avg("base_lmp"),
        "after_lmp": avg("load_weighted_lmp"),
        "lmp_reduction": avg("lmp_reduction"),
        "before_paid": avg("base_paid"),
        "after_paid": avg("paid"),
        "paid_reduction": avg("paid_reduction"),
        "median_reduction": median(r["paid_reduction"] for r in common),
        "saving_m": avg("saving_m"),
        "cheaper": sum(r["saving_m"] > 1e-5 for r in common),
        "more_expensive": sum(r["saving_m"] < -1e-5 for r in common),
        "min_saving_m": min(r["saving_m"] for r in common),
        "max_saving_m": max(r["saving_m"] for r in common),
        "own_full_paid": avg("paid", full),
        "own_full_lmp": avg("load_weighted_lmp", full),
        "overall_mean_mw": avg("mw", data),
        "min_mw": min(r["mw"] for r in data),
        "overall_score_change_m": avg("delta_score_m", data),
        "first": sum(r["first"] for r in data),
        "won_more": cases(lambda r: r["first"] and not r["base_first"]),
        "lost_first": cases(lambda r: r["base_first"] and not r["first"]),
        "round_first": sum(r["round_first"] for r in data),
        "avg_1041": avg("paid_1041"),
        "avg_2091": avg("paid_2091"),
        "avg_2113": avg("paid_2113"),
    }


def validate(layouts):
    import csv
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS
    from ercot_game.csv_validator import validate_csv_submission
    from w3s2_grid import NATIVE, ROOT

    used = {
        r["site_id"] for r in read(ROOT / "submissions/week3/team07_week3_sub1.csv")
    }
    layouts_csv = []
    with TemporaryDirectory() as d:
        path = Path(d) / "team07_week3_sub2.csv"
        for x, y in layouts:
            with path.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(CANONICAL_CSV_COLUMNS)
                for j, (b, c, g, p) in enumerate(team(x, y), 1):
                    sid = f"w3-s2-{j:04}"
                    assert sid not in used
                    energy = Decimal(str(p)) * 4
                    w.writerow(["team07", sid, b, c, g, p, energy])
                    layouts_csv.append(
                        {
                            "x": x,
                            "y": y,
                            "bus": b,
                            "load_mw": c,
                            "battery_mw": p,
                            "battery_mwh": energy,
                        }
                    )
            check = validate_csv_submission(
                path,
                artifact_dir=NATIVE,
                horizon=120,
                max_team_connection_capacity_mw=1500,
            )
            assert check.valid and check.site_count == len(team(x, y))
    write_csv(DEST / "tested_layouts.csv", layouts_csv)


def gather():
    import re

    coords = [(0, 0)]
    for path in sorted(CASES.glob("x*_y*__holdout_168.json")):
        m = re.fullmatch(r"x(\d+)_y(\d+)__holdout_168.json", path.name)
        if not m:
            continue
        point = tuple(map(int, m.groups()))
        if all((CASES / f"{key(*point)}__{f['id']}.json").exists() for f in SCENARIOS):
            coords.append(point)
    base = [get((0, 0), f) for f in SCENARIOS]
    assert sum(r["full"] for r in base) == 39
    results = []
    rows = []
    for c in coords:
        arr = [get(c, f) for f in SCENARIOS]
        st = summary(c, arr, base)
        solo = screen((*c, 0))
        st.update(alone_paid=solo["paid"], alone_lmp=solo["load_weighted_lmp"])
        results.append(st)
        rows.extend(arr)
    validate(coords)
    write_csv(DEST / "summary.csv", results)
    write_csv(DEST / "paired.csv", rows)
    write_csv(
        DEST / "shortfalls.csv",
        [r for r in rows if not r["base_full"] or not r["full"]],
    )
    return results, rows


def summarize_screen():
    import collections

    curves = collections.defaultdict(list)
    for r in read(DEST / "sensitivity.csv"):
        curves[int(r["x"]), int(r["y"])].append(r)
    assert len(curves) == 65
    output = []
    for (x, y), rs in sorted(curves.items()):
        assert len({r["scenario"] for r in rs}) == 39
        values = [float(r["reduction"]) for r in rs if r["reduction"]]
        output.append(
            {
                "x": x,
                "y": y,
                "screen_feasible": len(values),
                "avg_paid_saving_screen": fmean(values),
            }
        )
    write_csv(DEST / "screen_totals.csv", output)
    return output


def report():
    su, rows = gather()
    curves = summarize_screen()
    base = su[0]
    ok = [r for r in su if not r["losses"]]
    cheap = min(ok, key=lambda r: r["after_paid"])
    lmp = min(ok, key=lambda r: r["after_lmp"])
    floor = min(
        (r for r in ok if r["min_mw"] >= base["min_mw"] - 1e-5),
        key=lambda r: r["after_paid"],
    )
    best_screen = max(
        (r for r in curves if r["screen_feasible"] == 39),
        key=lambda r: r["avg_paid_saving_screen"],
    )
    su.sort(key=lambda r: (bool(r["losses"]), r["after_paid"]))
    k = key(cheap["x"], cheap["y"])
    saved = [r for r in rows if r["case"] == k]
    before = [r for r in rows if r["case"] == key(0, 0)]
    worst = min(saved, key=lambda r: r["mw"])
    original_cases = [r for r in saved if r["base_full"]]
    high = max(original_cases, key=lambda r: r["saving_m"])

    def omit(r):
        return fmean(
            item["saving_m"]
            for item in rows
            if item["case"] == key(r["x"], r["y"])
            and item["base_full"]
            and item["full"]
            and item["scenario"] != high["scenario"]
        )

    robust = max(ok, key=omit)
    consistent = max(ok, key=lambda r: r["cheaper"])
    changes = [
        f"| {b} | {c} | {p} | {float(p) * 4:,.2f} |"
        for b, c, _, p in team(cheap["x"], cheap["y"])
        if b in {"1041", "2091", "2113"}
    ]

    def move(r):
        return f"{r['x']} / {r['y']}"

    def gain(r):
        return f"{r['gains'] or '—'} | {r['losses'] or '—'}"

    def sitecost(r):
        return " | ".join(f"{r['avg_' + str(i)]:.3f}" for i in (1041, 2091, 2113))

    def headline(r):
        return f"{r['x']} MW to 1041 and {r['y']} MW to 2091"

    lines = [
        "# W3S2 • Moving load from bus 2113",
        "",
        f"**Lowest effective price among the complete replays that preserved all 39 full awards** was achieved by moving {headline(cheap)}. The price fell from ${base['after_paid']:.4f} to ${cheap['after_paid']:.4f}/MWh across the same 39 lineups, worth ${cheap['saving_m']:.2f}M on the average discounted ten-year electricity bill. Across all 46 simulated lineups, this layout received 1,500 MW in {cheap['all_full']} cases. The baseline received 1,500 MW in 39.",
        "",
        f"The lowest load-weighted LMP in that group was ${lmp['after_lmp']:.4f}/MWh ({headline(lmp)}). The least expensive option that also held the worst allocation at or above the baseline was {headline(floor)}, at ${floor['after_paid']:.4f}/MWh.",
        "",
        "### Three affected sites for the lowest average price",
        "",
        "| Bus | Load MW | Battery MW | Battery MWh |",
        "|---|---:|---:|---:|",
        *changes,
        "",
        "## Like-for-like price comparison",
        "",
        "In each transfer column the first number is the MW added at 1041 and the second is the MW added at 2091. Each MW moved has one MW of four-hour storage with it. Battery investment is unchanged. All alternatives use 1,500 MW of new load, 1,505 MW of storage and no private generation.",
        "",
        "| Added MW (1041 / 2091) | Original full awards retained | All full / 46 | Gained | Lost | Average LMP | Effective price | Price reduction | Mean bill savings | Cheaper cases |",
        "|---|---:|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in su:
        lines.append(
            f"| {move(r)} | {r['both_full']}/39 | {r['all_full']} | {gain(r)} | {r['after_lmp']:.4f} | {r['after_paid']:.4f} | {r['paid_reduction']:+.4f} | ${r['saving_m']:.2f}M | {r['cheaper']}/{r['both_full']} |"
        )
    lines += [
        "",
        "For each row, the prices and bill savings use only lineups where both the baseline and the transfer served 1,500 MW. Rows that lose a baseline award have a different comparison set. All prices are in $/MWh. Average LMP weights hourly settlement prices by site load and period hours. The effective price uses actual MWh purchased, including storage charging. The bill uses the model’s discounted hours.",
        "",
        f"For the lowest-cost eligible transfer the bill fell in {cheap['cheaper']} of the 39 matched cases. Changes ranged from a ${-cheap['min_saving_m']:.2f}M increase to a ${cheap['max_saving_m']:.2f}M saving. On this layout’s own {cheap['all_full']} full awards, average LMP was ${cheap['own_full_lmp']:.4f}/MWh and effective price was ${cheap['own_full_paid']:.4f}/MWh.",
        "",
        f"One lineup, {high['scenario']}, contributed the largest saving. Removing it from every comparison leaves an average saving of ${omit(cheap):.2f}M on the other 38 originally full awards for {move(cheap)}. The highest savings on those 38 came from {move(robust)} at ${omit(robust):.2f}M. This check shows how sensitive the ordering is to one modeled lineup.",
        "",
        "## Consistency across all 46 scenarios",
        "",
        "| Added MW (1041 / 2091) | Mean award MW | Minimum MW | Overall first | Mean score change ($M) | Price without new rivals |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in su:
        lines.append(
            f"| {move(r)} | {r['overall_mean_mw']:,.2f} | {r['min_mw']:,.2f} | {r['first']}/46 | {r['overall_score_change_m']:+.2f} | {r['alone_paid']:.4f} |"
        )
    lines += [
        "",
        f"The worst allocation for the lowest-cost eligible transfer was {worst['scenario']}, {worst['mw']:,.2f} MW compared with {worst['base_mw']:,.2f} MW originally. First places retain the zero starting lead over the closest rival and the original modeled gaps for the others.",
        "",
        "### Most consistent bill savings",
        "",
        f"Moving {headline(consistent)} lowered the bill in {consistent['cheaper']} of the 39 original full awards. Across all 46 scenarios the mean score increased by ${consistent['overall_score_change_m']:.2f}M. The smallest award was {consistent['min_mw']:,.2f} MW. A higher minimum across the 46 lineups still allows small declines in individual partial awards.",
        "",
        "| Bus | Load MW | Battery MW | Battery MWh |",
        "|---|---:|---:|---:|",
        *[
            f"| {b} | {c} | {p} | {float(p) * 4:,.2f} |"
            for b, c, _, p in team(consistent["x"], consistent["y"])
            if b in {"1041", "2091", "2113"}
        ],
        "",
        "### Original partial awards with the lowest-cost eligible transfer",
        "",
        "| Scenario | Original MW | After MW | Change MW | Remaining cuts by bus (MW) |",
        "|---|---:|---:|---:|---|",
    ]
    for r in saved:
        if not r["base_full"]:
            lines.append(
                f"| {r['scenario']} | {r['base_mw']:,.3f} | {r['mw']:,.3f} | {r['delta_mw']:+,.3f} | {r['cuts'] or 'None'} |"
            )
    lines += [
        "",
        "### Prices paid at each affected bus on the same 39 lineups",
        "",
        "| Layout | 1041 | 2091 | 2113 |",
        "|---|---:|---:|---:|",
        f"| Original | {sitecost(base)} |",
        f"| {move(cheap)} | {sitecost(cheap)} |",
        "",
        "## Search and checks",
        "",
        f"We first screened all 136 combinations of 20 MW increments up to the full 300 MW without new rivals. We then used selected rival lineups to refine the search. A [65-point price screen](screen_totals.csv) held rival awards at their original values across all 39 original full awards. Its strongest candidate with all 39 fixed allocations feasible was {move(best_screen)}. The screen cannot predict final awards. In the {len(su) - 1} completed transfer tests shown here, we recalculated every team’s allocation and the 120-hour joint dispatch for each of the 46 lineups. The results identify the best tested moves. No global optimum or outcome against new rival bids is guaranteed.",
        "",
        "We used the original eight-site 1,505 MW profile with 76 MW at 1041 and 300.1325 MW at 2113. The five other buses remain fixed. For screening a transfer of all 300 MW, the last 0.1325 MW of battery moves to the receiving site with the larger transfer, using 1041 if tied. W3S1 assets stay connected. We excluded the previously designated extra-battery stress case. Input checks, hourly storage and bill checks, and score reconciliation passed for the completed replays. No submission was changed.",
        "",
        "[Full comparison](summary.csv) · [All 46 replays by layout](paired.csv) · [All partial awards](shortfalls.csv) · [Site allocations](tested_layouts.csv) · [No-rival screen](alone.csv)",
        "",
        "### Reproduce from the team repository",
        "",
        "```sh",
        "export PYTHONPATH=analysis/week3:ercot-connection-game/src",
        ".venv/bin/python analysis/week3/w3s2_shift2113.py --screen alone --step 20",
        ".venv/bin/python analysis/week3/w3s2_shift2113_price.py",
        ".venv/bin/python analysis/week3/w3s2_shift2113_price.py --label sensitivity --xs 0 1 3 5 8 10 12 15 18 20 22 25 30 --ys 0 20 30 40 42 --ids "
        + " ".join(str(KEYS[r["scenario"]]) for r in before if r["full"]),
        ".venv/bin/python analysis/week3/w3s2_shift2113.py --coords "
        + " ".join(f"{r['x']},{r['y']}" for r in su if r["x"] + r["y"]),
        ".venv/bin/python analysis/week3/w3s2_shift2113_report.py",
        "```",
    ]
    (DEST / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
