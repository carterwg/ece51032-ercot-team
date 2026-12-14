"""W3S2 follow-up. Generate matched inputs and capped rival scenarios."""

import json
import random
from copy import deepcopy

from w3s2_campaign import OUT, battery
from w3s2_design import L, export, make
from w3s2_fields import fields


def cap(fs):
    out = deepcopy(fs)
    for f in out:
        for team in f["teams"]:
            for r in team:
                r[3] = min(r[3], r[1] - r[2])
    return out


def write(name, obj):
    path = OUT / (name + ".json")
    if path.exists():
        assert json.loads(path.read_text()) == obj
    path.write_text(json.dumps(obj, indent=1))


def bids(spec):
    return {k + "_" + str(p): battery(L[k], p) for k, p in spec}


def pilot():
    # Cap the priors in seven development cases; deliberately retain the same rival sites.
    fs = cap(fields("dev", 7))
    write("cap_dev", fs)
    pool = bids(
        [(k, p) for k in ("lp_trim", "split", "spread", "cross") for p in (1125, 1500)]
        + [("lp_trim", 1520), ("split", 1515), ("lp_trim", 1350)]
    )
    pool["plus1_1508"] = battery(L["lp_trim"], [c + 1 for b, c, g, p in L["lp_trim"]])
    write("cap_seed", pool)


L["quiet"] = make(
    {
        1041: 100,
        1053: 175,
        6076: 100,
        7077: 50,
        7126: 75,
        7150: 275,
        7187: 75,
        7208: 225,
        7390: 225,
        8031: 100,
        8159: 100,
    }
)
L["bypass"] = make(
    {
        1041: 110,
        6076: 150,
        7077: 50,
        7126: 80,
        7150: 300,
        7187: 60,
        7390: 250,
        8031: 200,
        8159: 150,
        6062: 150,
    }
)
L["trim"] = make(
    {
        1041: 100,
        1047: 150,
        6076: 100,
        7077: 50,
        7080: 250,
        7150: 250,
        7187: 75,
        7208: 175,
        7390: 200,
        8159: 150,
    }
)
L["six"] = make({1041: 100, 1053: 250, 7150: 350, 7390: 300, 8031: 250, 7208: 250})
# Hypothetical ten 150/112.5 blocks from W2 data, including a 150/112.5 component at 5131.
L["w2_ten"] = make(
    dict.fromkeys([2054, 2127, 5279, 5358, 8082, 1079, 2002, 8043, 8155, 5131], 150)
)
L["pool"] = make(
    {
        1041: 100,
        1048: 100,
        7077: 50,
        7079: 100,
        7080: 150,
        7081: 100,
        7150: 250,
        7390: 225,
        7208: 175,
        8031: 150,
        6076: 100,
    }
)


def geography():
    specs = [
        (k, p)
        for k in ("quiet", "bypass", "trim", "six", "w2_ten", "pool")
        for p in (1125, 1515)
    ]
    pool = bids(specs)
    write("cap_geo", pool)
    write("cap_four", [cap(fields("dev", 7))[i] for i in [0, 1, 2, 6]])


L["river"] = make(
    {
        1041: 100,
        3056: 50,
        3038: 50,
        3128: 25,
        3022: 25,
        1025: 25,
        1047: 100,
        7077: 50,
        7080: 200,
        7150: 250,
        7390: 200,
        6076: 125,
        8159: 100,
        7208: 100,
        7187: 50,
        7126: 50,
    }
)
L["plain"] = make(
    {
        1041: 110,
        3056: 75,
        1047: 100,
        7077: 50,
        7150: 300,
        7390: 250,
        6076: 150,
        8159: 150,
        7187: 65,
        7126: 50,
        7080: 200,
    }
)
L["thin"] = make(
    {
        1041: 100,
        3056: 35,
        1025: 25,
        1047: 100,
        7077: 50,
        7150: 250,
        7390: 175,
        6076: 125,
        8159: 125,
        7187: 65,
        7126: 65,
        7080: 300,
        1053: 85,
    }
)
L["rural"] = make(
    {
        1041: 100,
        3056: 40,
        3129: 40,
        2074: 40,
        1025: 35,
        7077: 45,
        7150: 250,
        7390: 250,
        6076: 150,
        8159: 125,
        7187: 50,
        7126: 75,
        6062: 150,
        1053: 150,
    }
)
L["freight"] = make(
    {
        1041: 100,
        3056: 25,
        1047: 100,
        7077: 60,
        7150: 275,
        7390: 240,
        6076: 150,
        8159: 150,
        7187: 75,
        7126: 75,
        1053: 100,
        6062: 150,
    }
)
L["balance"] = make(
    {
        1041: 100,
        1047: 100,
        7077: 60,
        7150: 275,
        7390: 240,
        6076: 150,
        8159: 150,
        7187: 75,
        7126: 75,
        1053: 125,
        6062: 150,
    }
)


def price():
    pool = bids(
        [(k, 1515) for k in ("river", "plain", "thin", "rural", "freight", "balance")]
        + [("trim", 1500), ("bypass", 1500), ("split", 1508), ("split", 1470)]
    )
    write("cap_price", pool)


L["flex"] = make(
    {
        1041: 100,
        1048: 150,
        7077: 60,
        7150: 260,
        7390: 220,
        6076: 150,
        8159: 140,
        7187: 65,
        7126: 65,
        7080: 290,
    }
)
L["lean"] = make(
    {
        1041: 100,
        1047: 150,
        7077: 65,
        7150: 250,
        7390: 200,
        6076: 125,
        8159: 120,
        7187: 65,
        7126: 75,
        7080: 350,
    }
)


def equip(k, focus=1.0, other=1.01, west=None):
    return [
        [
            b,
            c,
            g,
            round(
                c
                * (
                    focus
                    if b == "1041"
                    else west
                    if west is not None and b in ("1047", "1048")
                    else other
                ),
                6,
            ),
        ]
        for b, c, g, _ in L[k]
    ]


def hybrid():
    pool = {
        k + "_" + str(int(x * 100)): equip(k, x)
        for k in ["balance", "flex", "lean"]
        for x in (0.50, 0.75, 1.0)
    }
    pool["flex_dual"] = equip("flex", 0.75, 1.01, 0.75)
    pool["lean_dual"] = equip("lean", 0.75, 1.01, 0.75)
    pool["balance_zero"] = equip("balance", 0)
    write("cap_spot", pool)
    write("cap_short", [cap(fields("dev", 7))[i] for i in [1, 6, 2, 0]])


L["pivot"] = make(
    {
        1041: 100,
        1047: 100,
        7077: 60,
        7150: 275,
        7390: 210,
        6076: 140,
        8159: 140,
        7187: 65,
        7126: 60,
        7080: 225,
        1053: 125,
    }
)


def screen():
    pool = bids(
        [
            ("pivot", 1508),
            ("lean", 1508),
            ("split", 1508),
            ("balance", 1508),
            ("trim", 1508),
            ("balance", 1515),
        ]
    )
    pool["pivot_1489"] = equip("pivot", 0.75)
    pool["pivot_1500"] = equip("pivot", 0.86)
    write("cap_screen", pool)
    write("cap_trick", [cap(fields("dev", 31))[i] for i in (13, 30, 8, 16, 25, 15, 20)])


def five_full(indices):
    from w3s2_fields import _layout, _standings

    main = []
    for i in indices:
        rng = random.Random("w3-low-gear-v1-" + str(i))
        teams = []
        styles = [
            "hosting",
            "historical",
            "low_price",
            "dispersed",
            "replay",
            "optimized",
        ]
        rng.shuffle(styles)
        for j, style in enumerate(styles):
            teams.append(
                [[b, c, 0, c * (0.75 if j == 0 else 1)] for b, c in _layout(rng, style)]
            )
        # Keep this fixed generator on its own block so the other 800 MW can be cut.
        teams.append(
            [["1079", 700, 700, 0], ["2002", 400, 0, 300], ["8155", 400, 0, 300]]
        )
        for j in range(2):
            teams.append([[b, c, c, 0] for b, c in _layout(rng, "generation")])
        rng.shuffle(teams)
        gaps, idx = _standings(rng, teams, 2 + i % 3)
        main.append(
            dict(
                id=f"holdout_mix_{i:02d}",
                family="five_full",
                teams=teams,
                nearest=idx,
                gaps=gaps,
            )
        )
    return main


def refinement():
    # The 49-case panel identified the one material 7187 cut and the low bill at 1041.
    # Test changes on fresh fields. Also isolate the effect of battery sizing on fixed buses.
    fresh = cap(fields("holdout", 168)[147:])
    fresh.extend(five_full(range(7, 11)))
    write("cap_fresh", fresh)
    layout = L["lp_trim"]
    prop = battery(layout, 1508)
    prop[3][3] = round(1508 - sum(x[3] for i, x in enumerate(prop) if i != 3), 6)
    shift = make(
        {1047: 200, 6076: 100, 7077: 75, 7080: 675, 7150: 215, 8159: 125, 1041: 110}
    )
    pool = {
        "lp_trim_1520": battery(layout, 1520),
        "lp_trim_1500": battery(layout, 1500),
        "plus1_1508": battery(layout, [c + 1 for b, c, g, p in layout]),
        "prop_1508": prop,
        "select_1489": equip("lp_trim", 0.75),
        "shift_1515": battery(shift, 1515),
    }
    for name, team in pool.items():
        assert abs(sum(x[3] for x in team) - float(name.split("_")[-1])) < 1e-7
    write("cap_refine", pool)
    # Recheck two sizing hypotheses on the original fields for direct comparisons.
    # These use known scenarios, so keep the follow-up and the preselected bids distinct.
    revisit = {k: pool[k] for k in ("prop_1508", "select_1489")}
    write("cap_revisit", revisit)
    export({"capped_" + k: v for k, v in pool.items() if k != "lp_trim_1520"})


def validation():
    # Reserve unseen competitors with original layout, generator and gap draws intact.
    # No location, generator, standing or team assignment depends on Team 07's bid.
    original = fields("holdout", 147)[105:]
    main = cap(original)
    main.extend(five_full(range(7)))
    assert all(0 <= p <= c - g for f in main for t in f["teams"] for _, c, g, p in t)
    assert all(
        sum(x[1] for x in t) == 1500 and len(set(x[0] for x in t)) == len(t)
        for f in main
        for t in f["teams"]
    )
    # Increase the closest of the five 100% competitors in each paired stress case.
    stress = deepcopy(main[-7:])
    for f in stress:
        j = min(
            (i for i, t in enumerate(f["teams"]) if sum(x[3] for x in t) == 1500),
            key=f["gaps"].__getitem__,
        )
        for x in f["teams"][j]:
            x[3] = 1.2 * x[1]
        f.update(id=f["id"].replace("holdout", "stress"), family="stress_one_120")
    write("cap_eval", main)
    write("cap_stress", stress)


def baseline():
    pool = bids([("lp_trim", 1520), ("w2_ten", 1125)])
    # Preserve the eight-site reference even if the team later chooses another bid.
    write("cap_reference", pool)


def finalists():
    pool = bids([("split", 1500), ("split", 1508), ("bypass", 1515)])
    # Correct the aggregate rounding residual of one watt on a proportional bid.
    pool["split_1508"][3][3] = round(pool["split_1508"][3][3] - 1e-6, 6)
    pool["flex_1489"] = equip("flex", 0.75)
    assert abs(sum(x[3] for x in pool["split_1508"]) - 1508) < 1e-7
    write("cap_alt", {k: t for k, t in pool.items() if k.startswith("split")})
    write("cap_more", {k: t for k, t in pool.items() if not k.startswith("split")})
    for key in ("cap_reference", "cap_alt", "cap_more"):
        rows = json.loads((OUT / (key + ".json")).read_text())
        export({"capped_" + k: t for k, t in rows.items()})
    write("cap_all", {**json.loads((OUT / "cap_reference.json").read_text()), **pool})


if __name__ == "__main__":
    pilot()
    geography()
    price()
    hybrid()
    screen()
    validation()
    baseline()
    finalists()

    refinement()
