from __future__ import annotations

import pandas as pd


CRYPTO_SUFFIXES = ("-USD", "-USDT", "-USDC")
STOCK_QUOTE_TYPES = {"EQUITY", "ETF", "MUTUALFUND"}


def enrich_financial_data(df: pd.DataFrame, default_sector: str = "Financial Services") -> pd.DataFrame:
    if df.empty:
        return df

    enriched = df.copy()
    enriched["asset_type"] = enriched.apply(_asset_type, axis=1)
    enriched["sector"] = enriched.apply(
        lambda row: row["sector"] if pd.notna(row["sector"]) and row["sector"] else _default_sector(row, default_sector),
        axis=1,
    )
    return enriched


def _asset_type(row: pd.Series) -> str:
    ticker = str(row.get("ticker") or "").upper()
    quote_type = str(row.get("quote_type") or "").upper()
    if ticker.endswith(CRYPTO_SUFFIXES) or quote_type == "CRYPTOCURRENCY":
        return "Crypto"
    if quote_type in STOCK_QUOTE_TYPES or ticker:
        return "Stock"
    return "Other"


def _default_sector(row: pd.Series, default_sector: str) -> str:
    return "Cryptocurrency" if row.get("asset_type") == "Crypto" else default_sector
