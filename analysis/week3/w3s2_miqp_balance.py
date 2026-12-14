"""Last siting bracket. Reduce the peak crowding at 7079 and the bill at 8060."""

from w3s2_miqp_model import BUSES, run


def jobs():
    out = []
    allowed = {
        "1047",
        "1041",
        "2091",
        "7079",
        "8159",
        "8155",
        "1053",
        "1071",
        "1081",
        "8126",
        "8060",
        "7077",
    }
    for j, (east, load, host, west, spare, ratio) in enumerate(
        [
            (75, 400, 75, 250, 0, False),
            (100, 400, 50, 250, 0, False),
            (75, 425, 50, 250, 0, True),
            (75, 400, 50, 300, 0, False),
            (100, 375, 50, 300, 0, True),
            (100, 350, 50, 300, 0, False),
            (75, 350, 50, 300, 0, True),
            (75, 350, 0, 300, 0, False),
            (75, 325, 0, 275, 25, False),
            (75, 325, 0, 300, 50, True),
            (50, 300, 50, 300, 25, False),
            (100, 325, 0, 300, 0, True),
            (25, 350, 50, 325, 0, False),
            (50, 375, 0, 300, 0, False),
        ]
    ):
        cap = {b: 0 for b in BUSES if b not in allowed}
        cap.update(
            {
                "1047": west,
                "8159": east,
                "7079": load,
                "2091": 125,
                "1053": 175,
                "8155": 150,
                "1081": 125 if j < 4 else 175,
                "1071": 100,
                "8126": 100,
                "8060": host,
                "7077": spare,
            }
        )
        lower = {
            "1041": 100,
            "1047": west,
            "2091": 75,
            "7079": load,
            "8159": east,
            "7077": spare,
        }
        for mode in ("bill", "bill_regret", "regret"):
            out.append(
                (
                    f"{mode}{j}",
                    {
                        "mode": mode,
                        "k": 11,
                        "move": 800,
                        "radius": 300,
                        "mini": 25,
                        "cap": cap,
                        "lower": lower,
                        "policy": "ratio" if ratio else "keep",
                    },
                )
            )
    return out


if __name__ == "__main__":
    run("balance", 2, 65, jobs())
