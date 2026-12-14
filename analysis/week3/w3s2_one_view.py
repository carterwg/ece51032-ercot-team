"""Build a local comparison from the verified output of w3s2_one_report.py."""

import csv
import json
from pathlib import Path


def render():
    root = Path(__file__).resolve().parents[2] / "runs/w3s2"
    dest = root / "one_results"
    bids = {}
    for name in ("one_bids", "one_tune"):
        bids.update(json.loads((root / (name + ".json")).read_text()))
    data = {"bids": bids}
    for label in ("exact", "mixed", "grid"):
        with (dest / (label + "_summary.csv")).open() as f:
            summary = list(csv.DictReader(f))
        cases = {}
        with (dest / (label + "_cases.csv")).open() as f:
            for row in csv.DictReader(f):
                rowset = cases.setdefault(row["scenario"], {})
                assert row["bid"] not in rowset
                rowset[row["bid"]] = {
                    k: row[k]
                    for k in (
                        "scenario",
                        "family",
                        "award",
                        "rank",
                        "bill",
                        "capex",
                        "full",
                    )
                }
        for scenario, rows in cases.items():
            assert set(rows) == {r["bid"] for r in summary}
        assert len(cases) == int(summary[0]["n"])
        data[label] = dict(cases=cases, summary=summary)
    template = Path(__file__).with_suffix(".html").read_text()
    markup = template.replace(
        "/*DATA*/{}", json.dumps(data, allow_nan=False, separators=(",", ":"))
    )
    (dest / "compare.html").write_text(markup)


if __name__ == "__main__":
    render()
