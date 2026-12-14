"""Limited robust search after a missed 190 loss. Test both sides of the 6076 trade-off."""

from w3s2_miqp_model import run


def jobs():
    out = []
    for j, (central, backup, ocean, extra) in enumerate(
        [
            (0, 50, 0, "ratio"),
            (0, 0, 0, "keep"),
            (25, 0, 0, "ratio"),
            (50, 0, 50, "keep"),
            (0, 100, 25, "ratio"),
            (0, 150, 0, "keep"),
            (0, 0, 100, "ratio"),
            (75, 100, 50, "ratio"),
            (100, 100, 50, "keep"),
        ]
    ):
        cap = {
            "3056": 0,
            "3038": 0,
            "3085": 0,
            "6076": central,
            "7190": 0,
            "7390": 0,
            "6102": 0,
            "6062": 0,
            "7077": ocean,
            "7079": 450,
            "2113": backup,
            "8159": 150,
            "1047": 250,
            "1053": 175,
            "7422": 0,
            "7150": 50,
            "7341": 100,
            "7208": 50,
        }
        lower = {"1041": 100, "6076": central, "2091": 75, "7077": ocean}
        for mode in ("rank", "regret", "bill", "mean"):
            out.append(
                (
                    f"{mode}{j}",
                    {
                        "mode": mode,
                        "k": 11,
                        "move": 675,
                        "radius": 300,
                        "mini": 25,
                        "cap": cap,
                        "lower": lower,
                        "policy": extra,
                    },
                )
            )
    return out


if __name__ == "__main__":
    run("guard", 2, 82, jobs())
