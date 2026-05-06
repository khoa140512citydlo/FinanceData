from __future__ import annotations

import re
from typing import Any

import pandas as pd


FIELD_MAP = {
    "marketCap": "market_cap",
    "quoteType": "quote_type",
}

OUTPUT_COLUMNS = [
    "ticker",
    "name",
    "sector",
    "market_cap",
    "price",
    "volume",
    "currency",
    "source",
    "timestamp",
    "asset_type",
]

INTERNAL_COLUMNS = OUTPUT_COLUMNS + ["quote_type"]


def normalize_records(records: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(records)
    if df.empty:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    df = df.rename(columns=FIELD_MAP)
    for column in ("market_cap", "price", "volume"):
        if column in df.columns:
            df[column] = df[column].apply(parse_number)

    for column in OUTPUT_COLUMNS:
        if column not in df.columns:
            df[column] = None

    if "quote_type" not in df.columns:
        df["quote_type"] = None

    return df[INTERNAL_COLUMNS]


def parse_number(value: Any) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip().replace(",", "")
    if not text or text in {"-", "N/A", "None"}:
        return None

    multiplier = 1.0
    suffixes = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000, "T": 1_000_000_000_000}
    suffix = text[-1].upper()
    if suffix in suffixes:
        multiplier = suffixes[suffix]
        text = text[:-1]

    match = re.search(r"-?\d+(\.\d+)?", text)
    return float(match.group(0)) * multiplier if match else None
