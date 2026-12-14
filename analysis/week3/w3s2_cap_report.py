"""Paired assessment of fresh W3S2 scenarios with rival storage capped at load.

Run from the team root after finishing the scenarios in w3s2_capped.py.
The stress set is reported separately. No allocation or dispatch is rerun.
"""

import json
from itertools import combinations
from statistics import fmean

from w3s2_grid import OUT, WEIGHT
from w3s2_results import ranking, read_case, variants, write_csv
from w3s2_review import verify

BASELINE = "lp_trim_1520"
TARGET = OUT / "cap_results"


def load(path):
    return json.loads(path.read_text())


def summarize(groups, scenario_name, prefix):
    TARGET.mkdir(exist_ok=True)
    scenarios = load(OUT / (scenario_name + ".json"))
    scenarios_by_id = {f["id"]: f for f in scenarios}
    names = load(OUT / ("cap_refine.json" if prefix == "refine" else "cap_all.json"))
    if prefix == "main":
        names.update(load(OUT / "cap_revisit.json"))
    group_for = {}
    for group in groups:
        folder = OUT / group
        assert load(folder / "fields.json") == scenarios
        for name, team in load(folder / "bids.json").items():
            assert name not in group_for and team == names[name]
            group_for[name] = group
    assert set(group_for) == set(names)
    cases = {name: {} for name in names}
    raw = []
    unresolved = []
    for f in scenarios:
        assert len(f["teams"]) == 9
        if prefix != "stress":
            assert all(p <= c - g for t in f["teams"] for _, c, g, p in t)
        for name, team in names.items():
            r, status = read_case(OUT / group_for[name], name, team, f)
            if not r:
                unresolved.append([name, f["id"], status])
                continue
            assert (
                not r["options"]["screen"]
                and r["options"]["verify_raw"]
                and r["hours"] == 120
            )
            err, rank = verify(r)
            assert rank["margin"] == r["margin"]
            assert not rank["boundary"]
            cases[name][f["id"]] = r
            raw.append(
                dict(
                    bid=name,
                    scenario=f["id"],
                    followup=int(group_for[name] == "cap_revisit"),
                    forced_gap_when_cut=r.get("forced_gap"),
                    family=f["family"],
                    rank=r["rank"],
                    win=r["first"],
                    tied_first=rank["tied_first"],
                    fourth_plus=r["severe"],
                    full=int(r["full"]),
                    award=r["award"],
                    cut=1500 - r["award"],
                    ten_year_score=r["score"],
                    margin=r["margin"],
                    grid_bill=r["bill"],
                    battery_cost=r["cost"],
                    awarded_battery=r["battery"],
                    reconciliation_error=err,
                    sites_cut=" ".join(
                        str(s[0])
                        for x, s in zip(r["site_awards"], team, strict=True)
                        if x < s[1] - 1e-6
                    ),
                )
            )
    print(prefix, "completed", len(raw), "unresolved", len(unresolved), unresolved[:10])
    if unresolved:
        raise ValueError("Resolve or account for missing cases before reporting")
    write_csv(TARGET / (prefix + "_cases.csv"), raw)
    summary = []
    groupsum = []
    test = []
    bybus = []
    for name, team in names.items():
        rs = list(cases[name].values())
        ff = [r for r in rs if r["full"]]

        def describe(rs):
            ff = [r for r in rs if r["full"]]
            win = sum(r["first"] for r in rs)
            severe = sum(r["severe"] for r in rs)
            return dict(
                bid=name,
                n=len(rs),
                followup=int(group_for[name] == "cap_revisit"),
                sites=len(team),
                requested_battery=sum(t[3] for t in team),
                wins=win,
                fourth_plus=severe,
                points=win - 2 * severe,
                full=len(ff),
                within_one_mw=sum(r["award"] >= 1499 for r in rs),
                mean_award=fmean(r["award"] for r in rs),
                min_award=min(r["award"] for r in rs),
                mean_score=fmean(r["score"] for r in rs),
                full_bill=fmean(r["bill"] for r in ff) if ff else None,
                full_price=fmean(r["bill"] for r in ff) / (1500 * sum(WEIGHT))
                if ff
                else None,
                full_cost=fmean(r["bill"] + r["cost"] for r in ff) if ff else None,
            )

        summary.append(describe(rs))
        for family in sorted({r["family"] for r in rs}):
            groupsum.append(
                dict(
                    family=family, **describe([r for r in rs if r["family"] == family])
                )
            )
        for i, (b, c, g, p) in enumerate(team):
            bybus.append(
                dict(
                    bid=name,
                    bus=b,
                    load=c,
                    power=p,
                    energy=p * 4,
                    full_price=fmean(r["site_bills"][i] for r in ff) / (sum(WEIGHT) * c)
                    if ff
                    else None,
                    full_bill=fmean(r["site_bills"][i] for r in ff) if ff else None,
                    cases_cut=sum(r["site_awards"][i] < c - 1e-6 for r in rs),
                    cut_sum=sum(c - r["site_awards"][i] for r in rs),
                )
            )
        for key in dict(variants(scenarios[0])):
            ranks = [
                ranking(r["scores"], dict(variants(scenarios_by_id[r["field"]]))[key])
                for r in rs
            ]
            wins = sum(h["win"] for h in ranks)
            severe = sum(h["severe"] for h in ranks)
            test.append(
                dict(
                    bid=name,
                    assumption=key,
                    wins=wins,
                    severe=severe,
                    points=wins - 2 * severe,
                )
            )
    pairs = []
    for a, b in combinations(names, 2):
        ab = [(x, cases[b][i]) for i, x in cases[a].items()]
        both = [(x, y) for x, y in ab if x["full"] and y["full"]]
        pairs.append(
            dict(
                reference=a,
                alternative=b,
                both_full=len(both),
                wins_gained=sum(y["first"] > x["first"] for x, y in ab),
                wins_lost=sum(y["first"] < x["first"] for x, y in ab),
                awards_gained=sum(y["full"] > x["full"] for x, y in ab),
                awards_lost=sum(y["full"] < x["full"] for x, y in ab),
                mean_grid_saving=fmean(x["bill"] - y["bill"] for x, y in both)
                if both
                else None,
                mean_reference_bill=fmean(x["bill"] for x, y in both) if both else None,
                mean_alternative_bill=fmean(y["bill"] for x, y in both)
                if both
                else None,
                cheaper_grid=sum(y["bill"] < x["bill"] for x, y in both),
                mean_capital_saving=fmean(x["cost"] - y["cost"] for x, y in both)
                if both
                else None,
                mean_score_gain=fmean(y["score"] - x["score"] for x, y in both)
                if both
                else None,
            )
        )
    for key, rows in [
        ("summary", summary),
        ("paired", pairs),
        ("families", groupsum),
        ("buses", bybus),
        ("standings", test),
    ]:
        write_csv(TARGET / (prefix + "_" + key + ".csv"), rows)


if __name__ == "__main__":
    summarize(["cap_base", "cap_alt", "cap_more", "cap_revisit"], "cap_eval", "main")
    summarize(["cap_shock"], "cap_stress", "stress")
    summarize(["cap_refine"], "cap_fresh", "refine")
