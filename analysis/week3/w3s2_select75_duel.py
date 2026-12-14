"""Optional separate contest. Put a 75% trial and the 1505 original into one market."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from statistics import fmean
from time import monotonic

from w3s2_compare_194_report import audit, outcome
from w3s2_copy1505 import OPTIONS, OURS, field, worker
from w3s2_results import EPS, read_case, write_csv
from w3s2_select75 import BUSES, BY_ID, ORDER, ROOT, label, plan

DEST = ROOT / "duel"


def job(mask, i):
    f = field(i, 1)
    assert f["nearest"] == BY_ID[i]["nearest"] and f["gaps"][f["nearest"]] == 0
    assert f["teams"][f["nearest"]] == OURS
    return ("reduced" + str(mask), plan(mask), f, str(DEST), dict(OPTIONS, strict=True))


def collect(mask):
    rows = []
    for i in sorted(ORDER):
        name, t, f, *_ = job(mask, i)
        r, status = read_case(DEST, name, t, f)
        assert status == "ok", (i, status)
        assert r["hours"] == 120 and r["options"]["strict"]
        audit(r, t, f)
        rival = 1 + f["nearest"]
        new, old = outcome(r, 0), outcome(r, rival)
        ds = r["scores"][0] - r["scores"][rival]
        rows.append(
            dict(
                scenario=f["id"],
                reduced_sites=label(mask),
                baseline_id="R" + str(rival),
                reduced_mw=new["mw"],
                original_mw=old["mw"],
                reduced_score_m=new["score_m"],
                original_score_m=old["score_m"],
                delta_m=ds / 1e6,
                reduced_beats_original=int(ds > EPS),
                original_beats_reduced=int(ds < -EPS),
                reduced_first=new["cumulative_win"],
                original_first=old["cumulative_win"],
                reduced_rank=new["cumulative_rank"],
                original_rank=old["cumulative_rank"],
                reduced_round_rank=new["round_rank"],
                original_round_rank=old["round_rank"],
                **{
                    "advantage_mw_" + b: site[1]
                    * (r["alphas"][0][k] - r["alphas"][rival][k])
                    for k, (b, site) in enumerate(zip(BUSES, t, strict=True))
                },
            )
        )
    write_csv(ROOT / ("duel_" + label(mask) + ".csv"), rows)
    print(
        label(mask),
        "higher/lower, first reduced/original",
        *(
            sum(r[key] for r in rows)
            for key in (
                "reduced_beats_original",
                "original_beats_reduced",
                "reduced_first",
                "original_first",
            )
        ),
        "delta $M",
        fmean(r["delta_m"] for r in rows),
        "closest $M",
        min(abs(r["delta_m"]) for r in rows),
    )
    return rows


def run(mask, workers):
    DEST.mkdir(exist_ok=True)
    start = monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tasks = {
            pool.submit(worker, job(mask, i)): i
            for i in ORDER
            if read_case(DEST, *job(mask, i)[:3])[1] != "ok"
        }
        for n, ft in enumerate(as_completed(tasks), 1):
            print(n, round(monotonic() - start, 2), tasks[ft], ft.result(), flush=True)
    collect(mask)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mask", type=int)
    cli.add_argument("--workers", type=int, default=6)
    args = cli.parse_args()
    run(args.mask, args.workers)
