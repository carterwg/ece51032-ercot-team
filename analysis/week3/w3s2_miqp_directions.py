"""Construct a small directional design across Coast and East for the two losing cases."""

import json

from w3s2_miqp_probe import OURS, ROOT, design


def targets():
    tests = {}
    for bridge in [
        "7150",
        "7341",
        "7422",
        "7190",
        "7429",
        "7077",
        "7208",
        "8155",
        "6036",
        "8126",
    ]:
        for size in (100, 200, 300):
            if bridge == "7077" and size > 100:
                continue
            for source in ("7079", "2113", "mix"):
                c = {b: v for b, v, *_ in OURS}
                if source == "mix":
                    c["6076"] = 0
                    c["2113"] -= size - 100
                else:
                    c[source] -= size
                c[bridge] = size
                tests[f"d{bridge}_{size}_{source}"] = design(c, "shield")
    for k in range(4):
        for a in [0, 25, 50, 75, 100, 125]:
            for b in [0, 50, 100]:
                c = {v: x for v, x, *_ in OURS}
                c["7077"] = b
                c["7150"] = a
                c["7390"] = 100
                c["6076"] = k * 25
                c["2113"] += 125 - k * 25 - a - b
                tests[f"b{k}_{a}_{b}"] = design(c, "shield")
    (ROOT / "directional.json").write_text(json.dumps(tests))


if __name__ == "__main__":
    targets()
