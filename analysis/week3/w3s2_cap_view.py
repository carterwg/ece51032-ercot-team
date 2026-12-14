"""Interactive comparison of the capped-rival study. Use after w3s2_cap_report.py."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/w3s2/cap_results"


def render():
    datasets = {}
    for panel in ["main", "stress", "refine"]:
        rows = {}
        with (OUT / (panel + "_cases.csv")).open() as f:
            for r in csv.DictReader(f):
                cols = (
                    "rank",
                    "win",
                    "fourth_plus",
                    "full",
                    "award",
                    "ten_year_score",
                    "grid_bill",
                    "battery_cost",
                )
                rows.setdefault(r["scenario"], {"family": r["family"]})[r["bid"]] = {
                    k: float(r[k]) for k in cols
                }
        datasets[panel] = rows
    bids = json.loads((OUT.parent / "cap_all.json").read_text())
    assert len(datasets["main"]) == 49 and len(datasets["stress"]) == 7
    fresh = json.loads((OUT.parent / "cap_refine.json").read_text())
    assert (
        len(datasets["refine"]) == 25 and fresh["lp_trim_1520"] == bids["lp_trim_1520"]
    )
    revisit = json.loads((OUT.parent / "cap_revisit.json").read_text())
    assert all(fresh[k] == v for k, v in revisit.items())
    available = {"main": bids | revisit, "stress": bids, "refine": fresh}
    for name, panel in datasets.items():
        for row in panel.values():
            assert set(row) == set(available[name]) | {"family"}
    text = Path(__file__).with_name("w3s2_cap_view.html").read_text()
    (OUT / "compare.html").write_text(
        text.replace(
            "/*DATA*/{}",
            json.dumps(
                dict(cases=datasets, bids=bids | fresh),
                allow_nan=False,
                separators=(",", ":"),
            ),
        )
    )


if __name__ == "__main__":
    render()
