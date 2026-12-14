"""Check local moves with W3S1 fixed. Dispatch and award tests use the separate campaign."""

import json
from collections import Counter

import numpy as np
from w3s2_div_electrical import MIXES, PeriodScreen, Probe
from w3s2_diversify import D
from w3s2_grid import WEIGHT
from w3s2_layouts import loads, rivals, write


def study():
    layouts = {}
    for group in ["initial", "single_screens", "blended"]:
        for name, team in json.loads((D / (group + ".json")).read_text()).items():
            if name.endswith("1495"):
                continue
            layouts[name] = {b: c for b, c, g, p in team}
    core = layouts["core"]
    for a in core:
        for s in [25, 75]:
            if core[a] < s:
                continue
            for b in list(core) + [
                "1056",
                "7208",
                "2091",
                "2048",
                "1053",
                "8031",
                "1065",
                "6188",
                "1048",
                "7126",
                "7187",
                "7190",
                "1071",
                "6062",
            ]:
                if a == b:
                    continue
                sizes = Counter(core)
                sizes[a] -= s
                sizes[b] += s
                layouts[f"{a}_to_{b}_{s}"] = dict(+sizes)
    print("size", len(layouts), flush=True)
    extra = {}
    for t in (109, 105, 101):
        for label, mix in MIXES.items():
            q = Probe(t, label, mix)
            prev = {}
            vals = []
            for sizes in layouts.values():
                for i in prev.keys() | sizes.keys():
                    q.sc.rows[i].RHS = q.sc.rhs[i] + sizes.get(i, 0)
                q.m.optimize()
                vals.append(q.x.X if q.m.Status == 2 else np.nan)
                prev = sizes
            extra[q.label] = np.array(vals)
            q.m.dispose()
    h = np.stack(list(extra.values()))
    # These sample hours are the same as the economic shortlist, with two demand levels.
    print("grid check", flush=True)
    costs = {}
    ts = [d + j for d in (0, 24, 48, 72) for j in (1, 6, 13, 20)]
    for added in (3500, 2000):
        prices = []
        for t in ts:
            sc = PeriodScreen(t, loads() + rivals(added))
            vals = []
            for sizes in layouts.values():
                lmps = sc.price(sizes, list(sizes))
                vals.append(
                    np.dot(lmps, list(sizes.values())) / 1500 if lmps else np.nan
                )
            prices.append(vals)
            sc.model.dispose()
        costs[added] = np.average(prices, axis=0, weights=WEIGHT[ts])
        print(added, flush=True)
    report = []
    for i, (k, s) in enumerate(layouts.items()):
        report.append(
            dict(
                name=k,
                feasible=sum(np.isfinite(h[:, i])),
                mean_grid=round(h[:, i].mean(), 4),
                worst_grid=round(h[:, i].min(), 4),
                normal=round(costs[3500][i], 5),
                light=round(costs[2000][i], 5),
                max_regional_mw=max(
                    sum(v for b, v in s.items() if b.startswith(a)) for a in "12345678"
                ),
                **{l: round(v[i], 4) for l, v in extra.items()},
            )
        )
    write(D / "moves.csv", report)


if __name__ == "__main__":
    study()
