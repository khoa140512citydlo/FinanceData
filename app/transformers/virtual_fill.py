from __future__ import annotations

import hashlib

import pandas as pd


def fill_virtual_values(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    filled = df.copy()
    for idx, row in filled.iterrows():
        record_type = str(row.get("record_type") or "company").lower()
        ticker = str(row.get("ticker") or row.get("user_id") or f"row-{idx}")
        seed = f"{record_type}|{ticker}|{idx}"

        if record_type in {"company", "crypto", "market"}:
            filled.at[idx, "exchange"] = filled.at[idx, "exchange"] or "Synthetic"

        elif record_type == "user":
            filled.at[idx, "ticker"] = filled.at[idx, "ticker"] or f"USR-{filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_name"] = filled.at[idx, "asset_name"] or filled.at[idx, "full_name"] or f"User {filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_type"] = filled.at[idx, "asset_type"] or "SyntheticUser"
            filled.at[idx, "sector"] = filled.at[idx, "sector"] or "Identity"
            filled.at[idx, "market_cap"] = filled.at[idx, "market_cap"] if pd.notna(filled.at[idx, "market_cap"]) else 0.0
            filled.at[idx, "price"] = filled.at[idx, "price"] if pd.notna(filled.at[idx, "price"]) else 0.0
            filled.at[idx, "volume"] = filled.at[idx, "volume"] if pd.notna(filled.at[idx, "volume"]) else 0.0
            filled.at[idx, "exchange"] = filled.at[idx, "exchange"] or "Synthetic"
            filled.at[idx, "wallet_address"] = filled.at[idx, "wallet_address"] or _synthetic_wallet(seed)
            filled.at[idx, "blockchain"] = filled.at[idx, "blockchain"] or "Synthetic"
            filled.at[idx, "wallet_type"] = filled.at[idx, "wallet_type"] or "reference"
            filled.at[idx, "holding_amount"] = filled.at[idx, "holding_amount"] if pd.notna(filled.at[idx, "holding_amount"]) else 0.0
            filled.at[idx, "holding_usd_value"] = filled.at[idx, "holding_usd_value"] if pd.notna(filled.at[idx, "holding_usd_value"]) else 0.0
            filled.at[idx, "portfolio_risk"] = filled.at[idx, "portfolio_risk"] or "low"
            filled.at[idx, "tx_hash"] = filled.at[idx, "tx_hash"] or _synthetic_hash(seed)
            filled.at[idx, "transaction_type"] = filled.at[idx, "transaction_type"] or "profile"
            filled.at[idx, "transaction_amount"] = filled.at[idx, "transaction_amount"] if pd.notna(filled.at[idx, "transaction_amount"]) else 0.0
            filled.at[idx, "transaction_usd_value"] = filled.at[idx, "transaction_usd_value"] if pd.notna(filled.at[idx, "transaction_usd_value"]) else 0.0
            filled.at[idx, "transaction_timestamp"] = filled.at[idx, "transaction_timestamp"] or filled.at[idx, "timestamp"]
        elif record_type == "wallet":
            filled.at[idx, "ticker"] = filled.at[idx, "ticker"] or f"WLT-{filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_name"] = filled.at[idx, "asset_name"] or f"Wallet {filled.at[idx, 'wallet_address']}"
            filled.at[idx, "asset_type"] = filled.at[idx, "asset_type"] or "SyntheticWallet"
            filled.at[idx, "sector"] = filled.at[idx, "sector"] or "Identity"
            filled.at[idx, "market_cap"] = filled.at[idx, "market_cap"] if pd.notna(filled.at[idx, "market_cap"]) else 0.0
            filled.at[idx, "price"] = filled.at[idx, "price"] if pd.notna(filled.at[idx, "price"]) else 0.0
            filled.at[idx, "volume"] = filled.at[idx, "volume"] if pd.notna(filled.at[idx, "volume"]) else 0.0
            filled.at[idx, "exchange"] = filled.at[idx, "exchange"] or "Synthetic"
            filled.at[idx, "holding_amount"] = filled.at[idx, "holding_amount"] if pd.notna(filled.at[idx, "holding_amount"]) else 0.0
            filled.at[idx, "holding_usd_value"] = filled.at[idx, "holding_usd_value"] if pd.notna(filled.at[idx, "holding_usd_value"]) else 0.0
            filled.at[idx, "portfolio_risk"] = filled.at[idx, "portfolio_risk"] or "low"
            filled.at[idx, "transaction_type"] = filled.at[idx, "transaction_type"] or "wallet"
            filled.at[idx, "transaction_amount"] = filled.at[idx, "transaction_amount"] if pd.notna(filled.at[idx, "transaction_amount"]) else 0.0
            filled.at[idx, "transaction_usd_value"] = filled.at[idx, "transaction_usd_value"] if pd.notna(filled.at[idx, "transaction_usd_value"]) else 0.0
            filled.at[idx, "transaction_timestamp"] = filled.at[idx, "transaction_timestamp"] or filled.at[idx, "timestamp"]
            filled.at[idx, "tx_hash"] = filled.at[idx, "tx_hash"] or _synthetic_hash(seed)
        elif record_type == "portfolio":
            filled.at[idx, "ticker"] = filled.at[idx, "ticker"] or f"PF-{filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_name"] = filled.at[idx, "asset_name"] or f"Portfolio {filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_type"] = filled.at[idx, "asset_type"] or "SyntheticPortfolio"
            filled.at[idx, "sector"] = filled.at[idx, "sector"] or "Portfolio"
            filled.at[idx, "exchange"] = filled.at[idx, "exchange"] or "Synthetic"
            filled.at[idx, "holding_amount"] = filled.at[idx, "holding_amount"] if pd.notna(filled.at[idx, "holding_amount"]) else 0.0
            filled.at[idx, "holding_usd_value"] = filled.at[idx, "holding_usd_value"] if pd.notna(filled.at[idx, "holding_usd_value"]) else 0.0
            filled.at[idx, "portfolio_risk"] = filled.at[idx, "portfolio_risk"] or "low"
            filled.at[idx, "tx_hash"] = filled.at[idx, "tx_hash"] or _synthetic_hash(seed)
            filled.at[idx, "transaction_type"] = filled.at[idx, "transaction_type"] or "hold"
            filled.at[idx, "transaction_amount"] = filled.at[idx, "transaction_amount"] if pd.notna(filled.at[idx, "transaction_amount"]) else 0.0
            filled.at[idx, "transaction_usd_value"] = filled.at[idx, "transaction_usd_value"] if pd.notna(filled.at[idx, "transaction_usd_value"]) else 0.0
            filled.at[idx, "transaction_timestamp"] = filled.at[idx, "transaction_timestamp"] or filled.at[idx, "timestamp"]
        elif record_type == "transaction":
            filled.at[idx, "ticker"] = filled.at[idx, "ticker"] or f"TX-{filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_name"] = filled.at[idx, "asset_name"] or f"Transaction {filled.at[idx, 'user_id']}"
            filled.at[idx, "asset_type"] = filled.at[idx, "asset_type"] or "SyntheticTransaction"
            filled.at[idx, "sector"] = filled.at[idx, "sector"] or "Transaction"
            filled.at[idx, "exchange"] = filled.at[idx, "exchange"] or "Synthetic"
            filled.at[idx, "holding_amount"] = filled.at[idx, "holding_amount"] if pd.notna(filled.at[idx, "holding_amount"]) else 0.0
            filled.at[idx, "holding_usd_value"] = filled.at[idx, "holding_usd_value"] if pd.notna(filled.at[idx, "holding_usd_value"]) else 0.0
            filled.at[idx, "portfolio_risk"] = filled.at[idx, "portfolio_risk"] or "low"
        if _is_missing(filled.at[idx, "ticker"]):
            prefix = {
                "user": "USR",
                "wallet": "WLT",
                "portfolio": "PF",
                "transaction": "TX",
            }.get(record_type, "MKT")
            base = filled.at[idx, "user_id"] if not _is_missing(filled.at[idx, "user_id"]) else ticker
            filled.at[idx, "ticker"] = f"{prefix}-{base}"

        if _is_missing(filled.at[idx, "asset_name"]):
            filled.at[idx, "asset_name"] = f"{record_type.title()} {filled.at[idx, 'ticker']}"
        if _is_missing(filled.at[idx, "sector"]):
            filled.at[idx, "sector"] = {
                "user": "Identity",
                "wallet": "Identity",
                "portfolio": "Portfolio",
                "transaction": "Transaction",
            }.get(record_type, "Synthetic")
        if _is_missing(filled.at[idx, "exchange"]):
            filled.at[idx, "exchange"] = "Synthetic"
        if record_type not in {"company", "crypto", "market"} and _is_missing(filled.at[idx, "blockchain"]):
            filled.at[idx, "blockchain"] = "Synthetic"
        if record_type not in {"company", "crypto", "market"} and _is_missing(filled.at[idx, "wallet_type"]):
            filled.at[idx, "wallet_type"] = "reference"
        if _is_missing(filled.at[idx, "volume"]):
            filled.at[idx, "volume"] = 0.0
    return filled


def _synthetic_user_id(seed: str) -> str:
    return f"USR-{hashlib.sha256(seed.encode('utf-8')).hexdigest()[:8].upper()}"


def _synthetic_wallet(seed: str) -> str:
    digest = hashlib.sha256(f"wallet|{seed}".encode("utf-8")).hexdigest()
    return f"0x{digest[:40]}"


def _synthetic_hash(seed: str) -> str:
    digest = hashlib.sha256(f"tx|{seed}".encode("utf-8")).hexdigest()
    return f"0x{digest[:64]}"


def _is_missing(value) -> bool:
    return value is None or (isinstance(value, float) and pd.isna(value)) or value == "" or str(value).lower() == "nan"
