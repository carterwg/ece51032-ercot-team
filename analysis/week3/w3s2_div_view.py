"""Make the local, offline W3S2 comparison after the study finishes."""

import json
from pathlib import Path

from w3s2_diversify import D, read


def render(default_pick):
    data = {"buses": read(D / "overlap.csv")}
    for panel in ("development", "fresh", "equal", "pooled", "panel"):
        data[panel] = {
            key: read(D / f"{panel}_{key}.csv")
            for key in ("summary", "cases", "pairs", "sites")
        }
        bids = data[panel]["summary"]
        assert default_pick in {r["layout"] for r in bids} or panel == "panel"
        for r in bids:
            assert (
                sum(
                    int(v["load"])
                    for v in data[panel]["sites"]
                    if v["layout"] == r["layout"]
                )
                == 1500
            )
    template = Path(__file__).with_suffix(".html").read_text()
    out = template.replace("__DATA__", json.dumps(data, separators=(",", ":"))).replace(
        "__PICK__", default_pick
    )
    (D / "compare.html").write_text(out)


if __name__ == "__main__":
    import sys

    render(sys.argv[1])
