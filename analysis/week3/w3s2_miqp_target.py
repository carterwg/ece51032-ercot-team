"""Test full-service bounds while retaining both scarce 196 and 201 recoveries."""

from w3s2_miqp_model import BUSES, run


def jobs():
    out = []
    # Step away from the buses that failed in 190. Compare price-robust and
    # cost-regret solutions, including lower 3041 exposure as a separate branch.
    allowed = {
        "1047",
        "1041",
        "2091",
        "7079",
        "2113",
        "8159",
        "8155",
        "1053",
        "1071",
        "1081",
        "3041",
        "1048",
        "2048",
        "8126",
        "8060",
    }
    for j, (west, east, center, load, mark) in enumerate(
        [
            (150, 75, 0, 450, 300),
            (200, 50, 0, 450, 250),
            (225, 0, 0, 450, 225),
            (200, 0, 0, 400, 125),
            (200, 0, 0, 350, 225),
            (200, 50, 50, 425, 175),
            (150, 0, 0, 450, 75),
            (200, 0, 0, 425, 0),
            (200, 50, 0, 400, 0),
            (175, 100, 0, 475, 225),
            (175, 0, 0, 500, 125),
        ]
    ):
        cap = {b: 0 for b in BUSES if b not in allowed}
        cap.update(
            {
                "1047": 250,
                "1048": 0,
                "8159": east,
                "2113": center,
                "7079": load,
                "3041": mark,
                "1053": 175,
                "8155": 150,
                "1081": min(300, 100 + mark),
                "1071": 100,
                "8126": 100,
                "8060": 100,
            }
        )
        lower = {"1041": 100, "1047": west, "2091": 75, "7079": load - 25}
        for mode in ("bill", "bill_regret", "regret"):
            out.append(
                (
                    f"{mode}{j}",
                    {
                        "mode": mode,
                        "k": 10,
                        "move": 750,
                        "radius": 300,
                        "mini": 25,
                        "cap": cap,
                        "lower": lower,
                    },
                )
            )
    return out


if __name__ == "__main__":
    run("target", 2, 65, jobs())
