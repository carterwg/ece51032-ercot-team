"""Verify and compare complete 47-scenario W3S2 battery trials. No reallocation here."""

import json
from argparse import ArgumentParser
from decimal import Decimal
from math import fsum
from statistics import fmean

from ercot_game.csv_validator import validate_csv_submission
from w3s2_design import export
from w3s2_grid import NATIVE
from w3s2_live_report import FUEL, PACK, RULE, VALUE, get
from w3s2_results import ranking, read_case, write_csv
from w3s2_review import verify
from w3s2_trim import FS, OUT, description, plan


def assess(n, f):
    if n == "U100":
        r = get(f, "buffer_1509")
    else:
        r, status = read_case(OUT, n, plan(n), f)
        assert status == "ok", (f["id"], n, status)
    assert r["team"] == plan(n) and r["gaps"] == f["gaps"]
    error, rank = verify(r)
    rr = ranking(r["scores"], [0] * 9)
    for t, a, b, score in zip(
        [r["team"]] + f["teams"], r["alphas"], r["bills"], r["scores"], strict=True
    ):
        load, g, p = [
            fsum(s[k] * u for s, u in zip(t, a, strict=True)) for k in (1, 2, 3)
        ]
        assert (
            abs(
                load * VALUE
                - p * PACK
                - g * (FUEL + RULE.generator_capital_cost_per_mw)
                - b
                - score
            )
            < 0.01
        )
    return dict(
        strategy=description(n),
        scenario=f["id"],
        family=f["family"],
        request=sum(Decimal(str(s[3])) for s in r["team"]),
        name=n,
        served=r["award"],
        full=int(r["full"]),
        storage=r["battery"],
        win=rank["win"],
        rank=rank["rank_best"],
        severe=rank["severe"],
        margin_m=rank["margin"] / 1e6,
        round_win=rr["win"],
        round_rank=rr["rank_best"],
        round_margin_m=rr["margin"] / 1e6,
        score_m=r["score"] / 1e6,
        bill_m=r["bill"] / 1e6,
        bill_error=error,
        max_violation=r["max_viol"],
        tie_gap=r["tie_gap"],
        **{
            f"award_{s[0]}": v for s, v in zip(r["team"], r["site_awards"], strict=True)
        },
    )


def compare(result, base):
    out = []
    for n, rows in result.items():
        for scope, slice_ in (
            ("all", slice(None)),
            ("capped", slice(46)),
            ("new", slice(42, None)),
        ):
            ab = list(zip(rows[slice_], base[slice_], strict=True))

            def total(k, ab=ab):
                return sum(x[k] for x, y in ab)

            def losses(k, ab=ab):
                return " ".join(x["scenario"] for x, y in ab if x[k] < y[k])

            def gains(k, ab=ab):
                return " ".join(x["scenario"] for x, y in ab if x[k] > y[k])

            both = [x for x, y in ab if x["full"] and y["full"]]
            out.append(
                {
                    "scope": scope,
                    "strategy": description(n),
                    "battery": rows[0]["request"],
                    "n": len(ab),
                    "wins": total("win"),
                    "round_wins": total("round_win"),
                    "full": total("full"),
                    "severe": total("severe"),
                    "min_mw": min(x["served"] for x, y in ab),
                    "mean_mw": fmean(x["served"] for x, y in ab),
                    "max_worse_mw": max(
                        [0] + [y["served"] - x["served"] for x, y in ab]
                    ),
                    "mean_score_change_m": fmean(x["delta_score_m"] for x, y in ab),
                    "score_improved": sum(x["delta_score_m"] > 0 for x, y in ab),
                    "worst_score_change_m": min(x["delta_score_m"] for x, y in ab),
                    "common_full": len(both),
                    "full_bill_change_m": fmean(x["delta_bill_m"] for x in both)
                    if both
                    else None,
                    "full_score_change_m": fmean(x["delta_score_m"] for x in both)
                    if both
                    else None,
                    "lost_wins": losses("win"),
                    "extra_wins": gains("win"),
                    "lost_round_wins": losses("round_win"),
                    "extra_round_wins": gains("round_win"),
                    "lost_full": losses("full"),
                    "new_full": gains("full"),
                    "wins_minus_two_severe": total("win") - 2 * total("severe"),
                    "bid": n,
                }
            )
    return out


def run(names, picks):
    result = {}
    for n in ["U100", *names]:
        rows = [assess(n, f) for f in FS]
        result[n] = rows
        for x, y in zip(rows, result["U100"], strict=True):
            assert x["scenario"] == y["scenario"]
            for k in ("served", "score_m", "bill_m", "win", "round_win", "full"):
                x["delta_" + k] = x[k] - y[k]
    summary = compare(result, result["U100"])
    flat = [x for rows in result.values() for x in rows]
    write_csv(OUT / "cases.csv", flat)
    write_csv(OUT / "summary.csv", summary)
    write_csv(
        OUT / "changes.csv",
        [
            x
            for x in flat
            if x["delta_full"]
            or x["delta_win"]
            or x["delta_round_win"]
            or abs(x["delta_served"]) > 0.001
        ],
    )
    write_csv(
        OUT / "power.csv",
        [
            dict(
                strategy=description(n),
                battery=result[n][0]["request"],
                **{s[0]: s[3] for s in plan(n)},
                bid=n,
            )
            for n in result
        ],
    )
    # Keep exploratory trials separate. Never use incomplete trials in the summary.
    pilots = []
    fields = {f["id"]: f for f in FS}
    for path in sorted(OUT.glob("*__*.json")):
        n, field = path.stem.split("__")
        if n not in result and field in fields:
            pilots.append(assess(n, fields[field]))
    write_csv(OUT / "pilots.csv", pilots)
    print(
        len(flat),
        "verified 120-hour records, largest bill error in dollars",
        max(x["bill_error"] for x in flat),
    )
    for d in summary:
        if d["scope"] == "all":
            print(
                d["bid"],
                d["battery"],
                d["wins"],
                d["round_wins"],
                d["full"],
                round(d["min_mw"], 4),
                round(d["max_worse_mw"], 5),
                round(d["mean_score_change_m"], 3),
                "Lost",
                d["lost_wins"],
                d["lost_round_wins"],
                "Gained",
                d["extra_wins"],
                d["extra_round_wins"],
            )
    for pick in picks:
        assert pick in result
        choice = "trim_" + str(result[pick][0]["request"].normalize()).replace(".", "p")
        if "_" not in pick:
            choice += "_uniform"
        export({choice: plan(pick)})
        path = OUT.parent / "choices" / choice / "team07_week3_sub2.csv"
        check = validate_csv_submission(
            path, artifact_dir=NATIVE, horizon=120, max_team_connection_capacity_mw=1500
        )
        assert check.valid and check.site_count == 9
        path.with_suffix(".csv.check.json").write_text(
            json.dumps(check.as_json(), indent=2)
        )
        print(path)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("names", nargs="+")
    cli.add_argument("--pick", nargs="+", default=[])
    args = cli.parse_args()
    run(args.names, args.pick)
