"""Read the daily CSV files. Every stage loads data through this module."""

from pathlib import Path

import pandas as pd

from nids.data.schema import DAY_DATES, EXPECTED_COLUMNS


class SchemaError(RuntimeError):
    """Raised when a file does not match the expected structure."""


def load_day(path: Path, day: str) -> pd.DataFrame:
    """Read one day's CSV, failing clearly if its columns are not as expected."""
    frame = pd.read_csv(path, low_memory=False)
    if tuple(frame.columns) != EXPECTED_COLUMNS:
        difference = sorted(set(frame.columns) ^ set(EXPECTED_COLUMNS))
        raise SchemaError(f"{path.name}: columns differ from the schema: {difference}")
    frame["day"] = day
    return frame


def load_all_days(folder: Path) -> pd.DataFrame:
    """Read all days in chronological file order, with a parsed timestamp column."""
    frames = [load_day(folder / f"{day}.csv", day) for day in DAY_DATES]
    frame = pd.concat(frames, ignore_index=True)
    frame["timestamp_parsed"] = pd.to_datetime(frame["Timestamp"], errors="coerce")
    return frame
