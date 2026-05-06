from __future__ import annotations

import hashlib
import random

import pandas as pd
from eth_account import Account

from app.utils.time_utils import utc_now_iso


def _synthetic_wallet(blockchain: str, seed: str) -> str:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    if blockchain == "Ethereum":
        return Account.create(digest).address
    if blockchain == "Bitcoin":
        return f"bc1q{digest[:39]}"
    if blockchain == "Solana":
        return digest[:44]
    return f"0x{digest[:40]}"


def generate_wallets(users: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    random.seed(seed)
    rows = []
    blockchains = ["Ethereum", "Bitcoin", "Solana", "Polygon"]
    wallet_types = ["hot", "cold", "custodial", "hardware"]

    for _, user in users.iterrows():
        blockchain = random.choice(blockchains)
        seed_text = f"{user['user_id']}|{user['email']}|{blockchain}"
        rows.append(
            {
                "record_type": "wallet",
                "user_id": user["user_id"],
                "wallet_address": _synthetic_wallet(blockchain, seed_text),
                "blockchain": blockchain,
                "wallet_type": random.choice(wallet_types),
                "source": "synthetic",
                "timestamp": utc_now_iso(),
            }
        )

    return pd.DataFrame(rows)
