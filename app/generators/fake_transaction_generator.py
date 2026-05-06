from __future__ import annotations

import hashlib
import random
from datetime import datetime, timedelta, timezone

import pandas as pd

from app.utils.time_utils import utc_now_iso


def generate_transactions(
    users: pd.DataFrame,
    wallets: pd.DataFrame,
    portfolios: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:
    random.seed(seed)
    rows = []
    tx_types = ["buy", "sell", "transfer", "rebalance"]

    grouped = portfolios.groupby("user_id", sort=False)
    for user_id, user_portfolio in grouped:
        user = users.loc[users["user_id"] == user_id].iloc[0]
        wallet = wallets.loc[wallets["user_id"] == user_id].iloc[0]
        sample_rows = user_portfolio.sample(n=min(len(user_portfolio), random.randint(2, 6)), replace=False, random_state=random.randint(1, 10_000))
        for portfolio_row in sample_rows.itertuples(index=False):
            tx_value = float(portfolio_row.holding_usd_value) * random.uniform(0.05, 0.6)
            tx_amount = float(portfolio_row.holding_amount) * random.uniform(0.05, 0.6)
            timestamp = _random_recent_timestamp(days_back=180)
            rows.append(
                {
                    "record_type": "transaction",
                    "user_id": user_id,
                    "full_name": user["full_name"],
                    "email": user["email"],
                    "wallet_address": wallet.wallet_address,
                    "asset_type": portfolio_row.asset_type,
                    "ticker": portfolio_row.ticker,
                    "asset_name": portfolio_row.asset_name,
                    "sector": portfolio_row.sector,
                    "market_cap": portfolio_row.market_cap,
                    "price": portfolio_row.price,
                    "volume": portfolio_row.volume,
                    "exchange": getattr(portfolio_row, "exchange", None),
                    "tx_hash": _tx_hash(user_id, wallet.wallet_address, portfolio_row.ticker, timestamp),
                    "transaction_type": random.choice(tx_types),
                    "transaction_amount": round(tx_amount, 8),
                    "transaction_usd_value": round(tx_value, 2),
                    "transaction_timestamp": timestamp,
                    "source": "synthetic",
                    "timestamp": utc_now_iso(),
                }
            )

    return pd.DataFrame(rows)


def _tx_hash(user_id: str, wallet_address: str, ticker: str, timestamp: str) -> str:
    digest = hashlib.sha256(f"{user_id}|{wallet_address}|{ticker}|{timestamp}".encode("utf-8")).hexdigest()
    return f"0x{digest[:64]}"


def _random_recent_timestamp(days_back: int = 180) -> str:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days_back)
    delta = end - start
    offset = random.random() * delta.total_seconds()
    return (start + timedelta(seconds=offset)).isoformat()
