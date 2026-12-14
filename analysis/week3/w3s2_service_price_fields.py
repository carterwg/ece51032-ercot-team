"""Test price consistency against fixed original rival fields, one layout at a time."""

import random
from concurrent.futures import ProcessPoolExecutor, as_completed
from time import monotonic

from w3s2_battery_effect_report import checked
from w3s2_compare_194_report import audit
from w3s2_rebalance import OPTIONS, worker
from w3s2_results import read_case, write_csv
from w3s2_service_price import DEST, EIGHT, FS, layout, measure, read
from w3s2_single_1501 import result

SCENARIOS = FS[:-1]
assert len(SCENARIOS) == 46 and FS[-1]["id"] == "live_05_extra"
assert all(
    p <= c - g + 1e-7 for f in SCENARIOS for team in f["teams"] for b, c, g, p in team
)
FOLDER = DEST / "matched"
SEED = 51032


def eligible():
    return sorted(
        (float(r["paid"]), r["bus"])
        for r in read(DEST / "no_rivals.csv")
        if r["bus"].isdigit() and r["status"] == "full" and r["battery"] == "1505"
    )


def schedule():
    options = eligible()
    best = options[0][1]
    draws = random.Random(SEED).sample(
        sorted(bus for _, bus in options), len(SCENARIOS)
    )
    for f, bus in zip(SCENARIOS, draws, strict=True):
        yield (
            f,
            {"distributed": EIGHT, "lowest_solo": best, "week2": "6161", "random": bus},
        )


def build(f, b):
    return "single_" + b, layout(b, 1505), f, str(FOLDER), dict(OPTIONS, strict=True)


def collect(row, f, label, b, power=1505):
    t = layout(b, power)
    audit(row, t, f)
    assert row["options"]["strict"] and row["hours"] == 120 and row["max_viol"] <= 1e-5
    values = (
        measure(t, row["price"], row["purchases"], row["site_awards"], row["bill"])
        if row["award"] > 1e-5
        else {"mw": row["award"], "paid": None, "load_weighted_lmp": None, "bill_m": 0}
    )
    return {
        "scenario": f["id"],
        "family": f["family"],
        "plan": label,
        "bus": b,
        "battery_requested": power,
        "full": int(row["full"]),
        **values,
    }


def summarize():
    data = []
    for f, group in schedule():
        for label, b in group.items():
            if b == EIGHT:
                row = checked("eight", "1505", f)
            else:
                n, t, *_ = build(f, b)
                row, status = read_case(FOLDER, n, t, f)
                assert status == "ok", (b, f["id"], status)
            data.append(collect(row, f, label, b))
        data.append(collect(result("6161", "switch", f), f, "week2_1501", "6161", 1501))
    write_csv(DEST / "matched_prices.csv", data)


def run():
    FOLDER.mkdir(parents=True, exist_ok=True)
    jobs = []
    for f, group in schedule():
        for b in dict.fromkeys(group.values()):
            if b != EIGHT:
                args = build(f, b)
                if read_case(FOLDER, *args[:3])[1] != "ok":
                    jobs.append(args)
    print("Running", len(jobs), "jobs", flush=True)
    start = monotonic()
    with ProcessPoolExecutor(max_workers=7) as ex:
        tasks = {ex.submit(worker, arg): arg for arg in jobs}
        for i, ft in enumerate(as_completed(tasks), 1):
            arg = tasks[ft]
            print(
                i,
                round(monotonic() - start, 1),
                arg[0],
                arg[2]["id"],
                ft.result(),
                flush=True,
            )
    summarize()


if __name__ == "__main__":
    run()
