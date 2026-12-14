"""Matched changes to the last two grid rivals. Keep these out of the primary counts."""

from copy import deepcopy

from w3s2_live import LIVE, earlier, fields, plans, run
from w3s2_rebalance import REF, scenarios


def grid_cases():
    base = fields()[3]
    out = []
    for p7 in (75, 90, 100):
        for mw8 in (112.5, 150, 151):
            if p7 == 90 and mw8 in (150, 151):
                continue  # already live_04 and live_05
            f = deepcopy(base)
            f["id"] = f"vary_{p7}_{int(10 * mw8)}"
            f["family"] = "Battery variation"
            for x in f["teams"][6]:
                x[3] = x[1] * p7 / 100
            for x in f["teams"][7]:
                assert x[1] == 150
                x[3] = mw8
            out.append(f)
    return out


def controls():
    return {
        f"buffer_{int(1501 + 8 * inc)}": [
            [b, c, g, 76 if b == "1041" else c + inc]
            for b, c, g, p in plans()["split_1495"]
        ]
        for inc in (0, 0.5, 1)
    }


if __name__ == "__main__":
    run(
        LIVE / "sensitivity",
        grid_cases(),
        {k: t for k, t in plans().items() if k != "original_1495"},
        5,
    )
    run(LIVE / "controls", fields(), controls(), 5)

    plus_one = {"buffer_1509": controls()["buffer_1509"]}
    run(LIVE / "extra_check", grid_cases(), plus_one, 5)
    run(LIVE / "earlier", earlier(), plus_one, 5)
    run(LIVE / "protected14", scenarios("mixed"), {"protected_1515": REF}, 2)
