"""Matched W3S2 storage tests at fixed connection sizes. Run from the team root."""

import json
from copy import deepcopy

from w3s2_campaign import OUT, battery
from w3s2_capped import write
from w3s2_design import export


def read(name):
    return json.loads((OUT / (name + ".json")).read_text())


def reshape(fields, mode):
    assert mode in {"grid", "exact"}
    rival_fields = deepcopy(fields)
    for f in rival_fields:
        for team in f["teams"]:
            for x in team:
                if mode == "grid":
                    x[2] = 0
                x[3] = x[1]
            assert sum(r[3] for r in team) == sum(r[1] for r in team) == 1500
        f["id"] = f["id"].replace("holdout", mode)
    return rival_fields


def prop(team, p):
    t = battery(team, p)
    largest = max(range(len(t)), key=lambda i: t[i][1])
    t[largest][3] = round(t[largest][3] + p - sum(x[3] for x in t), 6)
    return t


def trim(team, bus, other, total):
    t = deepcopy(team)
    for x in t:
        x[3] = round(other * x[1], 6) if x[0] != bus else 0
    budget = round(total - sum(x[3] for x in t), 6)
    next(x for x in t if x[0] == bus)[3] = budget
    return t


def candidates():
    c = read("cap_all")
    t = c["split_1500"]
    return dict(
        split_1508=c["split_1508"],
        split_1500=t,
        prop_1499=prop(t, 1499),
        prop_1470=prop(t, 1470),
        prop_1425=prop(t, 1425),
        local_1495=trim(t, "1041", 1.01, 1495),
    )


def followup():
    # Same ten connections, no generation. Change battery power only.
    t = read("cap_all")["split_1500"]
    extra = dict(
        local_1499=trim(t, "1041", 1.002, 1499),
        local_1470=trim(t, "1041", 1.01, 1470),
        ceiling_1495=trim(t, "1041", 1.0, 1495),
    )
    write("one_tune", extra)
    write("one_discount", {"local_1470": extra["local_1470"]})
    export({"one_" + k: v for k, v in extra.items()})
    return extra


def prepare():
    fs = read("cap_eval")
    write("one_exact", reshape(fs[:14], "exact"))
    write("one_grid", reshape(fs[:7], "grid"))
    followup()
    original = candidates()
    write("one_bids", original)
    write("one_lower", dict(list(original.items())[2:]))
    export({"one_" + k: v for k, v in original.items()})


if __name__ == "__main__":
    prepare()
