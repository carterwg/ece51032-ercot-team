"""Rival demand on the seven cheap W3S2 West buses. From the team root, run
PYTHONPATH=analysis/week3:ercot-connection-game .venv/bin/python analysis/week3/w3s2_west.py
with the subcommands below. Needs the saved north_1495 baseline and its 14 fields.
"""

import argparse
import json
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from time import monotonic
from unittest.mock import patch

import numpy as np
import w3s2_campaign as campaign
from w3s2_grid import WEIGHT, Day, Study, model, optimize
from w3s2_one_centered import centered
from w3s2_price_swap import BASE, FRESH, D
from w3s2_review import verify

LOC = campaign.OUT / "west_corridor"
BUSES = ("3038", "3085", "3086", "3087", "3022", "3128", "3080")
WATCH = (*BUSES, "3137", "3056", "1041", "2091")
LINES = ("b00364", "b00323", "b00435", "b00398")
PROFILES = {
    "spread": BUSES,
    "single": ("3038",),
}
W = WEIGHT / WEIGHT.sum()
SIZES = {
    "spread": (0, 2, 5, 10, 15, 20, 25, 40, 50, 75, 100, 125, 150, 250, 350, 450, 600),
    "single": (5, 15, 25, 50, 75, 150, 350, 450),
}
BASELINE = D / "fresh_run"


def rival(f, places, mw):
    original = json.loads((BASELINE / ("north_1495__" + f["id"] + ".json")).read_text())
    assert original["team"] == BASE
    teams = [deepcopy(BASE)] + deepcopy(f["teams"])
    for team in teams[1:]:
        assert all(p <= c - g and b not in BUSES for b, c, g, p in team)
    # Choose one rival with fully awarded 1:1 sites outside West. The donor
    # and order of source sites remain the same across sizes and destinations.
    options = []
    for j, t in enumerate(teams[1:], 1):
        donor = [
            i
            for i, (b, c, g, p) in enumerate(t)
            if g == 0
            and p == c
            and not b.startswith("3")
            and original["alphas"][j][i] == 1
        ]
        options.append((sum(t[i][1] for i in donor), j, donor))
    available, j, donor = max(options)
    assert available >= mw
    if mw:
        t = teams[j]
        before = np.array([r[1:] for r in t]).sum(axis=0)
        left = mw
        for i in sorted(donor, key=lambda i: -t[i][1]):
            size = min(left, t[i][1])
            left -= size
            t[i][1] -= size
            t[i][3] -= size
            if left == 0:
                break
        q = mw / len(places)
        teams[j] = [r for r in t if r[1] > 0] + [[b, q, 0, q] for b in places]
        assert np.allclose(before, np.array([r[1:] for r in teams[j]]).sum(axis=0))
    return teams, j, original


def observe(s, a, day):
    z = s.z
    with model("dispatch") as m:
        d = Day(s, m, day, a, alloc=False)
        optimize(m, [d])
        ix = np.array([z.ix[b] for b in WATCH])
        line_ix = np.array([z.lines.index(b) for b in LINES])
        price = np.broadcast_to(d.bal.Pi[:, None], (24, len(ix))).copy()
        dual = np.zeros((24, len(z.lines)))
        for row, t, line in d.rows:
            np.add.at(dual, (t, line), row.Pi)
            np.add.at(price, t, row.Pi[:, None] * z.h[line[:, None], ix])
        price = np.clip(price, 0, 5000)
        p = d.prices()
        wet = np.isin(s.bus, ix[: len(BUSES)])
        assert np.allclose(price[:, WATCH.index("1041")], p[:, 7])
        assert np.allclose(price[:, WATCH.index("2091")], p[:, 8])
        q = np.tile(s.net * a, (24, 1))
        q[:, s.new] -= d.power.X[:, : s.ns]
        q = np.maximum(q, 0)
        paid = (q[:, wet] * p[:, wet]).sum(1)
        for u in np.flatnonzero(wet):
            assert np.allclose(price[:, np.flatnonzero(ix == s.bus[u])[0]], p[:, u])
        detail = {
            "price": price,
            "flow": d.flow[:, line_ix],
            "dual": dual[:, line_ix],
            "cost": paid,
            "draw": q[:, wet].sum(1),
            "awarded": (s.net[wet] * a[wet]).sum(),
        }
        return detail, (
            p,
            d.power.X[:, : s.ns],
            d.soc.X[:, : s.ns],
            d.maxviol,
            m.ObjVal,
            np.unique(np.where(abs(d.flow) >= z.lim - 1e-4)[1]),
        )


def solve(task):
    label, mw, i = task
    f = FRESH[i]
    output = LOC / "cases" / f"{label}_{mw}_{f['id']}.json"
    if output.exists():
        return "cached"
    t0 = monotonic()
    teams, j, old = rival(f, PROFILES[label], mw)
    days = {}

    def monitor(s, a, day):
        days[day], standard = observe(s, a, day)
        return standard

    if mw:
        with patch.object(campaign, "dispatch_day", monitor):
            try:
                r = campaign.assess(teams, f["gaps"], verify_raw=True)
            except RuntimeError as err:
                if err.args[0][0] != "tie":
                    raise
                with patch.object(campaign, "allocation", centered):
                    r = campaign.assess(teams, f["gaps"], verify_raw=True)
        r.update(team=BASE, gaps=f["gaps"], options={"verify_raw": True})
    else:
        r = old
        s = Study(teams)
        for k in range(5):
            monitor(s, np.concatenate(r["alphas"]), k)
    verify(r)
    data = {
        key: np.concatenate([days[k][key] for k in range(5)])
        for key in ("price", "flow", "dual", "cost", "draw")
    }
    if not mw:
        with np.load(D / "lmp" / (f["id"] + ".npz")) as prior:
            assert (
                np.max(
                    abs(
                        data["price"]
                        - prior["prices"][:, [s.z.ix[b] for b in WATCH]].clip(0, 5000)
                    )
                )
                < 1e-5
            )
    awards = {
        b: float(
            sum(
                c * a
                for (bus, c, g, p), a in zip(teams[j], r["alphas"][j], strict=True)
                if bus == b
            )
        )
        for b in BUSES
    }
    got = sum(awards.values())
    assert abs(got - np.mean(data["draw"])) < 1e-5 and all(
        abs(d["awarded"] - got) < 1e-5 for d in days.values()
    )
    record = dict(
        profile=label,
        request=mw,
        field=f["id"],
        family=f["family"],
        donor=j,
        team=teams[j],
        award=got,
        awards=awards,
        ours=r["award"],
        our_bill=r["bill"],
        max_viol=r["max_viol"],
        tie_gap=r["tie_gap"],
        **{k: v.tolist() for k, v in data.items()},
    )
    tmp = output.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, allow_nan=False))
    tmp.replace(output)
    return f"{got:.3f} MW, mean {W @ data['price'][:, :7].mean(1):.3f}, {monotonic() - t0:.1f}s"


def run(profile, workers):
    (LOC / "cases").mkdir(parents=True, exist_ok=True)
    start = monotonic()
    sizes = (125, 20, 2) if profile == "refine" else SIZES[profile]
    if profile == "refine":
        profile = "spread"
    tasks = [
        (profile, mw, i)
        for mw in sizes
        for i in range(14 if profile == "spread" else 7)
    ]
    failures = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(solve, t): t for t in tasks}
        for j, ft in enumerate(as_completed(futures), 1):
            try:
                status = ft.result()
            except (AssertionError, RuntimeError, ValueError, OSError):
                status = traceback.format_exc()
                failures.append(futures[ft])
            print(j, round(monotonic() - start, 1), futures[ft], status, flush=True)
    if failures:
        raise RuntimeError(("Re-run missing cases", failures))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=[*SIZES, "refine"])
    cli.add_argument("--workers", type=int, default=6)
    args = cli.parse_args()
    run(args.task, args.workers)
