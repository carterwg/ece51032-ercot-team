"""Reaudit the paired replays and validate alternative submission files in runs only."""

import argparse
import csv
import hashlib
import json
import math
from decimal import Decimal
from statistics import fmean
from unittest.mock import patch

import w3s2_miqp_eval as ev
from ercot_game.csv_submission import CANONICAL_CSV_COLUMNS
from ercot_game.csv_validator import validate_csv_submission
from w3s2_grid import NATIVE, read
from w3s2_grid import ROOT as REPO
from w3s2_miqp_eval import ROOT
from w3s2_results import ranking, write_csv

SUBMITTED = REPO / "submissions/week3/team07_week3_sub2.csv"
ARCHIVED = REPO / "submission_archive/week_3_submission_2" / SUBMITTED.name
BASELINE = ROOT.parent / "select75/original_1505" / SUBMITTED.name
SUBMITTED_SHA256 = "009e2efad8c82904dafa28983a5d9290280e58eb10fd5d7e0f50e2a47db02d76"


def csv_bid(path):
    return [
        [
            r["bus_id"],
            float(r["connection_capacity_mw"]),
            float(r["generator_capacity_mw"]),
            float(r["storage_power_mw"]),
        ]
        for r in read(path)
    ]


def verify_inputs():
    """Keep the eight-site comparison separate from the ten-site submission."""
    if csv_bid(BASELINE) != ev.OURS:
        raise ValueError(f"Unexpected eight-site baseline at {BASELINE}")
    for path in (SUBMITTED, ARCHIVED):
        if hashlib.sha256(path.read_bytes()).hexdigest() != SUBMITTED_SHA256:
            raise ValueError(f"Submitted W3S2 file has changed at {path}")


def export(name, t):
    folder = ROOT / name
    folder.mkdir(exist_ok=True)
    out = folder / SUBMITTED.name
    if out.exists() and any(out.samefile(p) for p in (SUBMITTED, ARCHIVED, BASELINE)):
        raise ValueError(f"Refusing to overwrite a protected W3S2 file at {out}")
    prior = {r["site_id"] for r in read(SUBMITTED.with_name("team07_week3_sub1.csv"))}
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CANONICAL_CSV_COLUMNS)
        for i, (b, c, g, p) in enumerate(t, 1):
            sid = f"w3-s2-{i:04}"
            assert sid not in prior
            writer.writerow(["team07", sid, b, c, g, p, Decimal(str(p)) * 4])
    rpt = validate_csv_submission(
        out, artifact_dir=NATIVE, horizon=120, max_team_connection_capacity_mw=1500
    )
    assert (
        rpt.valid
        and rpt.site_count == len(t)
        and rpt.storage_count == len(t)
        and rpt.generator_count == 0
    ), rpt
    assert sum(c for b, c, g, p in t) == 1500 and len({s[0] for s in t}) == len(t)
    assert csv_bid(out) == t
    d = rpt.as_json()
    d["path"] = out.name
    d.update(
        sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        load_mw=1500,
        battery_mw=math.fsum(s[3] for s in t),
        energy_mwh=math.fsum(4 * s[3] for s in t),
    )
    (folder / "validator.json").write_text(json.dumps(d, indent=2))
    return d


def rotations(r):
    """Swap the zero-deficit position with each rival. Physical results stay fixed."""
    values = []
    for j in range(9):
        g = list(r["gaps"])
        z = g.index(0)
        g[j], g[z] = g[z], g[j]
        values.append(ranking(r["scores"], g)["win"])
    return sum(values)


def record(bids, rows, panel):
    extra = []
    for name, t in bids.items():
        group = [r for r in rows if r["bid"] == name]
        assert group and len(group) == (46 if panel == "original" else 28)
        if panel == "original":
            cases = [ev.cached(name, t, int(r["id"]))[0] for r in group]
        else:
            cases = [
                json.loads(
                    (ROOT / "fresh_cases" / f"{name}__{r['scenario']}.json").read_text()
                )
                for r in group
            ]
        assert all(
            r["team"] == t and r["hours"] == 120 and r["max_viol"] < 1e-5 for r in cases
        )
        total = len(cases)
        full = [r for r in cases if r["full"]]
        extra.append(
            {
                "panel": panel,
                "bid": name,
                "n": total,
                "rotated_leader_wins": sum(map(rotations, cases)),
                "rotations": total * 9,
                "full_mean_paid": fmean(ev.metrics(r)[0] for r in full),
                "full_lmp": fmean(ev.metrics(r)[1] for r in full),
                "max_violation": max(r["max_viol"] for r in cases),
                "closest_win_m": min(
                    (r["margin"] / 1e6 for r in cases if r["first"]), default=None
                ),
            }
        )
    return extra


def joined(bids, details, more):
    """Check both predeclared fresh blocks again and join only complete comparisons."""
    import w3s2_miqp_validate as val

    locked = json.loads((ROOT / "tiebreak_bids.json").read_text())
    inputs = {**val.fresh(), **val.fresh(28)}
    assert len(inputs) == 56
    with patch.multiple(ev, BY_ID=inputs, CASES=ROOT / "fresh_cases"):
        hold = []
        for i in inputs:
            base, ok = ev.cached("original", bids["base"], i)
            assert ok == "ok"
            for name, t in locked.items():
                n = "base" if name == "original" else name
                assert bids[n] == t
                r, status = ev.cached(name, t, i)
                assert status == "ok", (name, i, status)
                hold.append(ev.compare(n, i, t, r, base))
    keys = ["base" if name == "original" else name for name in locked]
    old = [r for r in details if r["bid"] in keys]
    rows = old + hold
    assert len(rows) == len(keys) * 102
    write_csv(ROOT / "all_cases.csv", rows)
    out = []
    for label, items, subset in [
        ("search", old, ["original"]),
        ("unseen", hold, ["fresh", "tiebreak"]),
        ("all", rows, ["original", "fresh", "tiebreak"]),
    ]:
        shared = {r["id"] for r in items} - {r["id"] for r in items if not r["full"]}
        for name in keys:
            group = [r for r in items if r["bid"] == name]
            assert len(group) == len({r["id"] for r in items})
            assert len({r["id"] for r in group}) == len(group)
            s = ev.totals(name, group, [])
            matches = [
                r
                for r in more
                if r["panel"] in subset
                and r["bid"]
                == ("original" if name == "base" and r["panel"] != "original" else name)
            ]
            assert len(matches) == len(subset)
            out.append(
                {
                    "panel": label,
                    **s,
                    "all_four_full": len(shared),
                    "shared_paid": fmean(r["paid"] for r in group if r["id"] in shared),
                    "shared_lmp": fmean(r["lmp"] for r in group if r["id"] in shared),
                    "rotated_wins": sum(r["rotated_leader_wins"] for r in matches),
                    "rotations": sum(r["rotations"] for r in matches),
                }
            )
    write_csv(ROOT / "finalists.csv", out)


def main(names, export_names, fresh):
    verify_inputs()
    bids = ev.plans(names)
    summary, details = ev.summarize(bids, list(ev.BY_ID), "final")
    assert all(not s["unresolved"] for s in summary)
    more = record(bids, details, "original")
    if fresh:
        b = json.loads((ROOT / "validation_bids.json").read_text())
        assert all(bids["base" if k == "original" else k] == v for k, v in b.items())
        more += record(b, read(ROOT / "validation_details.csv"), "fresh")
        if (ROOT / "tiebreak_details.csv").exists():
            alt = json.loads((ROOT / "tiebreak_bids.json").read_text())
            assert all(b[k] == v for k, v in alt.items())
            more += record(alt, read(ROOT / "tiebreak_details.csv"), "tiebreak")
            joined(bids, details, more)
    write_csv(ROOT / "checks.csv", more)
    for name in export_names:
        print(name, export(name, bids[name]))
    verify_inputs()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bids", nargs="+", required=True)
    parser.add_argument("--export", nargs="*", default=[])
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    main(args.bids, args.export, args.fresh)
