"""Reconcile fixed-layout cases. No allocation or dispatch is run here."""

import json
from itertools import combinations
from statistics import fmean, median

from w3s2_grid import WEIGHT
from w3s2_one import OUT, read
from w3s2_results import ranking, read_case, write_csv
from w3s2_review import verify

RESULT = OUT / "one_results"
COLUMNS = [
    "split_1508",
    "split_1500",
    "prop_1499",
    "prop_1470",
    "prop_1425",
    "local_1495",
    "ceiling_1495",
    "local_1499",
    "local_1470",
]


def resolved(group, k, t, f):
    r, error = read_case(OUT / group, k, t, f)
    if group == "one_grid":
        centered, _ = read_case(OUT / "one_grid_centered", k, t, f)
        if centered is not None:
            if r is not None:
                assert r["options"] == centered["options"]
                assert all(
                    r[field] == centered[field] for field in ("full", "first", "severe")
                )
            r = {**centered, "conditioning": "centered"}
    if not r:
        raise RuntimeError((group, k, f["id"], error))
    assert r["options"]["verify_raw"] and r["hours"] == 120
    assert f["gaps"] == r["gaps"] and f["gaps"][f["nearest"]] == 0
    err, rank = verify(r)
    assert not rank["boundary"]
    assert all(
        abs(a - b) <= 1e-4
        for a, b in zip(
            r["site_awards"],
            [c * x for (_, c, _, _), x in zip(t, r["alphas"][0], strict=True)],
            strict=True,
        )
    )
    return r, err


def summarize(label):
    fields = read(dict(exact="one_exact", grid="one_grid", mixed="cap_eval")[label])
    bids = read("one_bids")
    groups = {k: "one_" + label for k in bids}
    if label == "exact":
        bids.update(read("one_tune"))
        groups.update(dict.fromkeys(read("one_tune"), "one_tune"))
    if label == "mixed":
        bids.update(read("one_discount"))
        groups["local_1470"] = "one_discount"
        groups.update(dict.fromkeys(["split_1500", "split_1508"], "cap_alt"))
    original = read("cap_eval")
    assert len(fields) == dict(exact=14, grid=7, mixed=49)[label]
    for g in set(groups.values()):
        assert json.loads((OUT / g / "fields.json").read_text()) == fields
    for f, z in zip(fields, original[: len(fields)], strict=True):
        assert f["gaps"] == z["gaps"] and f["nearest"] == z["nearest"]
        assert len(f["teams"]) == 9
        for t, u in zip(f["teams"], z["teams"], strict=True):
            assert sum(x[1] for x in t) == 1500
            for (b, c, g, p), old in zip(t, u, strict=True):
                assert [b, c] == old[:2] and g == (0 if label == "grid" else old[2])
                assert (0 <= p <= c - g) if label == "mixed" else p == c
    raw = []
    data = {}
    summary = []
    for k in COLUMNS:
        if k not in bids:
            continue
        t = bids[k]
        assert [x[:3] for x in t] == [x[:3] for x in bids["split_1500"]]
        assert sum(x[1] for x in t) == 1500 and len(t) == 10
        power = round(sum(x[3] for x in t), 6)
        assert abs(power - float(k.split("_")[-1])) < 1e-6
        rs = data[k] = []
        for f in fields:
            r, err = resolved(groups[k], k, t, f)
            rs.append(r)
            raw.append(
                dict(
                    scenario=f["id"],
                    family=f["family"],
                    bid=k,
                    power=power,
                    award=r["award"],
                    cut=1500 - r["award"],
                    full=int(r["full"]),
                    awarded_storage=r["battery"],
                    bill=r["bill"],
                    capex=r["cost"],
                    score=r["score"],
                    rank=r["rank"],
                    first=r["first"],
                    fourth_plus=r["severe"],
                    margin=r["margin"],
                    standalone_win=ranking(r["scores"], [0] * 9)["win"],
                    reconciliation_error=err,
                    conditioning=r.get("conditioning", r.get("retry", "original")),
                    cuts_MW=" ".join(
                        f"{b}={c - a:.6f}"
                        for a, (b, c, _, _) in zip(r["site_awards"], t, strict=True)
                        if c - a > 1e-6
                    ),
                )
            )
        full = [r for r in rs if r["full"]]
        wins = sum(r["first"] for r in rs)
        bad = sum(r["severe"] for r in rs)
        summary.append(
            dict(
                bid=k,
                battery_MW=power,
                ratio=power / 1500,
                requested_energy_MWh=4 * power,
                sites_above_load=sum(x[3] > x[1] for x in t),
                n=len(rs),
                full=len(full),
                at_least_1499=sum(r["award"] >= 1499 for r in rs),
                mean_MW=fmean(r["award"] for r in rs),
                minimum_MW=min(r["award"] for r in rs),
                wins=wins,
                fourth_plus=bad,
                points=wins - 2 * bad,
                standalone_wins=sum(ranking(r["scores"], [0] * 9)["win"] for r in rs),
                mean_score=fmean(r["score"] for r in rs),
                bill_if_full=fmean(r["bill"] for r in full) if full else None,
                price_if_full=fmean(r["bill"] for r in full) / (1500 * sum(WEIGHT))
                if full
                else None,
            )
        )
    pairs = []
    for a, b in combinations(data, 2):
        ab = list(zip(data[a], data[b], strict=True))
        assert all(x["field_sha"] == y["field_sha"] for x, y in ab)
        both = [(x, y) for x, y in ab if x["full"] and y["full"]]
        delta = [x["bill"] - y["bill"] for x, y in both]
        saving = (float(a.split("_")[-1]) - float(b.split("_")[-1])) * 1.4e6
        pairs.append(
            dict(
                reference=a,
                alternative=b,
                n=len(ab),
                full_gained=sum(y["full"] > x["full"] for x, y in ab),
                full_lost=sum(y["full"] < x["full"] for x, y in ab),
                win_gained=sum(y["first"] > x["first"] for x, y in ab),
                win_lost=sum(y["first"] < x["first"] for x, y in ab),
                MW_delta=fmean(y["award"] - x["award"] for x, y in ab),
                mean_score_delta=fmean(y["score"] - x["score"] for x, y in ab),
                both_full=len(both),
                cheaper_on_grid=sum(v > 0 for v in delta),
                grid_saving=fmean(delta) if delta else None,
                median_grid_saving=median(delta) if delta else None,
                storage_saving_if_full=saving,
                combined_saving=fmean(delta) + saving if delta else None,
            )
        )
    for slug, rows in [("cases", raw), ("summary", summary), ("pairs", pairs)]:
        write_csv(RESULT / (label + "_" + slug + ".csv"), rows)
    print(
        label,
        "cases",
        len(raw),
        "max bill reconstruction error",
        max(x["reconciliation_error"] for x in raw),
    )


if __name__ == "__main__":
    RESULT.mkdir(parents=True, exist_ok=True)
    for key in ("exact", "grid", "mixed"):
        summarize(key)
