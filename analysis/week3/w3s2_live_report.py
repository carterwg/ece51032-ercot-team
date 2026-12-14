"""Audit the joint dispatch results and assemble comparable W3S2 field sets."""

import csv
import json
from math import fsum
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

from ercot_game.batch_evaluation import load_scoring_rules
from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS, TEAM_GENERATOR_COST_CURVE
from ercot_game.csv_validator import validate_csv_submission
from w3s2_live import LIVE, NAMES, NATIVE, fields, plans, portfolio
from w3s2_live_sensitivity import controls, grid_cases
from w3s2_rebalance import DEST, reference
from w3s2_results import ranking, read_case, write_csv
from w3s2_review import verify
from w3s2_validate import RULES

BIDS = {**plans(), **controls()}
COMMON = ["split_1495", "buffer_1509", "protected_1515"]
RULE = load_scoring_rules(RULES)
HOURS = [RULE.weight_for(h) for h in range(120)]
FUEL = fsum(x * y for x, y in TEAM_GENERATOR_COST_CURVE) * fsum(HOURS)
PACK = RULE.storage_capital_cost_per_mw + 4 * RULE.storage_capital_cost_per_mwh
VALUE = (
    fsum(x * y for x, y in zip(HOURS, RULE.it_value_per_mwh, strict=True))
    - RULE.site_cost_per_mw
)


def validate_inputs(fs):
    checks = []
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "model.csv"

        def check(name, t, mock):
            with p.open("w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(CANONICAL_CSV_COLUMNS)
                for i, (b, c, g, z) in enumerate(t):
                    w.writerow([mock, f"live-{mock}-{i + 1}", b, c, g, z, 4 * z])
            report = validate_csv_submission(
                p,
                artifact_dir=NATIVE,
                horizon=120,
                max_team_connection_capacity_mw=1500,
            )
            assert report.valid and report.site_count == len(t), (name, report)
            assert sum(s[1] for s in t) == 1500
            checks.append({"name": name, "sites": len(t), "valid": report.valid})

        for k, t in BIDS.items():
            check(k, t, "team07")
        for f in fs:
            for j, t in enumerate(f["teams"], 1):
                check(f["id"] + f"-R{j}", t, f"rival{j}")
    write_csv(LIVE / "input_checks.csv", checks)


def get(f, n):
    folder = LIVE
    stored = n
    if f["id"].startswith("holdout"):
        kind = "mixed" if int(f["id"][-3:]) >= 196 else "development"
        if n == "split_1495":
            folder = DEST / kind
            stored = "pair2"
        elif n == "protected_1515":
            if kind == "development":
                folder = DEST / kind
                stored = "protected"
            else:
                folder = LIVE / "protected14"
        else:
            folder = LIVE / "earlier"
    elif f["id"].startswith("vary"):
        folder = LIVE / ("extra_check" if n == "buffer_1509" else "sensitivity")
    elif n.startswith("buffer"):
        folder = LIVE / "controls"
    r, status = read_case(folder, stored, BIDS[n], f)
    assert status == "ok", (f["id"], n, status)
    if folder.name == "protected14":
        prev = reference("mixed", f)
        assert abs(r["award"] - prev["award"]) < 0.01 and prev["win"] == r["first"]
    return r


def audit(f, n, group):
    r = get(f, n)
    err, cum = verify(r)
    single = ranking(r["scores"], [0] * 9)
    totals = []
    field = []
    sites = []
    alphas = r["alphas"]
    assert len(alphas) == len(r["awards"]) == len(r["scores"]) == 10
    for j, (team, aa) in enumerate(zip([BIDS[n]] + f["teams"], alphas, strict=True)):
        assert len(team) == len(aa) and all(0 <= a <= 1 for a in aa)
        tag = f"R{j}" if j else "Team 07"
        award, gen, storage = [
            fsum(site[k] * a for site, a in zip(team, aa, strict=True))
            for k in [1, 2, 3]
        ]
        total = (
            award * VALUE
            - storage * PACK
            - gen * (FUEL + RULE.generator_capital_cost_per_mw)
            - r["bills"][j]
        )
        assert abs(award - r["awards"][j]) < 1e-5 and abs(total - r["scores"][j]) < 0.01
        totals.append(total)
        field.append(
            {
                "scenario": f["id"],
                "plan": n,
                "team": tag,
                "profile": NAMES[j - 1] if j else n,
                "sites": len(team),
                "battery_mw": sum(x[3] for x in team),
                "awarded_mw": award,
                "battery_awarded_mw": storage,
                "generator_mw": gen,
                "bill_m": r["bills"][j] / 1e6,
                "score_m": total / 1e6,
                "assumed_gap_m": f["gaps"][j - 1] / 1e6 if j else 0,
            }
        )
        for i, ((b, c, g, p), a) in enumerate(zip(team, aa, strict=True)):
            sites.append(
                {
                    "scenario": f["id"],
                    "plan": n,
                    "team": tag,
                    "bus": b,
                    "requested_mw": c,
                    "battery_mw": p,
                    "generator_mw": g,
                    "awarded_mw": a * c,
                    "battery_awarded_mw": a * p,
                    "grid_bill_m": r["site_bills"][i] / 1e6 if not j else None,
                }
            )
    assert abs(sum(r["awards"]) - r["class_award"]) < 1e-5
    for key, values in [
        ("round_rank", totals),
        (
            "cumulative_rank",
            [x - g for x, g in zip(totals, [0] + f["gaps"], strict=True)],
        ),
    ]:
        for j, v in enumerate(values):
            field[j][key] = 1 + sum(x > v + 0.01 for x in values)
    assert (
        field[0]["round_rank"] == single["rank_best"]
        and field[0]["cumulative_rank"] == cum["rank_best"]
    )
    result = dict(
        group=group,
        scenario=f["id"],
        plan=n,
        battery_mw=field[0]["battery_mw"],
        awarded_mw=r["award"],
        full=int(r["full"]),
        bill_m=r["bill"] / 1e6,
        score_m=r["score"] / 1e6,
        round_rank=single["rank_best"],
        round_win=single["win"],
        round_margin_m=single["margin"] / 1e6,
        round_best_rival=f"R{single['leader_rival']}",
        cumulative_rank=cum["rank_best"],
        cumulative_win=cum["win"],
        cumulative_margin_m=cum["margin"] / 1e6,
        severe=cum["severe"],
        r7_battery_mw=field[7]["battery_mw"],
        r8_battery_mw=field[8]["battery_mw"],
        r8_award_mw=field[8]["awarded_mw"],
        class_mw=r["class_award"],
        bill_error_usd=err,
        max_violation=r["max_viol"],
        tie_gap=r["tie_gap"],
        **{f"bus_{x['bus']}": x["awarded_mw"] for x in sites if x["team"] == "Team 07"},
    )
    return result, field, sites


def main():
    sets = portfolio()
    live = fields()
    variations = grid_cases()
    validate_inputs(live + variations)
    assert len(sets["all"]) == len({f["id"] for f in sets["all"]}) == 47
    assert all(
        p <= l - g for f in sets["capped"] for t in f["teams"] for b, l, g, p in t
    )
    for k in ["all", "capped"]:
        (LIVE / f"{k}_fields.json").write_text(json.dumps(sets[k], indent=1))
    cases, teams, sites = [], [], []
    for group, fs, names in [
        ("primary", live, BIDS),
        ("sensitivity", variations, COMMON),
        ("prior", sets["earlier"], COMMON),
    ]:
        for f in fs:
            for n in names:
                r, t, s = audit(f, n, group)
                cases.append(r)
                if group != "prior":
                    teams += t
                    sites += s
    write_csv(LIVE / "scenarios.csv", [r for r in cases if r["group"] == "primary"])
    write_csv(LIVE / "scorecard.csv", cases)
    write_csv(LIVE / "teams.csv", teams)
    write_csv(LIVE / "sites.csv", sites)
    sensitivity = [
        r
        for r in cases
        if r["plan"] in COMMON
        and (
            r["group"] == "sensitivity" or r["scenario"] in [f["id"] for f in live[3:]]
        )
    ]
    assert len(sensitivity) == 27
    write_csv(
        LIVE / "battery_grid.csv",
        sorted(
            sensitivity,
            key=lambda r: (r["plan"], r["r7_battery_mw"], r["r8_battery_mw"]),
        ),
    )
    summary = []
    for panel, fs in {
        **sets,
        "capped_live": live[:4],
        "stress": live[4:],
        "battery_grid": live[3:] + variations,
    }.items():
        for n in BIDS:
            rr = [
                r
                for r in cases
                if r["plan"] == n and r["scenario"] in {f["id"] for f in fs}
            ]
            if len(rr) != len(fs):
                assert n not in COMMON
                continue
            summary.append(
                {
                    "panel": panel,
                    "plan": n,
                    "n": len(rr),
                    "cumulative_wins": sum(r["cumulative_win"] for r in rr),
                    "round_wins": sum(r["round_win"] for r in rr),
                    "full": sum(r["full"] for r in rr),
                    "severe": sum(r["severe"] for r in rr),
                    "min_mw": min(r["awarded_mw"] for r in rr),
                    "mean_mw": fmean(r["awarded_mw"] for r in rr),
                    "mean_score_m": fmean(r["score_m"] for r in rr),
                    "mean_bill_m": fmean(r["bill_m"] for r in rr),
                }
            )
    write_csv(LIVE / "summary.csv", summary)
    print(
        len(cases),
        "dispatch records verified",
        max(r["bill_error_usd"] for r in cases),
        "max bill error USD",
    )


if __name__ == "__main__":
    main()
