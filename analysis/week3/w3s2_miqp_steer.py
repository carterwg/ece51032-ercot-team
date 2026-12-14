"""Steering stages for the battery-aware W3S2 robust MIQP."""

import argparse

from w3s2_miqp_model import run


def steer(stage):
    jobs = []
    if stage == "flow":
        # Intersections suggested by the joint allocation and directional screens.
        # Avoid sites that repeatedly failed in 187,198 and 200 while reducing
        # the exposure to 6076. Bound alternative congestion-relief locations.
        for mode in ("regret", "rank", "bill", "mean"):
            for j, group in enumerate(("none", "6036", "7341", "7150", "east", "semi")):
                for relieved in (True, False):
                    opening = {"1041": 75, "2091": 75}
                    ceiling = {
                        "7077": 50 if relieved else 0,
                        "6076": 25 if group == "semi" else 0,
                        "7390": 0,
                        "7422": 0,
                        "7150": 0,
                        "7341": 0,
                        "7208": 75,
                        "7079": 450 if relieved else 500,
                    }
                    if relieved:
                        opening["7077"] = 25
                    if group in ("7150", "6036", "7341"):
                        ceiling[group] = 300
                        opening[group] = 200 if group == "6036" else 125
                    zone = "east" if group == "east" else None
                    jobs.append(
                        (
                            f"{mode}_{j}_{int(relieved)}",
                            {
                                "mode": mode,
                                "k": 10,
                                "radius": 300,
                                "move": 400,
                                "cap": ceiling,
                                "lower": opening,
                                "zone": zone,
                                "mini": 25,
                            },
                        )
                    )
    return jobs


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage")
    s = parser.parse_args().stage
    run(s, 3, 95, steer(s))
