"""W3S1 finalist head-to-head on the exact 120-hour course evaluator (economic generation rule).

Reuses analysis/week3/w3s1_campaign.py machinery, writing only into runs/w3s1-headtohead/.
Usage:
  python runs/w3s1-headtohead/headtohead.py build            # write bids + fields + manifest, reuse L0 rows
  python runs/w3s1-headtohead/headtohead.py run --phase own  # own-field jobs
  python runs/w3s1-headtohead/headtohead.py run --phase cross
  python runs/w3s1-headtohead/headtohead.py run --phase requeue --timeout 3600
"""

import argparse
import csv
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis/week3"))

import w3s1_campaign as wc  # noqa: E402
from w3s1_bus_screen import read_csv, write_csv  # noqa: E402

OLD = ROOT / "runs/w3s1-bruteforce"
NEW = Path(__file__).resolve().parent

# Prime the rival-input caches from the brute-force folder before redirecting output.
wc.rival_inputs()
wc.price_pools()
wc.OUT = NEW

FINALISTS = {
    # name: (existing candidate id, family, layout, anchor bus = largest site)
    "A": ("hedge-5358-0", "F6", (("5358", 850), ("6292", 450), ("6197", 200))),
    "B": ("anchor-5358-750", "F6", (("5358", 750), ("7209", 400), ("6197", 350))),
    "C": ("anchor-6003-500", "F6", (("6003", 500), ("7209", 450), ("6197", 350), ("1081", 200))),
    "D": ("single-6161", "F1", (("6161", 1500),)),
    "E": ("anchor-5358-750-7422", "F6", (("5358", 750), ("7422", 400), ("6197", 350))),
    # F: Codex robust MIQCP pick (runs/w3s1-miqp/deterministic, layout 4430de1df9ca17), added Dec 10 18:05
    "F": ("miqp-robust-4430de", "F6", (("5358", 400), ("6102", 300), ("1048", 250), ("6067", 225),
                                         ("7080", 225), ("6292", 100))),
    # W: our actual W2S1 submission (submissions/week2/team07_week2_sub1.csv) re-run under W3S1 rules
    # V/X: 5358-heavy variants of A (Dec 10, 8:45 PM)
    "V": ("a-5358-1050", "F6", (("5358", 1050), ("6292", 450))),
    "X": ("a-5358-1100", "F6", (("5358", 1100), ("6292", 400))),
    "W": ("W2S1", "control", (("2011", 300), ("5015", 300), ("5179", 300), ("5358", 300), ("8155", 300))),
}
ANCHOR = {"A": "5358", "B": "5358", "C": "6003", "D": "6161", "E": "5358", "F": "5358", "W": "5358", "V": "5358", "X": "5358"}
REGION = {"5358": "5", "6003": "6", "6161": "6"}
# Cheapest 1-hop neighbour (same area, hosting >= 1950 MW) of each anchor; see README.
NEIGHBOR = {"5358": "5279", "6003": "6292", "6161": "6056"}
# Cheapest same-area buses (hosting >= 650 MW, 120/120 h feasible at 500 MW) excluding anchors/neighbours.
SPREAD = {"5": ("5192", "5132", "5280"), "6": ("6062", "6075", "6078")}
L0 = (0, 200, 201, 202, 203)
L1 = (301, 302, 305, 310, 311, 313)
NEIGHBOR_BG = (301, 302, 305)
SPREAD_BG = (310, 311, 313)
TWO_BG = (("L0", 0), ("L1", 301), ("L1", 313))


def candidate(key):
    name, family, layout = FINALISTS[key]
    return (name, family, layout, "E0")


def background(level, seed):
    return wc.rival_field(level, seed, None)


def make_field(field_id, field, level, seed, meta):
    path = NEW / "fields" / field_id
    if (path / "seed.json").exists():
        return path
    path = wc.write_field(field_id, field, level, seed)
    (path / "scenario.json").write_text(json.dumps(meta, indent=2) + "\n")
    return path


def field_sets():
    """Return {set name: [(field_id, level, seed, builder)]} with deterministic contents."""
    sets = {"L0": [], "L1": []}
    for seed in L0:
        sets["L0"].append((f"L0-{seed}", "L0", seed, lambda s=seed: (background("L0", s), {})))
    for seed in L1:
        sets["L1"].append((f"L1-{seed}", "L1", seed, lambda s=seed: (background("L1", s), {})))
    for anchor, nbr in NEIGHBOR.items():
        items = []
        for seed in NEIGHBOR_BG:
            def build(s=seed, n=nbr):
                field = background("L1", s)
                field[-1] = wc.sites(field[-1][0]["team_id"], ((n, 1500),), 0)
                return field, dict(kind="one-crowd-neighbor", background=f"L1-{s}", rival=((n, 1500),))
            items.append((f"C1-{seed}-nbr-{nbr}", "C1", seed, build))
        sets[f"nbr-{anchor}"] = items
    for region, buses in SPREAD.items():
        items = []
        for seed in SPREAD_BG:
            def build(s=seed, b=buses):
                field = background("L1", s)
                layout = tuple((bus, 500) for bus in b)
                field[-1] = wc.sites(field[-1][0]["team_id"], layout, 0)
                return field, dict(kind="one-crowd-spread", background=f"L1-{s}", rival=layout)
            items.append((f"C1-{seed}-spread-r{region}", "C1", seed, build))
        sets[f"spread-r{region}"] = items
    for anchor in NEIGHBOR:
        items = []
        for level, seed in TWO_BG:
            def build(lv=level, s=seed, a=anchor):
                field = background(lv, s)
                field[-1] = wc.sites(field[-1][0]["team_id"], ((a, 1500),), 0)
                field[-2] = wc.sites(field[-2][0]["team_id"], ((a, 1500),), 5)
                return field, dict(kind="two-rivals-largest", background=f"{lv}-{s}",
                                   rivals=[[(a, 1500)], [(a, 1500), "5 MW / 20 MWh battery"]])
            items.append((f"C2-{level}-{seed}-two-{anchor}", "C2", seed, build))
        sets[f"two-{anchor}"] = items
    return sets


def own_sets(key):
    a = ANCHOR[key]
    return ["L0", "L1", f"nbr-{a}", f"spread-r{REGION[a]}", f"two-{a}"]


def cross_sets(key):
    own = set(own_sets(key))
    return [s for s in ("nbr-5358", "spread-r5", "nbr-6003", "nbr-6161", "spread-r6") if s not in own]


def bid_path(key):
    name = FINALISTS[key][0]
    return NEW / "bids" / f"{name}__E0" / "team07_week3_sub1.csv"


def build():
    for key in FINALISTS:
        path = bid_path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_csv(path, wc.candidate_rows(candidate(key)))
    manifest = []
    for set_name, items in field_sets().items():
        for field_id, level, seed, builder in items:
            field, meta = builder()
            meta = dict(field_id=field_id, set=set_name, level=level, seed=seed, **meta)
            make_field(field_id, field, level, seed, meta)
            manifest.append(dict(field_id=field_id, set=set_name, level=level, seed=seed,
                                 detail=json.dumps({k: v for k, v in meta.items()
                                                    if k not in ("field_id", "set", "level", "seed")})))
    write_csv(NEW / "field_manifest.csv", manifest)
    # Reproducibility check: regenerated L0/L1 backgrounds must equal the brute-force copies.
    for items in (field_sets()["L0"], field_sets()["L1"]):
        for field_id, *_ in items:
            old = OLD / "fields" / field_id
            if not old.exists():
                print("no brute-force copy of", field_id)
                continue
            same = all((old / p.name).read_bytes() == p.read_bytes()
                       for p in sorted((NEW / "fields" / field_id).glob("team-*.csv")))
            print("field", field_id, "identical to brute-force copy" if same else "DIFFERS")
            if not same:
                raise SystemExit(f"{field_id} differs from the brute-force field")
    # Reuse existing exact L0 rows (same bid bytes and same field files).
    result = NEW / "results.csv"
    if result.exists():
        return
    reused = []
    for key in FINALISTS:
        name = FINALISTS[key][0]
        old_bid = OLD / "bids" / f"{name}__E0" / "team07_week3_sub1.csv"
        if not old_bid.exists() or old_bid.read_bytes() != bid_path(key).read_bytes():
            continue
        for row in read_csv(OLD / "results.csv"):
            if (row["candidate_id"] == name and row["modifier"] == "E0" and row["status"] == "ok"
                    and row["field_id"] in {f"L0-{s}" for s in L0}
                    and not any(r["candidate_id"] == name and r["field_id"] == row["field_id"] for r in reused)):
                row["detail"] = (row["detail"] + "; " if row["detail"] else "") + "reused from w3s1-bruteforce"
                reused.append(row)
    with result.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=wc.RECORD)
        writer.writeheader()
        writer.writerows(reused)
    print("reused", len(reused), "L0 rows")


def jobs_for(phase, timeout, keys):
    sets = field_sets()
    result = NEW / "results.csv"
    rows = read_csv(result) if result.exists() else []
    done = {(r["candidate_id"], r["field_id"]) for r in rows if r["status"] == "ok"}
    timed = {(r["candidate_id"], r["field_id"]) for r in rows if r["status"] in ("timeout", "fail")}
    jobs = []
    order = ["L0", "L1"] if phase != "cross" else []
    for key in keys:
        names = own_sets(key) if phase in ("own", "requeue") else cross_sets(key)
        if phase == "requeue":
            names = names + cross_sets(key)
        for set_name in names:
            for field_id, level, seed, _ in sets[set_name]:
                name = FINALISTS[key][0]
                if (name, field_id) in done:
                    continue
                if phase != "requeue" and (name, field_id) in timed:
                    continue
                if phase == "requeue" and (name, field_id) not in timed:
                    continue
                prio = (order.index(set_name) if set_name in order else 2, field_id, key)
                jobs.append((prio, (candidate(key), NEW / "fields" / field_id, level, seed, timeout, "economic")))
    jobs.sort(key=lambda j: j[0])
    return [j for _, j in jobs]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("build", "run"))
    parser.add_argument("--phase", choices=("own", "cross", "requeue"), default="own")
    parser.add_argument("--workers", type=int, default=7)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--keys", default="ABCDE")
    args = parser.parse_args()
    if args.mode == "build":
        build()
        return
    jobs = jobs_for(args.phase, args.timeout, list(args.keys))
    wc.run_prepared_jobs(jobs, args.workers, NEW / "results.csv")


if __name__ == "__main__":
    main()
