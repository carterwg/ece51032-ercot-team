"""Test an extra MW at the single-site 1:1 rival bids already in the 47 fields."""

from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy

from w3s2_battery_effect import FS, bid
from w3s2_battery_effect_report import checked
from w3s2_compare_194_report import audit
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case, write_csv
from w3s2_single_1501 import DEST, one

FOLDER = DEST / "other_sites"


def jobs():
    for f in FS:
        for j, rival in enumerate(f["teams"]):
            if len(rival) != 1 or rival[0][1:] != [1500, 0, 1500]:
                continue
            bus = rival[0][0]
            g = deepcopy(f)
            g["teams"][j] = one(bus)
            yield (
                (
                    f"add_one_r{j + 1}",
                    bid("eight", "1505"),
                    g,
                    str(FOLDER),
                    dict(OPTIONS, strict=True),
                ),
                f,
                j + 1,
                bus,
            )


def main():
    FOLDER.mkdir(exist_ok=True, parents=True)
    tasks = list(jobs())
    assert len(tasks) == 10
    results = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for ((n, t, g, *_), f, j, bus), v in zip(
            tasks, pool.map(worker, [a[0] for a in tasks]), strict=True
        ):
            print(g["id"], bus, v, flush=True)
            x = checked("eight", "1505", f)
            y, status = read_case(FOLDER, n, t, g)
            assert status == "ok"
            audit(y, t, g)
            row = {"scenario": f["id"], "rival": f"R{j}", "bus": bus}
            for k, r in [("old", x), ("new", y)]:
                row[k + "_rival_mw"] = r["awards"][j]
                row[k + "_eight_mw"] = r["award"]
                row[k + "_rival_minus_eight_m"] = (r["scores"][j] - r["score"]) / 1e6
            results.append(row)
    write_csv(DEST / "other_sites.csv", results)


if __name__ == "__main__":
    main()
