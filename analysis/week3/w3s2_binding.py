"""Which peak-day allocation constraints matter in a saved full-horizon cut?"""

import argparse
import csv
import json

import gurobipy as gp
from w3s2_grid import Day, Study, model, optimize


def explain(case):
    row = json.loads(case.read_text())
    fields = json.loads((case.parent / "fields.json").read_text())
    f = next(f for f in fields if f["id"] == row["field"])
    assert row["active"] == [4] and row["options"]["verify_raw"] and not row["full"]
    s = Study([row["team"]] + f["teams"])
    rows = []
    for force in [False, True]:
        with model("peak audit") as m:
            fixed = (s.net == 0).astype(float)
            if force:
                fixed[s.owner == 0] = 1
            a = m.addMVar(len(s.bus), lb=fixed, ub=1.0)
            day = Day(s, m, 4, a, alloc=True)
            m.setObjective(s.w @ a, gp.GRB.MAXIMIZE)
            optimize(m, [day])
            assert abs(m.ObjVal - row["class_grid"] + force * row["forced_gap"]) < 1e-4
            for t, v in enumerate(day.bal.Pi):
                rows.append([int(force), m.ObjVal, t + 96, "balance", v])
            for block, hours, lines in day.rows:
                for t, line, price in zip(hours, lines, block.Pi, strict=True):
                    if abs(price) > 1e-8:
                        rows.append([int(force), m.ObjVal, t + 96, s.z.lines[line], price])
    with case.with_suffix(".duals.csv").open("w", newline="") as fp:
        out = csv.writer(fp)
        out.writerow(["forced", "weighted_class_mw", "period", "constraint", "dual"])
        out.writerows(rows)


if __name__ == "__main__":
    from pathlib import Path

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case", type=Path)
    explain(cli.parse_args().case)
