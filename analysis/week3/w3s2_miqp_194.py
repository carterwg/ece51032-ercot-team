"""Reproduce the 194 comparison with the exact MIQP files and the original R6."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from unittest.mock import patch

import w3s2_copy1505_group as sym
from w3s2_compare_194 import FIVE, SOURCE, together
from w3s2_compare_194_checks import tests
from w3s2_compare_194_report import audit
from w3s2_copy1505 import BY_ID, field
from w3s2_grid import read
from w3s2_miqp_eval import OPTS, ROOT, cached, plans
from w3s2_rebalance import worker
from w3s2_results import read_case, write_csv

DIR = ROOT / "rival194"
NAMES = ["balance_bill_regret5", "balance_bill_regret1"]
BIDS = plans(NAMES)


def scenarios(t):
    assert (
        BY_ID[194] == SOURCE and SOURCE["nearest"] == 1 and SOURCE["teams"][5] == FIVE
    )
    yield "original", SOURCE, 6
    for k, p in [("old_copy", "copy"), ("old_at_100pct", "cap")]:
        yield k, field(194, 1, p), 6
    for k in ("new_copy", "new_at_100pct"):
        f = deepcopy(SOURCE)
        f["teams"][1] = t if k == "new_copy" else [[b, c, 0, c] for b, c, g, p in t]
        yield k, f, 6
    yield "184_inserted", *together(BY_ID[184])
    yield "pair", *next(iter(tests()))[2:]


def task(name, kind):
    t = BIDS[name]
    f, j = next((f, j) for k, f, j in scenarios(t) if k == kind)
    assert f["teams"][j - 1] == FIVE
    key = f"{len(t)}sites_{kind}"
    if kind == "original":
        r, state = cached(name, t, 194)
    else:
        arg = (key, t, f, str(DIR), OPTS)
        if kind == "new_copy":
            with patch.multiple(sym, OURS=t, CHECK=DIR):
                res = sym.solve(arg)
        else:
            res = worker(arg)
        if isinstance(res, str):
            raise ValueError(res)
        r, state = read_case(DIR, key, t, f)
    assert state == "ok" and r["hours"] == 120 and r["options"] == OPTS
    audit(r, t, f)
    return summarize(t, kind, r, f, j)


def run():
    DIR.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        t = BIDS[name]
        assert [
            [
                r["bus_id"],
                float(r["connection_capacity_mw"]),
                float(r["generator_capacity_mw"]),
                float(r["storage_power_mw"]),
            ]
            for r in read(ROOT / name / "team07_week3_sub2.csv")
        ] == t
    jobs = [(name, k) for k, _, _ in scenarios(BIDS[NAMES[0]]) for name in NAMES]
    rows = {}
    with ProcessPoolExecutor(max_workers=5) as pool:
        fs = {pool.submit(task, *i): i for i in jobs}
        for done in as_completed(fs):
            i = fs[done]
            if done.exception() is not None:
                print("ERROR", i, repr(done.exception()), flush=True)
                continue
            rows[i] = done.result()
            print(i, rows[i], flush=True)
    write_csv(DIR / "comparison.csv", [rows[i] for i in jobs if i in rows])
    assert len(jobs) == len(rows)


def summarize(t, kind, r, f, j):
    score = r["scores"].copy()
    adj = [v - g for v, g in zip(score, [0] + f["gaps"], strict=True)]
    if kind == "new_copy":
        assert abs(r["awards"][0] - r["awards"][2]) < 1e-6
        assert abs(score[0] - score[2]) < 2e6
        score[0] = score[2] = adj[0] = adj[2] = (score[0] + score[2]) / 2

    def pos(v, k=0):
        return 1 + sum(x > v[k] + 0.01 for x in v)

    assert r["max_viol"] < 1e-5
    return {
        "sites": len(t),
        "test": kind,
        "scenario": f["id"],
        "five_slot": f"R{j}",
        "our_mw": r["awards"][0],
        "five_mw": r["awards"][j],
        "our_round_m": score[0] / 1e6,
        "five_round_m": score[j] / 1e6,
        "vs_five_m": (score[0] - score[j]) / 1e6,
        "our_round_rank": pos(score),
        "five_round_rank": pos(score, j),
        "our_overall_rank": pos(adj),
        "five_overall_rank": pos(adj, j),
        "tied_at_our_rank": sum(abs(x - adj[0]) <= 0.01 for x in adj),
        "overall_winners": " ".join(
            "us" if i == 0 else f"R{i}" for i in range(len(score)) if pos(adj, i) == 1
        ),
        "vs_five_overall_m": (adj[0] - adj[j]) / 1e6,
        "round_margin_m": (score[0] - max(score[1:])) / 1e6,
        "overall_margin_m": (adj[0] - max(adj[1:])) / 1e6,
        "our_bill_m": r["bills"][0] / 1e6,
        "five_bill_m": r["bills"][j] / 1e6,
        "five_battery_mw": sum(
            x[3] * a for x, a in zip(FIVE, r["alphas"][j], strict=True)
        ),
        "five_cuts_mw": " ".join(
            f"{s[0]}={s[1] * (1 - a):.3f}"
            for s, a in zip(FIVE, r["alphas"][j], strict=True)
            if a < 0.999999
        ),
        "our_cuts_mw": " ".join(
            f"{s[0]}={s[1] * (1 - a):.3f}"
            for s, a in zip(t, r["alphas"][0], strict=True)
            if a < 0.999999
        ),
    }


if __name__ == "__main__":
    run()
