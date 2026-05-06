from __future__ import annotations

from typing import Iterable

import pandas as pd


PII_FIELDS = ("full_name", "email", "phone_number", "address", "user_id")


def classify_pii(df: pd.DataFrame) -> pd.DataFrame:
    classified = df.copy()
    classified["pii_fields"] = classified.apply(_pii_fields_for_row, axis=1)
    classified["pii_detected"] = classified["pii_fields"].apply(bool)
    return classified


def _pii_fields_for_row(row: pd.Series) -> str:
    present: list[str] = []
    for field in PII_FIELDS:
        value = row.get(field)
        if value not in (None, "", "nan") and not (isinstance(value, float) and pd.isna(value)):
            present.append(field)
    return ",".join(present)
