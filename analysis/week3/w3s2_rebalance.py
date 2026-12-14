"""Rebalance the nine sites with 1041 fixed at 76 MW. No submission changes."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from time import monotonic
from unittest.mock import patch

import w3s2_campaign as c
from w3s2_farwest import BASE, FRESH, D, make_teams
from w3s2_farwest import OUT as FAR
from w3s2_one_centered import centered
from w3s2_review import verify

DEST = c.OUT / "rebalance"
REF = deepcopy(BASE)
REF[7][3] = 76
DONORS = [b for b, *_ in REF if b != "1041"]
assert sum(p for b, l, g, p in REF) == 1515.25


def reduced(cuts):
    t = deepcopy(REF)
    assert set(cuts) <= set(DONORS)
    for r in t:
        r[3] = round(r[3] - cuts.get(r[0], 0), 6)
    assert all(0 < q[3] <= r[3] for q, r in zip(t, REF, strict=True))
    assert abs(sum(x[3] for x in t) - 1495) < 1e-6 and t[7][3] == 76
    return t


def candidates():
    x = {"protected": REF}
    for bus in DONORS:
        x["cut" + bus] = reduced({bus: 20.25})
    x["even"] = reduced({b: 2.53125 for b in DONORS})
    frac = {b: round(20.25 * l / 1425, 6) for b, l, g, p in REF if b != "1041"}
    frac["2091"] += 20.25 - sum(frac.values())
    x["proportional"] = reduced(frac)
    for slack in (0.01, 0.1, 0.25, 0.5, 0.75):
        for bus in DONORS:
            other = {
                b: round(p - l - slack, 6)
                for b, l, g, p in REF
                if b not in {bus, "1041"}
            }
            x[f"floor{int(100 * slack)}_{bus}"] = reduced(
                {**other, bus: 20.25 - sum(other.values())}
            )
    for bus in DONORS:
        share = {
            b: round((p - l) * 0.5, 6) for b, l, g, p in REF if b not in {bus, "1041"}
        }
        x[f"half_{bus}"] = reduced({**share, bus: 20.25 - sum(share.values())})
    x["pair"] = reduced({"1047": 16.25, "7079": 4})
    x["pair2"] = reduced({"1047": 18.25, "7079": 2})
    return x


def scenarios(group):
    if group == "mixed":
        return FRESH
    if group == "development":
        return json.loads((D / "repair/fields.json").read_text())
    out = []
    label, mw = {
        "direct": ("direct", 75),
        "near": ("near", 75),
        "light": ("direct", 35),
        "donor": ("direct", 150),
    }[group]
    for f in FRESH:
        old = json.loads(
            (D / "fresh_run" / ("north_1495__" + f["id"] + ".json")).read_text()
        )
        teams, j = make_teams(f, old, label, mw, 1, 76)
        if group == "donor":
            # Consolidate with an existing 1:1 bid from this team, if present.
            extra = teams[j].pop()
            extra[0] = "1047"
            for site in teams[j]:
                if site[0] == "1047":
                    assert site[1] == site[3] and site[2] == 0
                    site[1] += mw
                    site[3] += mw
                    break
            else:
                teams[j].append(extra)
            assert [sum(s[i] for s in teams[j]) for i in (1, 2, 3)] == [
                sum(s[i] for s in f["teams"][j - 1]) for i in (1, 2, 3)
            ]
        else:
            ref = reference(group, f)
            assert ref["donor"] == j and ref["rival"] == teams[j]
        out.append({**f, "teams": teams[1:]})
    return out


def reference(group, f):
    code = {
        "mixed": "direct_0",
        "direct": "direct_75",
        "light": "direct_35",
        "near": "near_75",
    }[group]
    r = json.loads((FAR / "cases" / f"{code}_1_76_{f['id']}.json").read_text())
    assert r["team"] == REF
    return r


OPTIONS = {
    "screen": False,
    "strict": False,
    "extra_days": [],
    "force": False,
    "verify_raw": True,
}


def worker(arg):
    r = c.job(arg)
    if "error" in r:
        with patch.object(c, "allocation", centered):
            r = c.job(arg)
    if "error" in r:
        return r["error"].splitlines()[-1]
    verify(r)
    return (round(r["award"], 3), r["rank"], round(r["score"] / 1e6, 1), r["seconds"])


def run(group, names, workers, ids=None):
    pool = candidates()
    fields = scenarios(group)
    folder = DEST / group
    folder.mkdir(parents=True, exist_ok=True)
    assert all(
        min(f["gaps"]) == 0
        and len(f["teams"]) == 9
        and all(0 <= p <= l - g for team in f["teams"] for b, l, g, p in team)
        for f in fields
    )
    fields_file = folder / "fields.json"
    if fields_file.exists():
        assert json.loads(fields_file.read_text()) == fields
    else:
        fields_file.write_text(json.dumps(fields, indent=1))
    jobs = [
        (n, pool[n], f, str(folder), OPTIONS)
        for f in fields
        for n in names
        if ids is None or int(f["id"].split("_")[-1]) in ids
    ]
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(worker, j): j for j in jobs}
        for k, fut in enumerate(as_completed(futures), 1):
            n, _, f, *_ = futures[fut]
            print(
                k, round(monotonic() - start, 1), f["id"], n, fut.result(), flush=True
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("group")
    cli.add_argument("names", nargs="+")
    cli.add_argument("--workers", type=int, default=7)
    cli.add_argument("--ids", nargs="+", type=int)
    args = cli.parse_args()
    names = ["cut" + b for b in DONORS] if args.names == ["singles"] else args.names
    run(args.group, names, args.workers, args.ids)
