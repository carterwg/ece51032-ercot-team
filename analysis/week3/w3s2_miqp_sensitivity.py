"""Separate battery sensitivity on fixed MIQP layouts. No joint optimality claim."""

import json
from copy import deepcopy

from w3s2_miqp_probe import ROOT


def run():
    bids = json.loads((ROOT / "balance.json").read_text())
    data = {}
    # Only the 1041 cap or one $1-12M loss needs to change. Recheck the
    # rank, allocation and score of each selected dispatch from scratch.
    for k in [1, 5, 13]:
        tag = f"balance_bill_regret{k}"
        for bus in ("1041", "8060", "8155"):
            t = deepcopy(bids[tag])
            for row in t:
                if row[0] == bus:
                    row[3] = 0.75 * row[1]
                    data[f"lean{k}_{bus}"] = t
                    break
    (ROOT / "lean.json").write_text(json.dumps(data, indent=1))


if __name__ == "__main__":
    run()
