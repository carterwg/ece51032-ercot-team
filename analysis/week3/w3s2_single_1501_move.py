"""Check whether putting every site above the 6161 ratio prevents the two +1 MW losses."""

from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal

from w3s2_battery_effect_report import checked
from w3s2_compare_194_report import audit, outcome
from w3s2_rebalance import worker
from w3s2_results import EPS, read_case, write_csv
from w3s2_single_1501 import BUS, DEST, FS, job, result


def move(f, fixed=False):
    n, t, g, p, opt = job(BUS, "1505", f)
    for row in t:
        if row[0] == "1047":
            assert row[3] == 200.4
            row[3] = 200.3
        if row[0] == "2113":
            assert row[3] == 300.1325
            row[3] = 300.2325
    assert sum(Decimal(str(row[3])) for row in t) == 1505
    assert all(row[3] / row[1] > 1501 / 1500 for row in t)
    if fixed:
        return n + "_move01_fixed", t, f, p, opt
    return n + "_move01", t, g, p, opt


def main():
    jobs = [move(f, fixed) for f in FS for fixed in (False, True)]
    pending = [t for t in jobs if read_case(DEST, *t[:3])[1] != "ok"]
    with ProcessPoolExecutor(max_workers=7) as ex:
        for i, v in enumerate(ex.map(worker, pending), 1):
            print(i, v, flush=True)
    data = []
    unchanged = []
    for orig, (n, t, f, _, _) in zip(FS, jobs[1::2], strict=True):
        r, status = read_case(DEST, n, t, f)
        assert status == "ok" and orig == f
        audit(r, t, f)
        row = {"scenario": orig["id"]}
        for label, x in (("before", checked("eight", "1505", orig)), ("after", r)):
            row.update({label + "_" + k: v for k, v in outcome(x, 0).items()})
        unchanged.append(row)
    write_csv(DEST / "move_01_fixed.csv", unchanged)
    for orig, (n, t, f, _, _) in zip(FS, jobs[::2], strict=True):
        r, status = read_case(DEST, n, t, f)
        assert status == "ok"
        audit(r, t, f)
        prev = result(BUS, "1505", orig)
        j = f["nearest"] + 1
        assert f["gaps"][j - 1] == 0
        row = {"scenario": orig["id"]}
        for label, x in (("before", prev), ("after", r)):
            row.update(
                {
                    label + "_eight_mw": x["award"],
                    label + "_eight_first": outcome(x, 0)["cumulative_win"],
                    label + "_eight_score_m": x["score"] / 1e6,
                    label + "_single_mw": x["awards"][j],
                    label + "_2113_mw": x["site_awards"][
                        next(i for i, b in enumerate(t) if b[0] == "2113")
                    ],
                    label + "_single_minus_eight_m": (x["scores"][j] - x["score"])
                    / 1e6,
                    label + "_single_beats_eight": int(
                        x["scores"][j] > x["score"] + EPS
                    ),
                }
            )
        data.append(row)
    write_csv(DEST / "move_01.csv", data)


if __name__ == "__main__":
    main()
