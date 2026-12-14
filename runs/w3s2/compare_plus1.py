"""Run under the team root with PYTHONPATH=analysis/week3. No optimization here."""

import json
from collections import Counter
from statistics import fmean, median
from w3s2_results import OUT, variants, ranking, write_csv, read_case
from w3s2_review import verify

A, B = "lp_trim_1520", "plus1_1508"


def load(group, key):
    return json.loads((OUT / group / (key + ".json")).read_text())


def paired(base, alt, complete=True):
    fs = load(base, "fields")
    assert fs == load(alt, "fields")
    a, b = load(base, "bids")[A], load(alt, "bids")[B]
    assert b == [[bus, c, g, c + 1] for bus, c, g, _ in a]
    assert sum(x[3] for x in b) == 1508
    assert abs(sum(x[3] for x in a) - 1520) < 1e-7
    rows = []
    site_rows = []
    ss = {}
    errors = []
    for f in fs:
        u, status0 = read_case(OUT / base, A, a, f)
        v, status1 = read_case(OUT / alt, B, b, f)
        if u is None or v is None:
            errors.append((f["id"], status0, status1))
            continue
        assert u["options"] == v["options"] and u["field_sha"] == v["field_sha"]
        verify(u)
        verify(v)
        for assumption, gaps in variants(f):
            data = ss.setdefault(assumption, [0] * 6)
            for index, r in enumerate((u, v)):
                h = ranking(r["scores"], gaps)
                data[index * 3] += h["win"]
                data[index * 3 + 1] += h["severe"]
                data[index * 3 + 2] += h["win"] - 2 * h["severe"]
        row = dict(scenario=f["id"], family=f["family"])
        for t, r in [("1520", u), ("1508", v)]:
            row.update(
                {
                    k + "_" + t: r[k]
                    for k in (
                        "award",
                        "full",
                        "rank",
                        "first",
                        "severe",
                        "score",
                        "margin",
                        "battery",
                        "cost",
                        "bill",
                    )
                }
            )
            row["points_" + t] = r["first"] - 2 * r["severe"]
        row.update(
            {
                k + "_change": row[k + "_1508"] - row[k + "_1520"]
                for k in ("award", "rank", "first", "score", "bill", "cost", "margin", "points")
            }
        )
        row["same_sites"] = max(abs(x - y) for x, y in zip(u["site_awards"], v["site_awards"])) < 1e-5
        rows.append(row)
        for site, proposed, x, y in zip(a, b, u["site_awards"], v["site_awards"], strict=True):
            site_rows.append(
                dict(
                    scenario=f["id"],
                    bus=site[0],
                    connection=site[1],
                    old_power=site[3],
                    plus_one_power=proposed[3],
                    old_award=x,
                    plus_one_award=y,
                    change=y - x,
                )
            )
    print(alt, len(rows), "paired, unresolved", len(errors))
    if complete:
        assert not errors, errors
    if not rows:
        return
    if complete:
        write_csv(OUT / alt / "paired.csv", rows)
        write_csv(OUT / alt / "paired_sites.csv", site_rows)
        write_csv(
            OUT / alt / "paired_standings.csv",
            [
                dict(
                    assumption=k,
                    wins_1520=a,
                    severe_1520=b,
                    points_1520=c,
                    wins_1508=d,
                    severe_1508=e,
                    points_1508=f,
                )
                for k, (a, b, c, d, e, f) in ss.items()
            ],
        )
    for t in ["1520", "1508"]:
        print(
            t,
            Counter(r["rank_" + t] for r in rows),
            {k: sum(r[k + "_" + t] for r in rows) for k in ("first", "full", "severe", "points")},
            "mean award",
            round(fmean(r["award_" + t] for r in rows), 3),
            "worst",
            round(min(r["award_" + t] for r in rows), 3),
            "mean score",
            round(fmean(r["score_" + t] for r in rows) / 1e6, 3),
        )
    ff = [r for r in rows if r["full_1508"] and r["full_1520"]]
    print(
        "same award",
        sum(abs(x["award_change"]) < 1e-5 for x in rows),
        "same sites",
        sum(x["same_sites"] for x in rows),
        "same rank",
        sum(r["rank_change"] == 0 for r in rows),
        "win change",
        Counter(r["first_change"] for r in rows),
    )
    print(
        "full pairs",
        len(ff),
        "mean/median change $M",
        round(fmean(r["score_change"] for r in ff) / 1e6, 3) if ff else None,
        round(median(r["score_change"] for r in ff) / 1e6, 3) if ff else None,
        "mean bill delta $M",
        round(fmean(r["bill_change"] for r in ff) / 1e6, 4) if ff else None,
        "score higher",
        sum(r["score_change"] > 0 for r in ff),
    )
    print(
        "rank changes",
        [
            (
                x["scenario"],
                x["rank_1520"],
                x["rank_1508"],
                round(x["award_1520"], 2),
                round(x["award_1508"], 2),
            )
            for x in rows
            if x["rank_change"]
        ],
    )
    print("site award changes", Counter(r["bus"] for r in site_rows if abs(r["change"]) > 1e-5))
    print("round only", ss["w3s2_only"])
    print("full transitions", Counter((int(r["full_1520"]), int(r["full_1508"])) for r in rows))
    return rows


if __name__ == "__main__":
    paired("holdout", "plus1")
    paired("plus1_dev", "plus1_dev")
    paired("stress", "plus1_stress")
