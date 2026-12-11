"""Read-only inputs and output locations for the W3S1 study."""
import csv
import json
import os
from collections import Counter
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[3]
MAIN = Path(os.environ.get("W3S1_MAIN", ROOT.parent / "ece51032-ercot-team")).resolve()
OUT = ROOT / "runs/w3s1-miqp"
BRUTE = MAIN / "runs/w3s1-bruteforce"
HEAD = MAIN / "runs/w3s1-headtohead"
GAME = ROOT / "ercot-connection-game"
RELEASE = GAME / "data/teaching/game_release_representative_v1.json"
RULES = GAME / "data/teaching/dispatch_scoring_rules_representative_v1.json"
TEAM_RELEASE = ROOT / "configs/rounds/finalized_release_500mw.json"
TEAM_RULES = ROOT / "configs/scoring/dispatch_scoring_rules_500mw.json"
ARTIFACT = GAME / json.loads(RELEASE.read_text())["scenario_package"]
HOURS, TOTAL, DELTA, MIN_SITE = 120, 1500, 25, 50
TEAM = "team07"
A = (("5358", 850), ("6292", 450), ("6197", 200))
B = (("5358", 750), ("7209", 400), ("6197", 350))
HEADER = ("team_id", "site_id", "bus_id", "connection_capacity_mw", "generator_capacity_mw",
          "storage_power_mw", "storage_energy_mwh")


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def layout_key(layout):
    return tuple(sorted((str(b), int(m)) for b, m in layout if m))


def write_bid(path, layout):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(HEADER)
        for i, (bus, mw) in enumerate(sorted(layout, key=lambda pair: (-pair[1], pair[0])), 1):
            writer.writerow((TEAM, f"w3-s1-{i:04d}", bus, mw, 0, 0, 0))


def fields():
    """All specified fixed fields, with prospective weights before the A1 screen."""
    manifest = read_csv(HEAD / "field_manifest.csv")
    l1_ids = {f"L1-{seed}" for seed in (301, 302, 305, 310, 311, 313)}
    selected = [(row["field_id"], row["level"], HEAD / "fields" / row["field_id"])
                for row in manifest if row["field_id"] == "L0-0"
                or row["field_id"] in l1_ids or row["level"] == "C1"]
    # No copier folder in the head-to-head manifest. The immediately preceding
    # campaign has these unchanged, explicit full-bid-copy definitions.
    selected += [(p.name, "C1", p) for p in sorted((BRUTE / "fields").glob("*full-bid-copies"))]
    counts = Counter(group for _, group, _ in selected)
    assert counts["L0"] == 1 and counts["L1"] == 6 and counts["C1"] >= 15
    mass = {"L0": .25, "L1": .45, "C1": .30}
    return {name: dict(group=group, path=path, prior=mass[group] / counts[group])
            for name, group, path in selected}


def rival_files(field):
    files = sorted(field.glob("team-*.csv"))
    if len(files) != 9:
        raise ValueError(f"{field}: expected nine rival CSVs, got {len(files)}")
    return files


def rival_start():
    totals = Counter()
    for path in rival_files(HEAD / "fields/L0-0"):
        for row in read_csv(path):
            if row["team_id"] == "rival-09":
                totals[row["bus_id"]] += int(float(row["connection_capacity_mw"]))
    assert len(totals) == 15 and totals.total() == TOTAL
    return layout_key(totals.items())


def candidate_buses():
    rows = read_csv(BRUTE / "bus_metrics_final.csv")
    hosting = {r["bus_id"]: float(r["hosting_mw"]) for r in rows if r["hosting_mw"]}
    required = (set(dict(A + B)) | set(dict(rival_start()))
                | set("5236 1079 6038 3048 6161 7267 7351 6067 6030 6243 1033".split()))
    missing = required.difference(hosting)
    if missing:
        raise ValueError(f"missing hosting data: {sorted(missing)}")
    by_size = []
    for size in (300, 500):
        col = f"lmp_{size}"
        ranked = sorted((float(r[col]), r["bus_id"]) for r in rows
                        if hosting.get(r["bus_id"], 0) >= 400 and r[col]
                        and int(r[f"feasible_hours_{size}"]) == HOURS)
        by_size.append([b for _, b in ranked[:40]])
    # Preserve the mandatory buses and give both price lists equal priority.
    order = dict.fromkeys(sorted(required))
    for pair in zip(*by_size, strict=True):
        order.update(dict.fromkeys(pair))
    # Remove subminimum buses before truncating to preserve capacity for usable buses.
    eligible = [b for b in order if hosting[b] / 1.3 >= MIN_SITE]
    buses = sorted(eligible[:80])
    return buses, {b: hosting[b] for b in buses}, {
        "mandatory": sorted(required), "price_300": by_size[0], "price_500": by_size[1],
        "below_minimum": [b for b in order if hosting[b] / 1.3 < MIN_SITE],
        "cap_exclusions": eligible[80:],
    }


def gate_field(anchor, bg):
    """Reuse an on-disk head-to-head gate, or retarget its exact rival CSVs."""
    exact = HEAD / "fields" / f"C2-{bg}-two-{anchor}"
    if exact.is_dir():
        return exact
    template = HEAD / "fields" / f"C2-{bg}-two-5358"
    path = OUT / "gate_fields" / f"C2-{bg}-two-{anchor}"
    path.mkdir(parents=True, exist_ok=True)
    for rival in rival_files(template):
        rows = read_csv(rival)
        if rows[0]["team_id"] in {"rival-08", "rival-09"}:
            assert len(rows) == 1 and rows[0]["bus_id"] == "5358"
            rows[0]["bus_id"] = anchor
        else:
            copyfile(rival, path / rival.name)
            continue
        with (path / rival.name).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=HEADER)
            writer.writeheader()
            writer.writerows(rows)
    return path
