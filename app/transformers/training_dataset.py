from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

PII_FIELDS = {"user_id", "full_name", "email", "phone_number", "address"}
PSI_FIELDS = {
    "risk_level",
    "wallet_address",
    "holding_amount",
    "holding_usd_value",
    "portfolio_risk",
    "tx_hash",
    "transaction_amount",
    "transaction_usd_value",
    "transaction_timestamp",
}

PLACEHOLDERS = {
    "user_id": "[USER_ID]",
    "full_name": "[FULL_NAME]",
    "email": "[EMAIL]",
    "phone_number": "[PHONE_NUMBER]",
    "address": "[ADDRESS]",
    "risk_level": "[RISK_LEVEL]",
    "wallet_address": "[WALLET_ADDRESS]",
    "holding_amount": "[HOLDING_AMOUNT]",
    "holding_usd_value": "[HOLDING_USD_VALUE]",
    "portfolio_risk": "[PORTFOLIO_RISK]",
    "tx_hash": "[TX_HASH]",
    "transaction_amount": "[TRANSACTION_AMOUNT]",
    "transaction_usd_value": "[TRANSACTION_USD_VALUE]",
    "transaction_timestamp": "[TRANSACTION_TIMESTAMP]",
}


def build_training_dataset(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    rows: list[dict] = []
    for idx, row in df.reset_index(drop=True).iterrows():
        record_type = str(row.get("record_type") or "unknown").lower()
        field_labels = _field_labels_for_row(row)
        text = _render_text(row, field_labels, idx)
        rows.append(
            {
                "record_id": f"{record_type}-{idx + 1:05d}",
                "record_type": record_type,
                "data_origin": _data_origin(record_type),
                "text": text,
                "field_labels": field_labels,
                "source": row.get("source"),
                "timestamp": row.get("timestamp"),
                "ticker": row.get("ticker"),
                "asset_type": row.get("asset_type"),
            }
        )

    return pd.DataFrame(rows)


def write_training_dataset(df: pd.DataFrame, json_path: Path, csv_path: Path) -> tuple[Path, Path]:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    json_payload = df.copy()
    json_path.write_text(json.dumps(json_payload.to_dict(orient="records"), ensure_ascii=False, indent=2), encoding="utf-8")
    csv_payload = df.copy()
    csv_payload["field_labels"] = csv_payload["field_labels"].apply(lambda value: json.dumps(value, ensure_ascii=False))
    csv_payload.to_csv(csv_path, index=False, encoding="utf-8")
    return json_path, csv_path


def _field_labels_for_row(row: pd.Series) -> dict[str, str]:
    labels: dict[str, str] = {}
    for field, value in row.items():
        if field in {"field_labels"}:
            continue
        if pd.isna(value) or value in (None, ""):
            labels[field] = "NONE"
        elif field in PII_FIELDS:
            labels[field] = "PII"
        elif field in PSI_FIELDS:
            labels[field] = "PSI"
        else:
            labels[field] = "NONE"
    return labels


def _render_text(row: pd.Series, field_labels: dict[str, str], idx: int) -> str:
    record_type = str(row.get("record_type") or "").lower()
    template_index = idx % 3

    if record_type == "company":
        return _render_public_market(row, template_index, "company")
    if record_type == "crypto":
        return _render_public_market(row, template_index, "crypto")
    if record_type == "user":
        return _render_user(row, template_index)
    if record_type == "wallet":
        return _render_wallet(row, template_index)
    if record_type == "portfolio":
        return _render_portfolio(row, template_index)
    if record_type == "transaction":
        return _render_transaction(row, template_index)
    return _render_generic(row, field_labels)


def _render_public_market(row: pd.Series, template_index: int, kind: str) -> str:
    ticker = _public_value(row, "ticker")
    asset_name = _public_value(row, "asset_name")
    asset_type = _public_value(row, "asset_type")
    sector = _public_value(row, "sector")
    market_cap = _public_value(row, "market_cap")
    price = _public_value(row, "price")
    volume = _public_value(row, "volume")
    source = _public_value(row, "source")

    if template_index == 0:
        return f"{asset_name} ({ticker}) is a {asset_type} in {sector}. Market cap {market_cap}, price {price}, and volume {volume}. Source {source}."
    if template_index == 1:
        return f"Market snapshot for {asset_name} ({ticker}): {asset_type} in {sector} with market cap {market_cap}, trading at {price} on volume {volume}."
    return f"{ticker} / {asset_name} is a {asset_type} from {sector}. Latest price {price}, market cap {market_cap}, volume {volume}, source {source}."


def _render_user(row: pd.Series, template_index: int) -> str:
    full_name = _placeholder("full_name")
    email = _placeholder("email")
    phone = _placeholder("phone_number")
    address = _placeholder("address")
    country = _public_value(row, "country")
    occupation = _public_value(row, "occupation")
    risk_level = _placeholder("risk_level")

    if template_index == 0:
        return f"User profile: {full_name} can be reached at {email} or {phone}. Address: {address}. Country {country}. Occupation {occupation}. Risk: {risk_level}."
    if template_index == 1:
        return f"Account summary for {full_name}: email {email}, phone {phone}, address {address}, country {country}, role {occupation}, risk {risk_level}."
    return f"Identity record for {full_name} includes contact {email}, {phone}, and {address}, with country {country} and occupation {occupation}. Risk level {risk_level}."


def _render_wallet(row: pd.Series, template_index: int) -> str:
    user_id = _placeholder("user_id")
    blockchain = _public_value(row, "blockchain")
    wallet_type = _public_value(row, "wallet_type")
    wallet_address = _placeholder("wallet_address")

    if template_index == 0:
        return f"Wallet profile for {user_id} uses {blockchain} with a {wallet_type} wallet. Wallet address {wallet_address}."
    if template_index == 1:
        return f"Linked wallet for {user_id}: {wallet_address} on {blockchain}, wallet type {wallet_type}."
    return f"Wallet record for {user_id} lists a {wallet_type} wallet on {blockchain} at {wallet_address}."


def _render_portfolio(row: pd.Series, template_index: int) -> str:
    user_id = _placeholder("user_id")
    ticker = _public_value(row, "ticker")
    asset_name = _public_value(row, "asset_name")
    holding_amount = _placeholder("holding_amount")
    holding_usd_value = _placeholder("holding_usd_value")
    portfolio_risk = _placeholder("portfolio_risk")

    if template_index == 0:
        return f"Portfolio for {user_id} holds {ticker} ({asset_name}). Holding amount {holding_amount}, value {holding_usd_value}, portfolio risk {portfolio_risk}."
    if template_index == 1:
        return f"Investment snapshot for {user_id}: {ticker} / {asset_name} with holding {holding_amount} worth {holding_usd_value}. Risk {portfolio_risk}."
    return f"Portfolio position for {user_id} shows {ticker} ({asset_name}) at {holding_amount} units and {holding_usd_value} in value. Risk {portfolio_risk}."


def _render_transaction(row: pd.Series, template_index: int) -> str:
    user_id = _placeholder("user_id")
    ticker = _public_value(row, "ticker")
    asset_name = _public_value(row, "asset_name")
    transaction_timestamp = _placeholder("transaction_timestamp")
    tx_hash = _placeholder("tx_hash")
    transaction_type = _public_value(row, "transaction_type")
    transaction_amount = _placeholder("transaction_amount")
    transaction_usd_value = _placeholder("transaction_usd_value")

    if template_index == 0:
        return f"Transaction for {user_id} on {transaction_timestamp} references {ticker} ({asset_name}). Hash {tx_hash}, type {transaction_type}, amount {transaction_amount}, value {transaction_usd_value}."
    if template_index == 1:
        return f"Activity log: {user_id} performed a {transaction_type} for {ticker} ({asset_name}) with hash {tx_hash}, amount {transaction_amount}, and USD value {transaction_usd_value} at {transaction_timestamp}."
    return f"Ledger entry for {user_id}: {transaction_type} involving {ticker} ({asset_name}) at {transaction_timestamp}, hash {tx_hash}, amount {transaction_amount}, value {transaction_usd_value}."


def _render_generic(row: pd.Series, field_labels: dict[str, str]) -> str:
    parts: list[str] = []
    for field, value in row.items():
        if field_labels.get(field) == "PII" or field_labels.get(field) == "PSI":
            parts.append(f"{field}={_placeholder(field)}")
        elif pd.notna(value) and value not in (None, ""):
            parts.append(f"{field}={value}")
    return "; ".join(parts)


def _placeholder(field: str) -> str:
    return PLACEHOLDERS.get(field, f"[{field.upper()}]")


def _public_value(row: pd.Series, field: str) -> str:
    value = row.get(field)
    if value is None or (isinstance(value, float) and pd.isna(value)) or value == "":
        return "unknown"
    return str(value)


def _data_origin(record_type: str) -> str:
    return "api" if record_type in {"company", "crypto"} else "synthetic"
