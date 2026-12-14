"""Location and system demand checks outside the 47 head-to-head fields."""

import json
from copy import deepcopy

from w3s2_compare_194 import BUSES, DEST, FIVE, OURS, SOURCE, run


def tests():
    yield (
        "test",
        OURS,
        {
            "id": "pair_only",
            "family": "two new bids",
            "teams": [FIVE],
            "nearest": 0,
            "gaps": [0],
        },
        1,
    )
    # R3's 150 MW blocks are all backed at 100%. Keep each other bid intact.
    assert all(t[1:] == [150, 0, 150] for t in SOURCE["teams"][2])
    assert SOURCE["teams"][2][0][0] == "3050"
    for b in BUSES:
        f = deepcopy(SOURCE)
        f["id"] = "move_150_to_" + b
        f["teams"][2][0][0] = b
        yield "test", OURS, f, 6
    f = deepcopy(SOURCE)
    f["id"] = "move_750"
    for site, b in zip(f["teams"][2][:5], BUSES, strict=True):
        site[0] = b
    yield "test", OURS, f, 6
    f = deepcopy(SOURCE)
    f["id"] = "move_1500"
    f["teams"][2] = [[b, 300, 0, 300] for b in BUSES]
    yield "test", OURS, f, 6
    # Same five equal 300 MW blocks as move_1500 at five other high hosts.
    alternate = ["8061", "8057", "8129", "5049", "2021"]
    f = deepcopy(SOURCE)
    f["id"] = "move_1500_other"
    f["teams"][2] = [[b, 300, 0, 300] for b in alternate]
    yield "test", OURS, f, 6
    f = deepcopy(SOURCE)
    f["id"] = "move_750_other"
    for site, b in zip(f["teams"][2][:5], alternate, strict=True):
        site[0] = b
    yield "test", OURS, f, 6
    for offset in (0, 5):
        f = deepcopy(SOURCE)
        f["id"] = "merge_1500_" + str(offset)
        f["teams"][2] = [
            [s[0], 300, 0, 300] for s in SOURCE["teams"][2][offset : offset + 5]
        ]
        yield "test", OURS, f, 6
    # Convert a self-supplied 1,500 MW rival to a battery-backed grid load.
    # Keep size, equipment and rival identity fixed across each location pair.
    for count in (1, 2, 3):
        for label, buses in (("same", BUSES), ("other", alternate)):
            f = deepcopy(SOURCE)
            f["id"] = f"more_grid_{count}_{label}"
            for j in [6, 7, 4][:count]:
                assert sum(t[2] for t in f["teams"][j]) == 1500
                f["teams"][j] = [[b, 300, 0, 300] for b in buses]
            yield "test", OURS, f, 6


if __name__ == "__main__":
    items = list(tests())
    DEST.mkdir(exist_ok=True, parents=True)
    (DEST / "tests.json").write_text(json.dumps(items, indent=1))
    run(items, 2)
