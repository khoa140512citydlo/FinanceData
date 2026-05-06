from __future__ import annotations

import pandas as pd


RISK_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def classify_psi(df: pd.DataFrame) -> pd.DataFrame:
    classified = df.copy()
    classified["psi_level"] = classified.apply(_psi_level_for_row, axis=1)
    classified["risk_level"] = classified.apply(_risk_level_for_row, axis=1)
    return classified


def _psi_level_for_row(row: pd.Series) -> str:
    record_type = str(row.get("record_type") or "").lower()
    if record_type in {"company", "crypto", "market"}:
        return "low"

    holding_value = _to_float(row.get("holding_usd_value"))
    tx_value = _to_float(row.get("transaction_usd_value"))
    portfolio_risk = str(row.get("portfolio_risk") or "").lower()
    base = holding_value if holding_value is not None else tx_value or 0.0

    if portfolio_risk == "critical" or base >= 500000:
        return "critical"
    if portfolio_risk == "high" or base >= 100000:
        return "high"
    if portfolio_risk == "medium" or base >= 10000:
        return "medium"
    return "low"


def _risk_level_for_row(row: pd.Series) -> str:
    record_type = str(row.get("record_type") or "").lower()
    if record_type == "user":
        return str(row.get("risk_level") or "low").lower()
    if record_type in {"company", "crypto", "market"}:
        return "low"
    user_risk = str(row.get("risk_level") or "low").lower()
    financial_risk = str(row.get("portfolio_risk") or row.get("psi_level") or "low").lower()
    return _max_risk(user_risk, financial_risk)


def _to_float(value) -> float | None:
    try:
        if value is None or value == "":
            return None
        return float(value)
    except Exception:
        return None


def _max_risk(*levels: str) -> str:
    normalized = [level.lower() for level in levels if level]
    if not normalized:
        return "low"
    return max(normalized, key=lambda level: RISK_ORDER.get(level, 0))
