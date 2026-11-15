"""Time-aware train/validation/test splitting. Never random."""
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from app.core.exceptions import InsufficientDataError


@dataclass
class TimeSplit:
    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame

    def boundaries(self) -> dict:
        def _bounds(df: pd.DataFrame) -> dict:
            if df.empty:
                return {"rows": 0, "start": None, "end": None}
            return {
                "rows": len(df),
                "start": df.index[0].isoformat(),
                "end": df.index[-1].isoformat(),
            }

        return {
            "train": _bounds(self.train),
            "validation": _bounds(self.validation),
            "test": _bounds(self.test),
        }


class ChronologicalSplitter:
    """Splits data into train / val / test by TIME, preserving order."""

    def __init__(
        self,
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
    ):
        if abs(train_ratio + val_ratio + test_ratio - 1.0) > 1e-6:
            raise ValueError("Ratios must sum to 1.0")
        self.train_ratio = train_ratio
        self.val_ratio = val_ratio
        self.test_ratio = test_ratio

    def split(self, df: pd.DataFrame) -> TimeSplit:
        if len(df) < 100:
            raise InsufficientDataError(
                f"Need at least 100 rows for a meaningful split (got {len(df)})."
            )
        if not df.index.is_monotonic_increasing:
            df = df.sort_index()

        n = len(df)
        train_end = int(n * self.train_ratio)
        val_end = int(n * (self.train_ratio + self.val_ratio))

        train = df.iloc[:train_end]
        validation = df.iloc[train_end:val_end]
        test = df.iloc[val_end:]

        return TimeSplit(train=train, validation=validation, test=test)