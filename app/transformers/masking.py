from __future__ import annotations

import re

import pandas as pd


def mask_email(value: str | None) -> str | None:
    if not value or "@" not in str(value):
        return value
    local, domain = str(value).split("@", 1)
    if not local:
        return value
    return f"{local[0]}***@{domain}"


def mask_wallet(value: str | None) -> str | None:
    if not value:
        return value
    text = str(value)
    if text.startswith("0x") and len(text) > 10:
        return f"{text[:6]}**********"
    if len(text) > 8:
        return f"{text[:4]}********"
    return text


def mask_address(value: str | None) -> str | None:
    if not value:
        return value
    return re.sub(r"\d", "*", str(value))


def apply_masking(df: pd.DataFrame) -> pd.DataFrame:
    masked = df.copy()
    if "email" in masked.columns:
        masked["masked_email"] = masked["email"].apply(mask_email)
    else:
        masked["masked_email"] = None
    if "wallet_address" in masked.columns:
        masked["masked_wallet"] = masked["wallet_address"].apply(mask_wallet)
    else:
        masked["masked_wallet"] = None
    if "address" in masked.columns:
        masked["masked_address"] = masked["address"].apply(mask_address)
    else:
        masked["masked_address"] = None
    return masked
