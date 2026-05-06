from __future__ import annotations

from typing import Iterable

import pandas as pd


def ensure_columns(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    out = df.copy()
    for column in columns:
        if column not in out.columns:
            out[column] = None
    return out


def validate_assets(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("Asset catalog is empty.")
    if "ticker" not in df.columns:
        raise ValueError("Asset catalog must include ticker.")
