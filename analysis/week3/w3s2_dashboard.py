"""Render a local, self-contained W3S2 comparison using saved results only."""

import json
from pathlib import Path

from w3s2_results import OUT, read_case, variants


def dataset(group):
    folder = OUT / group
    bids = json.loads((folder / "bids.json").read_text())
    fields = json.loads((folder / "fields.json").read_text())
    data = []
    for f in fields:
        gaps = dict(variants(f))
        results = []
        for name, sites in bids.items():
            r, _ = read_case(folder, name, sites, f)
            if r is None:
                results.append(None)
                continue
            assert r["hours"] == 120
            cuts = [
                f"{b} lost {c - x:.6f} MW"
                for (b, c, g, p), x in zip(sites, r["site_awards"], strict=True)
                if x < c
            ]
            results.append(
                dict(
                    award=r["award"],
                    full=r["full"],
                    costs=r["bill"] + r["cost"],
                    bill=r["bill"],
                    scores=r["scores"],
                    cuts=cuts,
                )
            )
        data.append(dict(name=f["id"].split("_", 1)[1], family=f["family"], gaps=gaps, results=results))
    return data


def render():
    template = Path(__file__).with_name("w3s2_dashboard.html").read_text()
    data = {name: dataset(name) for name in ["holdout", "stress"]}
    names = list(json.loads((OUT / "holdout/bids.json").read_text()))
    assert names == ["lp_trim_1520", "lp_trim_1660", "split_1655"]
    assert names == list(json.loads((OUT / "stress/bids.json").read_text()))
    (OUT.parents[1] / "notes" / "week3" / "W3S2_comparison.html").write_text(
        template.replace("/*CASES*/{}", json.dumps(data, separators=(",", ":"), allow_nan=False))
    )


if __name__ == "__main__":
    render()
