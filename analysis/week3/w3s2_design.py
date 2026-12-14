"""Generate the exact development and validation inputs without running the solver.
Run from the team root with .venv/bin/python analysis/week3/w3s2_design.py.
"""

import json
from copy import deepcopy

from w3s2_campaign import OUT, battery, initial
from w3s2_fields import fields, stress
from w3s2_layouts import layouts

L = layouts()


def make(c):
    assert sum(c.values()) == 1500
    return [[str(b), n, 0, 0] for b, n in c.items()]


L["cross"] = make({7077: 65, 7150: 185, 6076: 100, 7080: 325, 1048: 200, 8159: 100, 2021: 275, 8057: 250})
L["pair"] = make({7150: 250, 7080: 375, 1048: 200, 2021: 450, 5049: 225})
L["coast"] = make({7150: 300, 7080: 375, 7077: 75, 7126: 75, 6076: 150, 7390: 250, 7187: 75, 1048: 200})


def save(name, pool):
    (OUT / (name + ".json")).write_text(json.dumps(pool, indent=1))


L["split"] = make(
    {1047: 175, 6076: 100, 7077: 65, 7080: 500, 7150: 200, 7187: 60, 8159: 125, 1041: 75, 7390: 150, 7126: 50}
)
L["moved"] = make({1047: 200, 6076: 100, 7077: 75, 7080: 625, 7150: 200, 7187: 75, 8159: 125, 1041: 100})
L["edge"] = make(
    {
        1047: 150,
        6076: 100,
        7077: 60,
        7080: 575,
        7150: 175,
        7187: 75,
        8159: 115,
        1041: 75,
        1065: 50,
        7126: 65,
        7390: 60,
    }
)
L["discount"] = make(
    {
        1041: 75,
        1065: 75,
        1061: 50,
        1056: 50,
        1025: 40,
        1027: 60,
        3129: 50,
        2074: 50,
        3115: 50,
        7077: 50,
        7080: 500,
        7150: 250,
        7390: 200,
    }
)
L["compact"] = make(
    {
        1041: 90,
        1065: 70,
        1027: 60,
        3129: 40,
        2074: 40,
        7077: 55,
        7080: 500,
        7150: 200,
        6076: 70,
        8159: 100,
        7390: 150,
        7187: 50,
        7126: 75,
    }
)
L["west"] = make(
    {
        1041: 100,
        1065: 75,
        1056: 75,
        1061: 50,
        1027: 75,
        3129: 50,
        1047: 125,
        7077: 50,
        7080: 550,
        7150: 175,
        6076: 75,
        8159: 100,
    }
)
L["coastal"] = make(
    {
        1041: 100,
        1065: 75,
        7077: 65,
        7080: 500,
        7150: 250,
        6076: 100,
        8159: 100,
        7390: 150,
        7187: 60,
        7126: 100,
    }
)


def generate():
    OUT.mkdir(exist_ok=True, parents=True)
    save("pilot_bids", {k: v for k, v in initial().items() if not k.startswith("lp_")})
    # Use the first possible overlap in each family as a fixed sensitivity set.
    from w3s2_grid import S1, read

    prior = [{r["bus_id"] for r in read(S1 / "inputs" / f"team-{i:03}.csv")} for i in range(1, 10)]
    affected = {}
    for f in fields("holdout", 105):
        if any(x[0] in s and x[3] > x[1] - x[2] for t, s in zip(f["teams"], prior, strict=True) for x in t):
            affected.setdefault(f["family"], f)
    save("site_fields", list(affected.values()))

    pool = {
        k + "_" + str(p): battery(L[k], p)
        for k, p in [
            ("cross", 1510),
            ("cross", 1655),
            ("cross", 1810),
            ("coast", 1655),
            ("pair", 1655),
            ("pair", 1810),
            ("lp_trim", 1660),
            ("lp_support", 1680),
            ("historical_a", 1810),
            ("historical_f", 1655),
            ("single_north", 1810),
            ("relief_coast", 1510),
        ]
    }
    save("round1", pool)
    save("dev_set", [fields("dev", 7)[i] for i in (1, 3, 4, 5, 6, 0, 2)])

    pool = {
        "cross_" + str(p): battery(L["cross"], p)
        for p in (0, 750, 1000, 1125, 1250, 1500, 1600, 1625, 1650, 1655, 1675, 1805)
    }
    for gen in (150, 300):
        for separate in (False, True):
            t = [
                [b, c * (1500 - gen) / 1500 if separate else c, 0 if separate else c * gen / 1500, 0]
                for b, c, g, p in L["cross"]
            ]
            if separate:
                t.append(["5049", gen, gen, 0])
            pool[("block_" if separate else "distributed_") + str(gen)] = battery(t, (1500 - gen) * 1.11)
    pool["guaranteed"] = [["5049", 1500, 1500, 0]]
    save("round2", pool)
    save(
        "confirm",
        {
            k: v
            for k, v in json.loads((OUT / "round1.json").read_text()).items()
            if k in ["cross_1655", "pair_1655", "coast_1655", "lp_trim_1660", "cross_1510", "cross_1810"]
        },
    )
    base = L["lp_trim"]
    pool = {
        k + "_" + str(p): battery(L[k], p)
        for k, p in [
            ("lp_trim", 1505),
            ("lp_trim", 1520),
            ("lp_trim", 1550),
            ("lp_trim", 1655),
            ("lp_trim", 1675),
            ("moved", 1655),
            ("split", 1655),
            ("edge", 1655),
            ("edge", 1520),
        ]
    }
    pool["tilt"] = battery(base, [223, 111, 83, 730, 166, 83, 139, 120])
    pool["protect_big"] = battery(base, [205, 102, 77, 780, 154, 77, 128, 102])
    pool["lean_small"] = battery(base, [202, 101, 76, 745, 152, 76, 126, 101])
    pool["cross_move"] = battery(L["cross"], [72, 205, 135, 335, 221, 111, 300, 276])
    pool["cross_shift"] = battery(
        make({7077: 65, 7150: 185, 6076: 50, 7080: 375, 1048: 200, 8159: 100, 2021: 275, 8057: 250}), 1655
    )
    save("round3", pool)
    save("dev_break", [fields("dev", 21)[i] for i in (1, 13, 12, 16, 18, 6, 20, 8)])
    pool = {
        k + "_" + str(p): battery(L[k], p)
        for k, p in [
            ("lp_trim", 1520),
            ("lp_trim", 1660),
            ("split", 1655),
            ("split", 1665),
            ("split", 1520),
            ("cross", 1655),
        ]
    }
    save("round4", pool)

    pool = {
        k + "_" + str(p): battery(L[k], p)
        for k, p in [
            ("discount", 1655),
            ("west", 1655),
            ("coastal", 1655),
            ("compact", 1655),
            ("split", 1650),
            ("split", 1660),
            ("split", 1520),
            ("split", 1805),
        ]
    }
    save("round5", pool)
    save("dev_improve", [fields("dev", 21)[i] for i in (12, 18, 1, 13, 16, 6, 20)])
    ref = battery(L["cross"], 1655)
    s = dict(
        id="audit_000",
        family="audit",
        gaps=[0] * 9,
        nearest=0,
        teams=[[[b, 1500, 0, p]] for b, p in [("8061", 0), ("2021", 0), ("5049", 0)]]
        + [[["6066", 1500, 1500, 0]] for _ in range(6)],
    )
    save("audit_cases", [s])
    save("audit_bids", {"audit": ref})

    # Freeze one cheap bid, its storage repair and a diversified alternative.
    finals = {
        k + "_" + str(p): battery(L[k], p) for k, p in [("lp_trim", 1520), ("lp_trim", 1660), ("split", 1655)]
    }
    save("finalists", finals)
    save("stress_cases", shocks(finals, "split_1655"))
    export(finals)


def shocks(bids, reference):
    """Change the same rival in each test, preserving all the other teams."""
    ref = bids[reference]
    cases = stress(ref)

    def add(tag, replacement):
        row = deepcopy(cases[0])
        row.update(id="stress_" + tag, family="stress_" + tag)
        row["teams"][row["nearest"]] = replacement
        cases.append(row)

    for key, t in bids.items():
        if key != reference:
            add("copy_" + key, t)
    for bus in ("1047", "7076", "1048"):
        add("up_" + bus, [[bus, 1500, 0, 1665]])
    for mw in (1500, 1515, 1525, 1650, 1655, 1665, 1670, 1800):
        add("ratio_" + str(mw), battery(ref, mw))
    return cases


def export(bids):
    """Create actual files before evaluation. Confirm CSV round-trip."""
    import csv
    from decimal import Decimal

    from w3s2_grid import ROOT, read

    prior = read(ROOT / "submissions/week3/team07_week3_sub1.csv")
    for name, rows in bids.items():
        target = OUT / "choices" / name / "team07_week3_sub2.csv"
        target.parent.mkdir(exist_ok=True, parents=True)
        with target.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(list(prior[0]))
            for ix, (bus, c, g, p) in enumerate(rows, 1):
                writer.writerow(["team07", f"w3-s2-{ix:04}", bus, c, g, p, 4 * Decimal(str(p))])
        saved = read(target)
        assert len({x["site_id"] for x in prior + saved}) == len(prior + saved)
        assert len({x["bus_id"] for x in saved}) == len(saved)
        assert all(
            x["team_id"] == "team07"
            and Decimal(x["storage_energy_mwh"]) == 4 * Decimal(x["storage_power_mw"])
            for x in saved
        )
        assert sum(Decimal(x["connection_capacity_mw"]) for x in saved) == 1500
        assert [
            [
                x["bus_id"],
                float(x["connection_capacity_mw"]),
                float(x["generator_capacity_mw"]),
                float(x["storage_power_mw"]),
            ]
            for x in saved
        ] == rows


if __name__ == "__main__":
    generate()
