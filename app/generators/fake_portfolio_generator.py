from __future__ import annotations

import random

import numpy as np
import pandas as pd

from app.utils.time_utils import utc_now_iso


def generate_portfolios(users: pd.DataFrame, wallets: pd.DataFrame, assets: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    random.seed(seed)
    np.random.seed(seed)
    asset_frame = assets.drop_duplicates(subset=["ticker", "asset_type"]).reset_index(drop=True)
    rows = []

    for _, user in users.iterrows():
        wallet = wallets.loc[wallets["user_id"] == user["user_id"]].iloc[0]
        n_holdings = random.randint(2, 6)
        sample_assets = asset_frame.sample(n=min(n_holdings, len(asset_frame)), replace=False, random_state=random.randint(1, 10_000))
        base_portfolio_value = _portfolio_value_for_risk(str(user["risk_level"]))
        allocated_values = _allocate_values(base_portfolio_value, len(sample_assets))

        for asset_row, holding_value in zip(sample_assets.itertuples(index=False), allocated_values):
            price = float(asset_row.price) if asset_row.price not in (None, "") else 0.0
            holding_amount = round(holding_value / price, 8) if price else 0.0
            rows.append(
                {
                    "record_type": "portfolio",
                    "user_id": user["user_id"],
                    "full_name": user["full_name"],
                    "email": user["email"],
                    "wallet_address": wallet.wallet_address,
                    "asset_type": asset_row.asset_type,
                    "ticker": asset_row.ticker,
                    "asset_name": getattr(asset_row, "name", getattr(asset_row, "asset_name", asset_row.ticker)),
                    "sector": asset_row.sector,
                    "market_cap": asset_row.market_cap,
                    "price": asset_row.price,
                    "volume": asset_row.volume,
                    "exchange": getattr(asset_row, "exchange", None),
                    "holding_amount": holding_amount,
                    "holding_usd_value": round(float(holding_value), 2),
                    "portfolio_risk": _portfolio_risk_label(base_portfolio_value),
                    "source": "synthetic",
                    "timestamp": utc_now_iso(),
                }
            )

    return pd.DataFrame(rows)


def _portfolio_value_for_risk(risk_level: str) -> float:
    mapping = {
        "low": 2500,
        "medium": 25000,
        "high": 150000,
        "critical": 750000,
    }
    return mapping.get(risk_level.lower(), 10000)


def _portfolio_risk_label(total_value: float) -> str:
    if total_value >= 500000:
        return "critical"
    if total_value >= 100000:
        return "high"
    if total_value >= 10000:
        return "medium"
    return "low"


def _allocate_values(total: float, n: int) -> list[float]:
    weights = np.random.dirichlet(np.ones(n), size=1)[0]
    return list(total * weights)
