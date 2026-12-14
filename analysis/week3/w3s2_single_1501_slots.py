"""Rotate which of the nine original bids the 6161 rival replaces in five custom fields."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy

from w3s2_compare_194_report import audit, outcome
from w3s2_rebalance import worker
from w3s2_results import EPS, read_case, write_csv
from w3s2_single_1501 import BUS, DEST, FS, job


def build(f, j):
    g = deepcopy(f)
    i = f["nearest"]
    g["nearest"] = j
    g["gaps"][j], g["gaps"][i] = g["gaps"][i], g["gaps"][j]
    if i == j:
        return job(BUS, "1505", f)
    name, t, h, _, opt = job(BUS, "1505", g)
    return name + f"_replace{j + 1}", t, h, str(DEST / "slots"), opt


def main():
    (DEST / "slots").mkdir(exist_ok=True)
    tests = [(build(f, j), j + 1) for f in FS[42:] for j in range(9)]
    pending = [
        job
        for job, _ in tests
        if read_case(DEST / "slots" if "_replace" in job[0] else DEST, *job[:3])[1]
        != "ok"
    ]
    with ProcessPoolExecutor(max_workers=4) as ex:
        tasks = {ex.submit(worker, t): t for t in pending}
        for i, fut in enumerate(as_completed(tasks), 1):
            print(i, tasks[fut][0], tasks[fut][2]["id"], fut.result(), flush=True)
    rows = []
    for (n, t, f, p, _), j in tests:
        r, status = read_case(DEST / "slots" if "_replace" in n else DEST, n, t, f)
        assert status == "ok" and f["gaps"][j - 1] == 0
        audit(r, t, f)
        rows.append(
            {
                "scenario": f["id"],
                "slot": j,
                "original_test": int("_replace" not in n),
                "eight_mw": r["award"],
                "single_mw": r["awards"][j],
                "single_minus_eight_m": (r["scores"][j] - r["score"]) / 1e6,
                "single_beats_eight": int(r["scores"][j] > r["score"] + EPS),
                "single_first": outcome(r, j)["cumulative_win"],
                "eight_first": r["first"],
            }
        )
    write_csv(DEST / "slot_checks.csv", rows)


if __name__ == "__main__":
    main()
