"""Strict, resumable W3S2 replays for MIQP proposals against identical rivals.

From the team repository with PYTHONPATH=analysis/week3:ercot-connection-game/src:
  .venv/bin/python analysis/week3/w3s2_miqp_eval.py run --bids v1 v2 --ids 196 201 --workers 6 --tag short
  .venv/bin/python analysis/week3/w3s2_miqp_eval.py summarize --bids base v1
Each ID selects one fixed set of nine rivals. Each completed simulation tests all
120 hours. Summaries of unfinished jobs explicitly identify incomplete panels.
"""

import argparse
import json
import math
import re
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from statistics import fmean, median
from time import monotonic

from w3s2_battery_effect_report import checked
from w3s2_compare_194_report import audit
from w3s2_copy1505 import BY_ID, OURS, OUT
from w3s2_live_report import HOURS, PACK, VALUE
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import EPS, ranking, read_case, write_csv
from w3s2_service_price import measure

ROOT = OUT / "miqp"
CASES = ROOT / "cases"
OPTS = dict(OPTIONS, strict=True)
BASE = "base"


def plans(names):
    path = ROOT / "bids.json"
    all_bids = json.loads(path.read_text()) if path.exists() else {}
    if BASE in all_bids and all_bids[BASE] != OURS:
        raise ValueError("'base' is reserved for the original 1,505 MW bid")
    all_bids[BASE] = OURS
    chosen = {BASE: OURS}
    for name in names or all_bids:
        if (
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.+-]*", name)
            or name not in all_bids
        ):
            raise ValueError(f"Unknown or invalid bid key {name!r}")
        t = all_bids[name]
        if not t or sum(c for _, c, _, _ in t) != 1500:
            raise ValueError(f"{name} must total exactly 1500 MW")
        for bus, c, g, p in t:
            if (
                not isinstance(bus, str)
                or not bus.isdigit()
                or not c > 0
                or g != 0
                or not p > 0
                or not math.isfinite(p)
            ):
                raise ValueError(f"Invalid battery-only bid in {name} at {bus}")
            if bus in {"5358", "6292", "6197"} and p > c:
                raise ValueError(
                    f"Existing audit does not accept above-load batteries at prior bus {bus}"
                )
        chosen[name] = t
    return chosen


def cached(name, t, i):
    if name == BASE:
        return checked("eight", "1505", BY_ID[i]), "ok"
    r, status = read_case(CASES, name, t, BY_ID[i])
    if status == "ok" and r["options"] != OPTS:
        return None, "options mismatch"
    return r, status


def run(bids, ids, workers, seconds=None):
    """Keep a bounded queue so a time limit only has to drain active jobs."""
    CASES.mkdir(exist_ok=True, parents=True)
    jobs = [
        (n, t, BY_ID[i], str(CASES), OPTS)
        for i in ids
        for n, t in bids.items()
        if n != BASE and cached(n, t, i)[1] != "ok"
    ]
    print("New 120-hour solves", len(jobs), flush=True)
    if not jobs:
        return
    start = monotonic()
    todo = iter(jobs)
    pending = {}
    done = 0
    with ProcessPoolExecutor(max_workers=workers) as ex:
        while True:
            while len(pending) < workers and (
                seconds is None or monotonic() - start < seconds
            ):
                job = next(todo, None)
                if job is None:
                    break
                pending[ex.submit(worker, job)] = (job[0], job[2]["id"])
            if not pending:
                break
            ready, _ = wait(pending, return_when=FIRST_COMPLETED)
            for ft in ready:
                name, sid = pending.pop(ft)
                done += 1
                result = ft.result()
                print(
                    f"{done}/{len(jobs)} {monotonic() - start:.1f}s",
                    name,
                    sid,
                    result,
                    flush=True,
                )
    if done < len(jobs):
        print(
            f"Time limit reached. {len(jobs) - done} unscheduled jobs can be resumed.",
            flush=True,
        )


def metrics(r):
    """Use billed purchases for price per MWh and flat site demand for average LMP."""
    if r["award"] <= 1e-8:
        return None, None
    prices = measure(r["team"], r["price"], r["purchases"], r["site_awards"], r["bill"])
    paid = r["bill"] / (r["award"] * sum(HOURS))
    assert abs(prices["paid"] - paid) * r["award"] * sum(HOURS) < 3
    return paid, prices["load_weighted_lmp"]


def compare(name, i, t, r, base):
    f = BY_ID[i]
    assert f["gaps"][f["nearest"]] == min(f["gaps"]) == 0 and len(f["teams"]) == 9
    assert r["options"] == base["options"] == OPTS and r["hours"] == 120
    assert r["field"] == f["id"] == base["field"]
    bill_error = audit(r, t, f)
    overall = ranking(r["scores"], f["gaps"])
    this_round = ranking(r["scores"], [0] * 9)
    base_round = ranking(base["scores"], [0] * 9)
    assert abs(overall["margin"] - r["margin"]) <= EPS
    assert (
        abs(r["score"] - r["scores"][0]) <= EPS
        and abs(r["award"] - r["awards"][0]) < 1e-6
    )
    paid, lmp = metrics(r)
    bp, blmp = metrics(base)
    d_mw = r["award"] - base["award"]
    bill_saving = base["bill"] - r["bill"]
    pack_saving = (base["battery"] - r["battery"]) * PACK
    delta = r["score"] - base["score"]
    assert abs(d_mw * VALUE + bill_saving + pack_saving - delta) <= EPS
    rival = overall["leader_rival"]
    return {
        "bid": name,
        "id": i,
        "scenario": f["id"],
        "family": f["family"],
        "sites": len(t),
        "battery_mw": math.fsum(x[3] for x in t),
        "award_mw": r["award"],
        "base_mw": base["award"],
        "delta_mw": d_mw,
        "full": int(r["full"]),
        "base_full": int(base["full"]),
        "both_full": int(r["full"] and base["full"]),
        "awarded_battery_mw": r["battery"],
        "cuts_mw": " ".join(
            f"{x[0]}={x[1] - v:.4f}"
            for x, v in zip(t, r["site_awards"], strict=True)
            if x[1] - v > 1e-6
        ),
        "overall_rank": r["rank"],
        "base_rank": base["rank"],
        "overall_win": overall["win"],
        "base_win": base["first"],
        "shared_first": overall["tied_first"],
        "round_rank": this_round["rank_best"],
        "round_win": this_round["win"],
        "base_round_win": base_round["win"],
        "severe": overall["severe"],
        "base_severe": base["severe"],
        "leader_rival": f"R{rival}",
        "leader_award_mw": r["awards"][rival],
        "leader_prior_deficit_m": f["gaps"][rival - 1] / 1e6,
        "round_margin_m": this_round["margin"] / 1e6,
        "overall_margin_m": overall["margin"] / 1e6,
        "base_margin_m": base["margin"] / 1e6,
        "delta_margin_m": (overall["margin"] - base["margin"]) / 1e6,
        "score_m": r["score"] / 1e6,
        "base_score_m": base["score"] / 1e6,
        "delta_score_m": delta / 1e6,
        "higher_score": int(delta > EPS),
        "lower_score": int(delta < -EPS),
        "load_change_m": d_mw * VALUE / 1e6,
        "battery_saving_m": pack_saving / 1e6,
        "bill_m": r["bill"] / 1e6,
        "base_bill_m": base["bill"] / 1e6,
        "bill_saving_m": bill_saving / 1e6,
        "paid": paid,
        "base_paid": bp,
        "paid_saving": bp - paid if paid is not None else None,
        "lmp": lmp,
        "base_lmp": blmp,
        "lmp_saving": blmp - lmp if lmp is not None else None,
        "max_violation": r["max_viol"],
        "tie_gap": r["tie_gap"],
        "bill_error_dollars": bill_error,
        "margin_factor": r["margin_factor"],
    }


def totals(name, rows, missing):
    out = {
        "bid": name,
        "n": len(rows),
        "unresolved": len(missing),
        "missing_ids": " ".join(map(str, missing)),
    }
    if not rows:
        return out

    def count(key):
        return sum(r[key] for r in rows)

    def avg(key, group=rows):
        vals = [r[key] for r in group if r[key] is not None]
        return fmean(vals) if vals else None

    def ids(pred):
        return " ".join(str(r["id"]) for r in rows if pred(r))

    common = [r for r in rows if r["both_full"]]
    lower = [r for r in rows if r["lower_score"]]
    wins = count("overall_win")
    severe = count("severe")
    out.update(
        {
            "sites": rows[0]["sites"],
            "battery_mw": rows[0]["battery_mw"],
            "overall_wins": wins,
            "base_wins": count("base_win"),
            "ties_for_first": count("shared_first"),
            "round_wins": count("round_win"),
            "base_round_wins": count("base_round_win"),
            "severe": severe,
            "wins_less_twice_severe": wins - 2 * severe,
            "delta_risk": wins
            - 2 * severe
            - count("base_win")
            + 2 * count("base_severe"),
            "full": count("full"),
            "base_full": count("base_full"),
            "avg_mw": avg("award_mw"),
            "min_mw": min(r["award_mw"] for r in rows),
            "mean_delta_mw": avg("delta_mw"),
            "higher_score": count("higher_score"),
            "lower_score": len(lower),
            "mean_score_b": avg("score_m") / 1000,
            "mean_delta_m": avg("delta_score_m"),
            "median_delta_m": median(r["delta_score_m"] for r in rows),
            "min_delta_m": min(r["delta_score_m"] for r in rows),
            "mean_negative_m": avg("delta_score_m", lower),
            "mean_load_change_m": avg("load_change_m"),
            "mean_battery_saving_m": avg("battery_saving_m"),
            "mean_bill_m": avg("bill_m"),
            "mean_bill_saving_m": avg("bill_saving_m"),
            "mean_paid": avg("paid"),
            "mean_lmp": avg("lmp"),
            "both_full": len(common),
            "both_full_paid": avg("paid", common),
            "both_full_base_paid": avg("base_paid", common),
            "both_full_paid_saving": avg("paid_saving", common),
            "both_full_lmp_saving": avg("lmp_saving", common),
            "both_full_bill_saving_m": avg("bill_saving_m", common),
            "both_full_delta_m": avg("delta_score_m", common),
            "mean_margin_m": avg("overall_margin_m"),
            "mean_delta_margin_m": avg("delta_margin_m"),
            "worst_margin_m": min(r["overall_margin_m"] for r in rows),
            "mean_bottom_10pct_margin_m": fmean(
                sorted(r["overall_margin_m"] for r in rows)[: math.ceil(len(rows) / 10)]
            ),
            "worst_rank": max(r["overall_rank"] for r in rows),
            "wins_added": ids(lambda r: r["overall_win"] > r["base_win"]),
            "wins_lost": ids(lambda r: r["overall_win"] < r["base_win"]),
            "full_added": ids(lambda r: r["full"] > r["base_full"]),
            "full_lost": ids(lambda r: r["full"] < r["base_full"]),
            "loss_ids": ids(lambda r: not r["overall_win"]),
            "max_violation": max(r["max_violation"] for r in rows),
            "max_bill_error_dollars": max(r["bill_error_dollars"] for r in rows),
        }
    )
    return out


def summarize(bids, ids, tag=""):
    baseline = {i: cached(BASE, OURS, i)[0] for i in ids}
    summary = []
    details = []
    prefix = tag + "_" if tag else ""
    for name, t in bids.items():
        rows = []
        missing = []
        for i in ids:
            r, status = (baseline[i], "ok") if name == BASE else cached(name, t, i)
            if status != "ok":
                missing.append(i)
                if status != "missing":
                    print(name, i, status, flush=True)
                continue
            rows.append(compare(name, i, t, r, baseline[i]))
        s = totals(name, rows, missing)
        summary.append(s)
        details.extend(rows)
        if rows:
            print(
                f"{name} n={s['n']}/{len(ids)} overall={s['overall_wins']} round={s['round_wins']} severe={s['severe']} full={s['full']} MW={s['avg_mw']:.2f} higher={s['higher_score']} scoreDeltaM={s['mean_delta_m']:+.2f} commonFullBillSavingM={s['both_full_bill_saving_m']} added=[{s['wins_added']}] lost=[{s['wins_lost']}]",
                flush=True,
            )
        else:
            print(f"{name} no completed jobs", flush=True)
    ROOT.mkdir(parents=True, exist_ok=True)
    write_csv(ROOT / (prefix + "details.csv"), details)
    write_csv(ROOT / (prefix + "summary.csv"), summary)
    return summary, details


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("run", "summarize"))
    cli.add_argument("--bids", nargs="+")
    cli.add_argument(
        "--ids", type=int, nargs="+", choices=sorted(BY_ID), default=list(BY_ID)
    )
    cli.add_argument("--workers", type=int, default=6)
    cli.add_argument(
        "--seconds",
        type=float,
        help="Stop scheduling new jobs after this many seconds, then drain active jobs",
    )
    cli.add_argument("--tag", default="")
    args = cli.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_.+-]*", args.tag):
        cli.error("Invalid output tag")
    if args.workers < 1 or (args.seconds is not None and args.seconds < 0):
        cli.error("Use positive workers and a nonnegative scheduling budget")
    ids = list(dict.fromkeys(args.ids))
    bids = plans(args.bids)
    if args.action == "run":
        run(bids, ids, args.workers, args.seconds)
    summary, _ = summarize(bids, ids, args.tag)
    if args.action == "run" and any(s["unresolved"] for s in summary):
        raise SystemExit(
            "Some jobs are unresolved. Resume the same command or check errors."
        )


if __name__ == "__main__":
    main()
