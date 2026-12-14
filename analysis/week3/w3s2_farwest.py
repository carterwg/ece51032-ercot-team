"""W3S2 1041 sensitivity. Run from the team root. Requires saved north_1495 baselines."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from time import monotonic
from unittest.mock import patch

import numpy as np
import w3s2_campaign as campaign
from w3s2_grid import WEIGHT, Day, Study, model, optimize, read
from w3s2_one_centered import centered
from w3s2_price_swap import BASE, FRESH, D
from w3s2_review import verify

OUT = campaign.OUT / "farwest"
LOCAL = tuple(
    sorted(
        r["bus"]
        for r in read(D / "lmp/buses.csv")
        if r["bus"].startswith("1") and float(r["mean_settlement_lmp"]) < 13
    )
)
assert len(LOCAL) == 15 and BASE[7] == ["1041", 75, 0, 55.75]
OTHER = tuple(b for b in LOCAL if b != "1041")
W = WEIGHT / WEIGHT.sum()
PLACES = {"direct": ("1041",), "near": OTHER, "1061": ("1061",), "1025": ("1025",)}
LEVELS = {
    "direct": (0, 5, 10, 15, 20, 35, 50, 75, 100, 150, 250),
    "near": (5, 10, 15, 20, 35, 50, 75, 150),
    "1061": (10, 35, 75),
    "1025": (10, 35, 75),
}


def make_teams(f, old, label, amount, ratio=1.0, protection=55.75):
    teams = [deepcopy(BASE)] + deepcopy(f["teams"])
    teams[0][7][3] = protection
    candidates = []
    for j, t in enumerate(teams[1:], 1):
        assert all(b not in LOCAL and 0 <= p <= c - g for b, c, g, p in t)
        donor = [
            i
            for i, (b, c, g, p) in enumerate(t)
            if g == 0 and p == c and b[0] not in "13" and old["alphas"][j][i] == 1
        ]
        candidates.append((sum(t[i][1] for i in donor), j, donor))
    total, j, donor = max(candidates)
    if amount:
        assert total >= amount and 0 <= ratio <= 1
        t = teams[j]
        before = np.array([r[1:] for r in t]).sum(0)
        left = amount
        for i in sorted(donor, key=lambda i: -t[i][1]):
            size = min(left, t[i][1])
            t[i][1] -= size
            t[i][3] -= size
            left -= size
            if not left:
                break
        q = amount / len(PLACES[label])
        teams[j] = [r for r in t if r[1] > 0] + [
            [b, q, 0, ratio * q] for b in PLACES[label]
        ]
        assert np.allclose(
            before - np.array([0, 0, amount * (1 - ratio)]),
            np.array([r[1:] for r in teams[j]]).sum(0),
        )
    return teams, j


def solve(task):
    label, amount, i, ratio, power = task
    f = FRESH[i]
    old = json.loads(
        (D / "fresh_run" / ("north_1495__" + f["id"] + ".json")).read_text()
    )
    assert old["team"] == BASE
    folder = OUT / "cases"
    path = folder / f"{label}_{amount}_{ratio:g}_{power:g}_{f['id']}.json"
    teams, j = make_teams(f, old, label, amount, ratio, power)
    if path.exists():
        cache = json.loads(path.read_text())
        assert cache["rival"] == teams[j] and cache["team"] == teams[0]
        return "saved"
    days = {}

    def observe(s, a, day):
        with model("dispatch") as m:
            d = Day(s, m, day, a, alloc=False)
            optimize(m, [d])
            price = d.prices()
            ix = s.z.lines.index("b00043")
            du = np.zeros(24)
            for row, h, line in d.rows:
                mask = line == ix
                if mask.any():
                    np.add.at(du, h[mask], row.Pi[mask])
            assert np.all(d.flow[du < -1e-6, ix] > s.z.lim[ix] - 1e-4)
            same = s.bus == s.z.ix["1041"]
            assert np.allclose(price[:, same], price[:, 7:8])
            days[day] = (du, d.flow[:, ix], price[:, 7])
            return (
                price,
                d.power.X[:, : s.ns],
                d.soc.X[:, : s.ns],
                d.maxviol,
                m.ObjVal,
                np.unique(np.where(abs(d.flow) >= s.z.lim - 1e-4)[1]),
            )

    if amount or power != 55.75:
        with patch.object(campaign, "dispatch_day", observe):
            try:
                r = campaign.assess(teams, f["gaps"], verify_raw=True)
            except RuntimeError as e:
                if e.args[0][0] not in ("tie", "tie tolerance"):
                    raise
                with patch.object(campaign, "allocation", centered):
                    r = campaign.assess(teams, f["gaps"], verify_raw=True)
        r.update(team=teams[0], gaps=f["gaps"], options={"verify_raw": True})
    else:
        r = old
        s = Study(teams)
        for k in range(5):
            observe(s, np.concatenate(r["alphas"]), k)
    error, _ = verify(r)
    du, flow, price = np.hstack([np.asarray(days[k]) for k in range(5)])
    assert np.max(abs(price - np.array(r["price"])[:, 7])) < 1e-5
    aw = {
        b: c * a
        for (b, c, g, p), a in zip(teams[j], r["alphas"][j], strict=True)
        if b in LOCAL
    }
    got = sum(aw.values())
    site = r["site_awards"][7]
    data = {
        "profile": label,
        "mw": amount,
        "ratio": ratio,
        "power": power,
        "field": f["id"],
        "family": f["family"],
        "donor": j,
        "rival": teams[j],
        "team": teams[0],
        "rival_awards": aw,
        "rival_mw": got,
        "site": site,
        "lmp": W @ price,
        "paid": r["site_bills"][7] / (site * WEIGHT.sum()) if site > 1e-5 else None,
        "peak": price[109],
        "award": r["award"],
        "score_m": r["score"] / 1e6,
        "bill_m": r["bill"] / 1e6,
        "win": r["first"],
        "severe": r["severe"],
        "export_share": W @ (du < -1e-6),
        "import_share": W @ (du > 1e-6),
        "team_awards": r["site_awards"],
        "price": price.tolist(),
        "dual": du.tolist(),
        "flow": flow.tolist(),
        "purchase": np.array(r["purchases"])[:, 7].tolist(),
        "bill_error": error,
        "tie_gap": r["tie_gap"],
        "viol": r["max_viol"],
    }
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, allow_nan=False))
    tmp.replace(path)
    return f"rival {got:.2f}, 1041 {site:.2f}, LMP {data['lmp']:.2f}"


def run(tasks, workers):
    (OUT / "cases").mkdir(parents=True, exist_ok=True)
    start = monotonic()
    failures = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(solve, t): t for t in tasks}
        for k, ft in enumerate(as_completed(futures), 1):
            if ft.exception():
                failures.append(futures[ft])
                result = repr(ft.exception())
            else:
                result = ft.result()
            print(k, round(monotonic() - start, 1), futures[ft], result, flush=True)
    if failures:
        raise RuntimeError(failures)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("group", choices=["main", "other", "defense", "nearby", "refine"])
    cli.add_argument("--workers", type=int, default=7)
    args = cli.parse_args()
    if args.group == "main":
        tasks = [
            (label, x, i, 1, 55.75)
            for x in LEVELS["direct"]
            for label in ("direct", "near")
            if x in LEVELS[label]
            for i in range(14)
        ]
    elif args.group == "refine":
        tasks = [
            (label, 15, i, 1, 55.75) for label in ("direct", "near") for i in range(14)
        ]
    elif args.group == "nearby":
        tasks = [("near", 75, i, 1, 76) for i in range(14)]
    elif args.group == "other":
        tasks = [
            (label, x, i, 1, 55.75)
            for x in LEVELS["1061"]
            for label in ("1061", "1025")
            for i in range(7)
        ]
    else:
        tasks = [
            ("direct", x, i, ratio, power)
            for x, ratio, power in (
                (75, 1, 76),
                (75, 1, 75),
                (75, 0.75, 55.75),
                (35, 1, 76),
                (0, 1, 76),
            )
            for i in range(14)
        ]
    run(tasks, args.workers)
