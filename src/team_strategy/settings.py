"""Team release profiles and the capacity limits for each grid revision."""

from pathlib import Path

WEEK1_CAPACITY_MW = 500.0
GRADED_CAPACITY_MW = 1500.0
WEEK1_SCENARIO = Path("configs/scenarios/activsg2000_week1")
WEEK1_RELEASE = Path("configs/rounds/finalized_release_500mw.json")
DEFAULT_RELEASE = Path("configs/rounds/week2_release_1500mw.json")


def default_release_for_week(week: int) -> Path:
    return WEEK1_RELEASE if week == 1 else DEFAULT_RELEASE


def capacity_limit_for_week(week: int) -> float:
    return WEEK1_CAPACITY_MW if week == 1 else GRADED_CAPACITY_MW
