"""Build cross-region, cross-corridor, weighted and pocket layout shortlists."""

import argparse
from collections import Counter
from itertools import combinations
import json

import numpy as np

from w3s1_bus_screen import OUT, SIZES, read_csv
from w3s1_campaign import HISTORICAL


def shortlist(suffix="", prefix=""):
    data = {row["bus_id"]: row for row in read_csv(OUT / f"bus_metrics{suffix}.csv")}
    if suffix and (OUT / "crowd_metrics.csv").exists():
        for row in read_csv(OUT / "crowd_metrics.csv"):
            if row["bus_id"] in data:
                data[row["bus_id"]].update(row)
    host = {bus: float(row["hosting_mw"]) for bus, row in data.items()}
    area = {bus: row["area"] for bus, row in data.items()}
    corridor = {bus: row["corridor"] for bus, row in data.items()}
    features = np.load(OUT / f"corridor_correlations{suffix}.npz")
    index = {bus: i for i, bus in enumerate(features["buses"])}
    correlation = features["correlation"]

    def varied(buses, bus):
        return all(corridor[other] != corridor[bus] and correlation[index[other], index[bus]] < .5
                   for other in buses)

    def price(bus, size):
        eligible = [(n, float(data[bus][f"lmp_{n}"])) for n in SIZES if data[bus][f"lmp_{n}"]]
        if not eligible or host[bus] < 1.3 * size:
            return 5000
        if size in SIZES and not data[bus][f"lmp_{size}"]:
            return 5000
        return float(np.interp(size, *zip(*eligible)))

    def expected(bus, size):
        visibility = min(float(data[bus]["visible_awarded_mw"]) / 1500, 2)
        crowd = float(data[bus].get("crowd_penalty_per_mwh") or 0)
        return price(bus, size) + (0.08 + 0.12 * visibility) * crowd + 0.03 * visibility

    def top(size, key, per_group):
        counts = Counter()
        selected = []
        for bus in sorted(data, key=lambda bus: (expected(bus, size), -host[bus], bus)):
            group = key(bus)
            if expected(bus, size) >= 100 or counts[group] >= per_group:
                continue
            counts[group] += 1
            selected.append(bus)
        return selected

    def layout_score(layout):
        return sum(mw * expected(bus, mw) for bus, mw in layout)

    picks = []

    def add(family, layouts, count):
        for i, layout in enumerate(layouts[:count], 1):
            picks.append((f"{prefix}{family}-{i:02d}", family, sorted(layout)))

    singles = top(1500, area.get, 4)
    leading_areas = list(dict.fromkeys(area[bus] for bus in singles))
    chosen_singles = [next(bus for bus in singles if area[bus] == a) for a in leading_areas]
    chosen_singles += [bus for bus in singles if bus not in chosen_singles]
    add("F1", [((bus, 1500),) for bus in chosen_singles], 15)

    for family, count, size, areas, limit in (
        ("F2", 2, 750, 2, 10), ("F3a", 3, 500, 2, 20),
        ("F3b", 3, 500, 1, 5), ("F4", 5, 300, 3, 20),
    ):
        pool = top(size, corridor.get, 1)[:25 if count < 5 else 18]
        if family == "F3b":
            pool = top(size, corridor.get, 1)
        options = []
        for buses in combinations(pool, count):
            area_count = len({area[bus] for bus in buses})
            if (area_count != 1 if family == "F3b" else area_count < areas):
                continue
            if family != "F2" and not all(varied(buses[:i], bus) for i, bus in enumerate(buses)):
                continue
            layout = tuple((bus, size) for bus in buses)
            options.append(layout)
        # Cap the reuse of a single cheap anchor until alternate portfolios are represented.
        options.sort(key=layout_score)
        use = Counter()
        diverse = []
        for layout in options:
            if any(use[bus] >= max(2, limit // 3) for bus, _ in layout):
                continue
            use.update(bus for bus, _ in layout)
            diverse.append(layout)
            if len(diverse) == limit:
                break
        diverse += [layout for layout in options if layout not in diverse][:limit-len(diverse)]
        add(family, diverse, limit)

    pocket_pool = top(100, corridor.get, 2)
    swarm = {}
    for variant in range(32):
        selection = []
        rotation = pocket_pool[:variant][::-1]
        for bus in [*pocket_pool[variant:], *rotation]:
            if varied(selection, bus):
                selection.append(bus)
            if len(selection) == 15:
                break
        if len(selection) == 15 and len({area[bus] for bus in selection}) >= 4:
            layout = tuple(sorted((bus, 100) for bus in selection))
            swarm[layout] = layout_score(layout)
    add("F5", sorted(swarm, key=swarm.get), 10)

    weighted = {}
    anchors = list(dict.fromkeys([*top(1000, area.get, 2)[:12], *top(500, area.get, 2)[:10],
                                   *top(100, area.get, 2)[:8]]))
    for variant in range(15):
        pool = anchors[variant % 9:] + anchors[:variant % 9]
        pool = pool[:10] + top(100, corridor.get, 1)[variant:variant + 4]
        dp = {0: (0, ())}
        for bus in dict.fromkeys(pool):
            next_dp = dict(dp)
            for total, (cost, layout) in dp.items():
                for capacity in range(100, 1500-total+1, 100):
                    rate = expected(bus, capacity)
                    if rate >= 100:
                        continue
                    candidate_cost = cost + capacity * (rate + (0.2 * variant if capacity == 100 else 0))
                    if candidate_cost < next_dp.get(total + capacity, (float("inf"), ()))[0]:
                        next_dp[total+capacity] = candidate_cost, (*layout, (bus, capacity))
            dp = next_dp
        if 1500 in dp:
            layout = tuple(sorted(dp[1500][1]))
            weighted[layout] = layout_score(layout)
    for bus in top(1000, area.get, 1)[:5]:
        for share in (750, 1000, 1200, 1350):
            alternatives = [(other, 1500-share) for other in top(500, area.get, 1)
                            if area[other] != area[bus] and expected(other, 1500-share) < 100]
            if alternatives and expected(bus, share) < 100:
                layout = tuple(sorted(((bus, share), min(alternatives, key=lambda x: expected(*x)))))
                weighted[layout] = layout_score(layout)
    add("F6", sorted(weighted, key=weighted.get), 10)

    pockets = [bus for bus in pocket_pool if price(bus, 100) < 12]
    variants = []
    parents = sorted([p for p in picks if p[1] in ("F1", "F2", "F3a", "F4", "F6")],
                     key=lambda item: layout_score(item[2]))
    for _, _, parent in parents[:8]:
        anchor, original = max(parent, key=lambda site: (site[1], site[0]))
        for bus in pockets:
            if bus not in dict(parent) and original > 100:
                layout = tuple(sorted([(b, mw-100 if b == anchor else mw) for b, mw in parent] + [(bus, 100)]))
                if layout not in variants:
                    variants.append(layout)
    add("F7", variants, 10)
    existing = {tuple(sorted(layout)) for _, _, layout in picks}
    picks += [(name, family, layout) for name, family, layout in HISTORICAL
              if not prefix and tuple(sorted(layout)) not in existing and name not in ("single-1047", "single-3038")]
    return picks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suffix", default="")
    parser.add_argument("--prefix", default="")
    args = parser.parse_args()
    suffix = args.suffix
    picks = shortlist(suffix=suffix, prefix=args.prefix)
    for key in Counter(family for _, family, _ in picks):
        print(key, sum(family == key for _, family, _ in picks))
    (OUT / f"layouts{suffix}.json").write_text(json.dumps(picks, indent=2))
    (OUT / f"screen_candidates{suffix}.json").write_text(json.dumps([
        (*pick, modifier) for pick in picks for modifier in ("E0", "E1", "E5")
    ]))
    (OUT / f"screen_fields{suffix}.json").write_text(json.dumps([("L0", n) for n in range(5)]))


if __name__ == "__main__":
    main()
