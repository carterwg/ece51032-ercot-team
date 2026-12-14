"""W3S2 site selection. Generate matched local studies from the team root."""

import json
from collections import Counter

from w3s2_campaign import OUT
from w3s2_capped import cap, fields
from w3s2_layouts import read, write
from w3s2_one import prop, reshape, trim

D = OUT / "diversity"
S = OUT.parent / "w3s2-siting"
AREAS = dict(
    zip(
        "12345678",
        [
            "Far West",
            "North",
            "West",
            "South",
            "North Central",
            "South Central",
            "Coast",
            "East",
        ],
    )
)


def save(name, value):
    path = D / (name + ".json")
    if path.exists():
        assert json.loads(path.read_text()) == value, name
    else:
        path.write_text(json.dumps(value, indent=1))


def flat(ids):
    if isinstance(ids, str):
        ids = ids.split()
    assert len(set(ids)) == len(ids) == 10
    return [[i, 150, 0, 150.8] for i in ids]


def geographic():
    peak = sorted(
        read(S / "peak.csv"), key=lambda r: (-float(r["headroom_mw"]), int(r["bus"]))
    )
    count = Counter()
    entries = []
    for j, r in enumerate(peak, 1):
        i = r["bus"]
        count[i[0]] += 1
        entries.append(dict(**r, area=AREAS[i[0]], area_rank=count[i[0]], overall=j))
    order = sorted(entries, key=lambda r: (r["area_rank"], r["overall"]))
    write(D / "geography.csv", order)
    return {
        "areas": flat([r["bus"] for r in order[:10]]),
        "three_cap": flat([r["bus"] for r in entries if r["area_rank"] <= 3][:10]),
    }


def setup():
    D.mkdir(exist_ok=True, parents=True)
    fs = cap(fields("holdout", 196)[168:])
    assert len(fs) == 28 and len({f["family"] for f in fs}) == 7
    for f in fs:
        assert min(f["gaps"]) == 0 and len(f["teams"]) == 9
        assert all(0 <= p <= c - g for t in f["teams"] for _, c, g, p in t)
    save("panel", fs[:14])
    save("check", fs[14:])
    save("exact", reshape(fs[14:21], "exact"))
    base = json.loads((OUT / "one_bids.json").read_text())
    save(
        "initial",
        {**geographic(), **{k: base[k] for k in ["split_1508", "local_1495"]}},
    )


def comparisons():
    econ = [r["bus"] for r in read(D / "economic" / "shortlist.csv")[:10]]
    elec = [
        r["bus"]
        for r in read(D / "electrical" / "shortlist.csv")
        if r["role"] == "pick"
    ]
    save("single_screens", {"electrical": flat(elec), "economic": flat(econ)})


def weighted(sizes, total=1508):
    t = [[str(b), c, 0, 0] for b, c in sizes.items()]
    assert sum(r[1] for r in t) == 1500
    return prop(t, total) if total == 1508 else trim(t, "1041", 1.01, total)


def blended():
    # Price-sensitive loads at 1041 and 7077 are kept small. The eight-site
    # version replaces the two sites with the greatest losses in the earlier
    # capped-battery analysis. The nine-site version spreads the largest block.
    core = {
        1047: 200,
        6076: 100,
        7077: 50,
        7079: 500,
        7150: 250,
        7390: 200,
        8159: 125,
        1041: 75,
    }
    spread = {**core, 7079: 350, 7208: 150}
    # Test equal weighting at ten distinct buses before sizing the uneven blocks.
    overlap = flat("7079 7150 1047 6076 7390 1056 6188 7208 8159 1053")
    save(
        "blended",
        {
            "overlap": overlap,
            "core": weighted(core),
            "balanced": weighted(spread),
            "core_1495": weighted(core, 1495),
        },
    )


def on_file(name):
    return json.loads((D / (name + ".json")).read_text())


def confirm():
    initial = on_file("initial")
    mixed = on_file("blended")
    save("pair", {"local_1495": initial["local_1495"], "core_1495": mixed["core_1495"]})


def advance():
    mixed = on_file("blended")
    init = on_file("initial")
    save(
        "extend",
        {
            "areas": init["areas"],
            **on_file("single_screens"),
            "split_1508": init["split_1508"],
            "balanced": mixed["balanced"],
        },
    )
    b = trim(mixed["balanced"], "1041", 1.01, 1495)
    save("sized", {"balanced_1495": b})


def refined():
    # Two different ways to lower the 7150 position from 250 MW to 100 MW.
    # The first combines a promising 75 MW relief shift with a low-cost 75 MW block.
    north = {
        1047: 200,
        6076: 100,
        7077: 125,
        7079: 500,
        7150: 100,
        7390: 200,
        8159: 125,
        1041: 75,
        2091: 75,
    }
    # The second diversifies the 150 MW move among incumbent sites.
    small = {
        1047: 250,
        6076: 100,
        7077: 75,
        7079: 500,
        7150: 100,
        7390: 250,
        8159: 125,
        1041: 100,
    }
    save(
        "refined",
        {"north_1495": weighted(north, 1495), "small_1495": weighted(small, 1495)},
    )
    save("both", on_file("panel") + on_file("check"))


def fresh_study():
    group = cap(fields("holdout", 217)[196:])
    save("fresh", group[:14])
    save("equal", reshape(group[14:], "exact"))
    checks = {**on_file("pair"), **on_file("refined")}
    save("checks", checks)


def shocks():
    from copy import deepcopy

    entry = on_file("checks")["north_1495"]
    sample = cap(fields("holdout", 220)[217:])
    backgrounds = (sample[0], sample[2])
    out = []
    for f in backgrounds:
        for name in ["base", "clone", "1041", "7150", "7390", "2091", "7079"]:
            v = deepcopy(f)
            v["id"] = f["id"].replace("holdout", "target") + "_" + name
            if name != "base":
                k = v["nearest"]
                v["teams"][k] = (
                    [[b, c, 0, c] for b, c, g, p in entry]
                    if name == "clone"
                    else [[name, 1500, 0, 1500]]
                )
            out.append(v)
    save("shocks", out)
    more = []
    for f in backgrounds:
        for name in ("7077", "6076", "8159", "1047"):
            v = deepcopy(f)
            v["id"] = f["id"].replace("holdout", "target") + "_" + name
            v["teams"][v["nearest"]] = [[name, 1500, 0, 1500]]
            more.append(v)
    save("shocks_more", more)
    save("lead", {"north_1495": entry})


if __name__ == "__main__":
    setup()
    comparisons()
    blended()
    confirm()
    advance()
    refined()
    fresh_study()

    shocks()
