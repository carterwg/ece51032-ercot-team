"""Reconcile the matched W3S2 site selection studies."""

from itertools import combinations
from statistics import fmean

from w3s2_diversify import AREAS, D, S, on_file, read, write
from w3s2_review import WEIGHT, read_case, verify


def evaluate(groups, panel):
    dataset = {}
    for group in groups:
        d = D / group
        fs = on_file(group + "/fields")
        assert fs == on_file(panel)
        for name, team in on_file(group + "/bids").items():
            assert len({r[0] for r in team}) == len(team)
            assert sum(r[1] for r in team) == 1500
            assert (
                abs(sum(x[3] for x in team) - (1495 if name.endswith("1495") else 1508))
                < 0.00001
            )
            assert name not in dataset
            dataset[name] = {}
            for f in fs:
                assert min(f["gaps"]) == 0
                assert all(
                    (p == c if panel == "equal" else 0 <= p <= c - g)
                    for t in f["teams"]
                    for _, c, g, p in t
                )
                r, stat = read_case(d, name, team, f)
                if not r:
                    raise RuntimeError((d, name, f["id"], stat))
                err, rank = verify(r)
                assert not rank["boundary"]
                r["error_usd"] = round(err, 5)
                dataset[name][f["id"]] = r
    return dataset


def summary(label, dataset):
    stats, cases, sites, pairs = [], [], [], []
    for k, rows in dataset.items():
        rr = list(rows.values())
        assert all(x["team"] == rr[0]["team"] for x in rr)
        full = [x for x in rr if x["full"]]
        win = sum(x["first"] for x in rr)
        severe = sum(x["severe"] for x in rr)
        stats.append(
            {
                "layout": k,
                "n": len(rr),
                "first": win,
                "severe": severe,
                "points": win - 2 * severe,
                "full": len(full),
                "within_1mw": sum(x["award"] >= 1499 for x in rr),
                "mean_award": round(fmean(x["award"] for x in rr), 3),
                "min_award": round(min(x["award"] for x in rr), 3),
                "all_start_tied_wins": sum(
                    x["score"] > max(x["scores"][1:]) + 0.01 for x in rr
                ),
                "mean_score_m": round(fmean(x["score"] for x in rr) / 1e6, 4),
                "full_bill_m": round(fmean(x["bill"] for x in full) / 1e6, 4)
                if full
                else "",
            }
        )
        for x in rr:
            cuts = [
                (b[0], round(b[1] - a, 4))
                for b, a in zip(x["team"], x["site_awards"])
                if a < b[1] - 1e-6
            ]
            cases.append(
                {
                    "layout": k,
                    "case": x["field"],
                    "family": x["family"],
                    "rank": x["rank"],
                    "full": int(x["full"]),
                    "award": x["award"],
                    "bill": x["bill"],
                    "score": x["score"],
                    "margin": x["margin"],
                    "discrepancy_usd": x["error_usd"],
                    "cuts": " ".join(f"{b} ({v})" for b, v in cuts),
                }
            )
        for j, (b, c, g, p) in enumerate(rr[0]["team"]):
            sites.append(
                {
                    "layout": k,
                    "bus": b,
                    "area": AREAS[b[0]],
                    "load": c,
                    "power": p,
                    "energy": round(4 * p, 6),
                    "cuts": sum(x["site_awards"][j] < c - 0.00001 for x in rr),
                    "lost_mw_sum": round(sum(c - x["site_awards"][j] for x in rr), 4),
                    "full_effective_price": round(
                        fmean(x["site_bills"][j] for x in full) / c / WEIGHT.sum(), 4
                    )
                    if full
                    else "",
                }
            )
    for a, b in combinations(dataset, 2):
        left, right = dataset[a], dataset[b]
        assert left.keys() == right.keys()
        assert all(left[i]["field_sha"] == right[i]["field_sha"] for i in left)
        both = [i for i in left if left[i]["full"] and right[i]["full"]]
        pairs.append(
            {
                "reference": a,
                "alternative": b,
                "common_full": len(both),
                "alternative_bill_lower": sum(
                    left[i]["bill"] > right[i]["bill"] for i in both
                ),
                "mean_saving_m": round(
                    fmean(left[i]["bill"] - right[i]["bill"] for i in both) / 1e6, 5
                )
                if both
                else "",
                "score_gain_m": round(
                    fmean(right[i]["score"] - left[i]["score"] for i in left) / 1e6, 5
                ),
                "first_gained": sum(right[i]["first"] > left[i]["first"] for i in left),
                "first_lost": sum(right[i]["first"] < left[i]["first"] for i in left),
            }
        )
    for f, data in [
        ("summary", stats),
        ("sites", sites),
        ("cases", cases),
        ("pairs", pairs),
    ]:
        if data:
            write(D / f"{label}_{f}.csv", data)
    print(
        label,
        len(cases),
        "maximum reconciliation difference",
        max(x["discrepancy_usd"] for x in cases),
    )


def overlap():
    sel = {**on_file("initial"), **on_file("single_screens")}
    pools = {s: [b[0] for b in sel[s]] for s in ["areas", "electrical", "economic"]}
    price = {r["bus"]: r for r in read(D / "economic/pricing.csv")}
    h = {r["bus"]: r for r in read(D / "geography.csv")}
    other = {
        b: r["bus"]
        for r in read(D / "economic/shortlist.csv")[:10]
        for b in r["similar_profiles"].split()
    }
    signed = {r["bus"]: r for r in read(S / "signed.csv")}

    def rank(b, s):
        return pools[s].index(b) + 1 if b in pools[s] else ""

    output = []
    for b in sorted(
        set().union(
            *pools.values(),
            *[{x[0] for x in bid} for bid in on_file("blended").values()],
            {p[0] for p in sel["local_1495"]},
        )
    ):
        output.append(
            dict(
                bus=b,
                area=h[b]["area"],
                **{s: rank(b, s) for s in pools},
                primary_hits=sum(b in pools[s] for s in ["economic", "electrical"]),
                geography_rank_in_area=h[b]["area_rank"],
                peak=h[b]["headroom_mw"],
                similar_to_economic_pick=other.get(b, ""),
                lmp150=price.get(b, {}).get("lmp_150", ""),
                lmp250=price.get(b, {}).get("lmp_250", ""),
                b02355_lower_mw_150=round(1.5 * float(signed[b]["b02355:lower"]), 4),
            )
        )
    output.sort(key=lambda r: (-r["primary_hits"], not r["areas"], r["bus"]))
    write(D / "overlap.csv", output)


def combine(a, b, subset=None):
    names = list(subset) if subset else [k for k in a if k in b]
    assert names
    result = {}
    for k in names:
        assert a[k].keys().isdisjoint(b[k].keys())
        result[k] = {**a[k], **b[k]}
    return result


def run(level="equal"):
    overlap()
    first = evaluate(["ref", "screen", "mix"], "panel")
    summary("panel", first)
    if level == "panel":
        return
    second = evaluate(["control", "extend"], "check")
    summary("check", second)
    combined = combine(first, second)
    summary("comparison", combined)
    if level == "comparison":
        return
    repair = evaluate(["repair"], "both")
    combined.update(repair)
    summary("development", combined)
    if level == "development":
        return
    fresh = evaluate(["fresh_run"], "fresh")
    summary("fresh", fresh)
    summary("pooled", combine(combined, fresh))
    if level == "fresh":
        return
    stress = evaluate(["equal_run"], "equal")
    summary("equal", stress)
    direct = combine(
        evaluate(["direct"], "shocks"), evaluate(["direct_more"], "shocks_more")
    )
    summary("target", direct)
    for label, ds in [("development", combined), ("fresh", fresh), ("equal", stress)]:
        print(label, [(n, len(rows)) for n, rows in ds.items()])


if __name__ == "__main__":
    import sys

    run(*sys.argv[1:])
