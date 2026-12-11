"""Screen layouts quickly before the full-horizon, equipment-aware tournament."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from math import fsum

from w3s1_bus_screen import OUT, RULES, SCREEN_HOURS, PeriodScreen, replay_withdrawals, write_csv
from w3s1_campaign import rival_field


def aggregate(field):
    load = Counter()
    for team in field:
        for site in team:
            # The economics of small private generators are re-evaluated in exact runs.
            g = float(site["generator_capacity_mw"])
            c = float(site["connection_capacity_mw"])
            load[site["bus_id"]] += c if g < c else c - g
    return load


def screen(task):
    hour, cases = task
    model = PeriodScreen(hour, Counter())
    results = []
    for layout, rivals in cases:
        targets = dict(layout)
        background = Counter(rivals)
        background.update(targets)
        rates = model.price(background, targets)
        results.append(None if rates is None else fsum(rate*mw for rate, mw in zip(rates, targets.values()))/1500)
    return hour, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    candidates = json.loads((OUT / "layouts.json").read_text())
    candidates = [(*item, "E0") for item in candidates]
    seeds = [("L0", seed) for seed in range(100, 124)] if args.baseline else [
        ("L1", 301), ("L1", 302), ("L1", 303), ("L1", 304), ("L1", 305), ("L1", 306),
        ("L2", 301), ("L2", 302), ("L2", 303), ("L2", 304), ("L2", 305), ("L2", 306),
        ("L3", 301), ("L3", 302), ("L3", 303), ("L3", 304),
    ]
    if args.baseline:
        candidates = [candidate for candidate in candidates if candidate[1] in ("F2", "F3a", "F4", "control")][:40]
    fields = {}
    cases = []
    metadata = []
    for level, seed in seeds:
        for candidate in candidates:
            label, family, layout, _ = candidate
            biggest = min(layout, key=lambda item: (-item[1], item[0]))[0]
            key = level, seed, biggest if level in ("L2", "L3") else None
            if key not in fields:
                fields[key] = aggregate(rival_field(level, seed, candidate))
            cases.append((layout, fields[key]))
            metadata.append((label, family, level, seed))
    weights = json.loads(RULES.read_text())["period_weight_hours"]
    by_case = defaultdict(list)
    hours = SCREEN_HOURS if args.baseline else (1, 13, 25, 37, 61, 85, 97, 109)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for hour, values in pool.map(screen, ((hour, cases) for hour in hours)):
            for i, value in enumerate(values):
                if value is not None:
                    by_case[i].append((hour, value))
            print(f"Stress screen hour {hour} complete ({len(cases)} layout/field cases)", flush=True)
    rows = []
    for i, (label, family, level, seed) in enumerate(metadata):
        feasible = by_case[i]
        rows.append(dict(candidate=label, family=family, level=level, seed=seed, n_feasible=len(feasible),
                         n_hours=len(hours),
                         lmp=fsum(weights[h] * rate for h, rate in feasible) / fsum(weights[h] for h, _ in feasible)
                         if len(feasible) == len(hours) else ""))
    write_csv(OUT / ("baseline_feasibility.csv" if args.baseline else "stress_screen.csv"), rows)


if __name__ == "__main__":
    main()
