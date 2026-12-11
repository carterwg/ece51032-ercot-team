"""Run controlled 120-hour crowding tests for the staged W3S1 bid."""

import argparse
import json

from w3s1_bus_screen import OUT, ROOT, read_csv, write_csv
from w3s1_campaign import candidate_rows, repeat, run_prepared_jobs, sites, write_field

NAME = "hedge-5358-0"
BID = ROOT / "submissions/week3/team07_week3_sub1.csv"
LAYOUT = (("5358", 850), ("6292", 450), ("6197", 200))
CANDIDATE = (NAME, "F6", LAYOUT, "E0")
BACKGROUNDS = ("replay", "diversified", "heavy-storage")
OFF_REGION = (("1079", 500), ("3048", 500), ("8082", 500))
NORTH_1 = (("5033", 500), ("5179", 500), ("5295", 500))
NORTH_2 = (("5204", 500), ("5260", 500), ("5360", 500))
SOUTH_1 = (("6003", 500), ("6210", 500), ("6254", 500))
SOUTH_2 = (("6062", 500), ("6141", 500), ("6161", 500))

# In each background, replace the same two 1,500 MW competitors. Compare
# concentration changes at a fixed 15,000 MW class request.
CASES = (
    ("control", "L0", OFF_REGION, OFF_REGION),
    ("anchor-one", "L3", (("5358", 1500),), OFF_REGION),
    ("anchor-two", "L3", (("5358", 1500),), (("5358", 1500),)),
    ("south-3000", "L2", SOUTH_1, SOUTH_2),
    ("north-3000", "L2", NORTH_1, NORTH_2),
    ("6197-two", "L3", (("6197", 1500),), (("6197", 1500),)),
    ("6292-two", "L3", (("6292", 1500),), (("6292", 1500),)),
    ("full-bid-copies", "L3", LAYOUT, LAYOUT),
    ("north-1500", "L2", NORTH_1, OFF_REGION),
    ("south-1500", "L2", SOUTH_1, OFF_REGION),
    ("5358-and-6197", "L3", (("5358", 1500),), (("6197", 1500),)),
)


def peers(background, first, second):
    field = repeat()
    if background == "diversified":
        field[4] = sites("rival-05", (("2002", 500), ("6107", 500), ("8155", 500)),
                         battery=50, first_only=True)
        field[6] = sites("rival-07", (("3048", 375), ("2011", 375), ("5033", 375), ("6254", 375)))
        field[7] = sites("rival-08", (("4195", 375), ("5179", 375), ("6197", 375), ("8057", 375)))
    replaced = (6, 7) if background == "heavy-storage" else (2, 3)
    identifiers = [field[i][0]["team_id"] for i in replaced]
    field[replaced[0]] = sites(identifiers[0], first)
    field[replaced[1]] = sites(identifiers[1], second, battery=5, first_only=True)
    return field, identifiers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--timeout", type=int, default=480)
    parser.add_argument("--generation", choices=("economic", "full"), default="economic")
    parser.add_argument("--cases", nargs="*", choices=[case[0] for case in CASES])
    parser.add_argument("--backgrounds", nargs="+", choices=BACKGROUNDS, default=BACKGROUNDS[:2])
    args = parser.parse_args()
    raw = read_csv(BID)
    expected = [{key: str(value) for key, value in row.items()} for row in candidate_rows(CANDIDATE)]
    if raw != expected:
        raise ValueError("The staged W3S1 bid differs from the bid in this campaign")
    bid_path = OUT / "bids" / f"{NAME}__E0" / BID.name
    if bid_path.read_bytes() != BID.read_bytes():
        raise ValueError("The replay bid must be byte-for-byte identical to the staged CSV")
    result_path = OUT / "results.csv"
    completed = {(row["candidate_id"], row["modifier"], row["field_id"]) for row in read_csv(result_path)
                 if row["status"] == "ok"}
    suffix = "-gfull" if args.generation == "full" else ""
    jobs = []
    manifest = []
    for j, (tag, level, first, second) in enumerate(CASES):
        for i, background in enumerate(BACKGROUNDS):
            seed = 1100 + j if background == "heavy-storage" else 1000 + j * 2 + i
            field_id = f"{level}-{seed}-crowding-{background}-{tag}"
            field, identifiers = peers(background, first, second)
            directory = OUT / "fields" / field_id
            metadata = dict(field_id=field_id, level=level, seed=seed, background=background, case=tag,
                            rival_one=identifiers[0], rival_one_layout=json.dumps(first),
                            rival_two=identifiers[1], rival_two_layout=json.dumps(second), rival_two_battery_mw=5)
            manifest.append(metadata)
            if background not in args.backgrounds or (args.cases is not None and tag not in args.cases):
                continue
            if (NAME, "E0", field_id + suffix) in completed:
                continue
            if not (directory / "seed.json").exists():
                directory = write_field(field_id, field, level, seed)
                (directory / "scenario.json").write_text(json.dumps(metadata, indent=2) + "\n")
            jobs.append((CANDIDATE, directory, level, seed, args.timeout, args.generation))
    write_csv(OUT / "crowding_followup_manifest.csv", manifest)
    run_prepared_jobs(jobs, args.workers, result_path)


if __name__ == "__main__":
    main()
