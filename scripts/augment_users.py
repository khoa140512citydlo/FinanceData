from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(ROOT := Path(__file__).resolve().parents[1]))

from app.transformers.training_dataset import build_training_dataset, write_training_dataset
from app.transformers.virtual_fill import fill_virtual_values
from app.utils.time_utils import utc_now_iso


TARGET_USERS = 5000
EXTRA_USER_SEED = 4242

FIRST_NAMES = [
    "Alex",
    "Ava",
    "Ben",
    "Chloe",
    "Daniel",
    "Emma",
    "Finn",
    "Grace",
    "Henry",
    "Ivy",
    "Jack",
    "Luna",
    "Mason",
    "Mia",
    "Noah",
    "Olivia",
    "Paul",
    "Quinn",
    "Riley",
    "Sophia",
    "Theo",
    "Uma",
    "Victor",
    "Wendy",
    "Xavier",
    "Yara",
    "Zoe",
]

LAST_NAMES = [
    "Anderson",
    "Brown",
    "Clark",
    "Davis",
    "Evans",
    "Foster",
    "Garcia",
    "Harris",
    "Ivanov",
    "Johnson",
    "Khan",
    "Lopez",
    "Miller",
    "Nguyen",
    "Parker",
    "Quinn",
    "Reed",
    "Smith",
    "Taylor",
    "Wright",
]

DOMAINS = ["example.com", "example.net", "example.org"]
OCCUPATIONS = ["Analyst", "Engineer", "Trader", "Researcher", "Consultant", "Manager", "Developer"]
COUNTRIES = ["US", "VN", "SG", "GB", "DE", "JP", "AU"]
RISK_LEVELS = ["low", "medium", "high", "critical"]
BLOCKCHAINS = ["Ethereum", "Bitcoin", "Solana", "Polygon"]
WALLET_TYPES = ["hot", "cold", "custodial", "hardware"]
STREET_NAMES = [
    "Oak",
    "Pine",
    "Cedar",
    "Maple",
    "Lake",
    "Hill",
    "Park",
    "River",
    "Cherry",
    "Sunset",
    "Forest",
    "Market",
]
STREET_SUFFIXES = ["St", "Ave", "Blvd", "Rd", "Way", "Lane", "Terrace", "Court"]
CITY_NAMES = [
    "Austin",
    "Denver",
    "Seattle",
    "Phoenix",
    "Orlando",
    "Madison",
    "Dallas",
    "Portland",
    "Tampa",
    "Raleigh",
]


def main() -> None:
    base_paths = [
        ROOT / "data" / "exports" / "financial_data.csv",
        ROOT / "data" / "exports" / "financial_data.json",
        ROOT / "data" / "masked" / "financial_data_masked.csv",
        ROOT / "data" / "masked" / "financial_data_masked.json",
        ROOT / "data" / "processed" / "financial_data_unmasked.csv",
        ROOT / "data" / "processed" / "financial_data_unmasked.json",
    ]

    frames = {path: _load_frame(path) for path in base_paths}
    current_users = _current_user_count(frames[ROOT / "data" / "exports" / "financial_data.csv"])
    extra_count = max(0, TARGET_USERS - current_users)
    if extra_count == 0:
        print("No user expansion needed; refreshing derived datasets.")
        extra_rows = pd.DataFrame(columns=frames[ROOT / "data" / "exports" / "financial_data.csv"].columns)
    else:
        extra_rows = _build_extra_rows(extra_count, frames[ROOT / "data" / "exports" / "financial_data.csv"])
    for path, frame in frames.items():
        updated = _append_rows(frame, extra_rows)
        if path.suffix == ".csv":
            _write_csv(updated, path)
        else:
            _write_json(updated, path)

    export_df = _load_frame(ROOT / "data" / "exports" / "financial_data.csv")
    for kind in ("user", "wallet"):
        split_df = export_df[export_df["record_type"] == kind].copy()
        _write_csv(split_df, ROOT / "data" / "exports" / "split" / f"{kind}.csv")
        _write_json(split_df, ROOT / "data" / "exports" / "split" / f"{kind}.json")

    masked_df = _load_frame(ROOT / "data" / "masked" / "financial_data_masked.csv")
    training_df = build_training_dataset(masked_df)
    write_training_dataset(
        training_df,
        ROOT / "data" / "training" / "financial_data_training.json",
        ROOT / "data" / "training" / "financial_data_training.csv",
    )

    print(f"Added {extra_count} users and matching wallets.")


def _build_extra_rows(extra_count: int, base_frame: pd.DataFrame) -> pd.DataFrame:
    extra_users = _generate_users(extra_count)
    start_index = _next_user_index(base_frame)
    extra_users = extra_users.copy()
    extra_users["user_id"] = [f"USR-{idx:05d}" for idx in range(start_index, start_index + extra_count)]
    extra_wallets = _generate_wallets(extra_users)
    extra_wallets = extra_wallets.copy()

    combined = pd.concat([extra_users, extra_wallets], ignore_index=True, sort=False)
    combined = combined.reindex(columns=base_frame.columns, fill_value=None)
    combined = fill_virtual_values(combined)
    combined = combined.reindex(columns=base_frame.columns, fill_value=None)
    return combined


def _next_user_index(df: pd.DataFrame) -> int:
    if "user_id" not in df.columns:
        return 1
    values = df["user_id"].dropna().astype(str)
    matches = [int(match.group(1)) for value in values if (match := re.match(r"USR-(\d{5})$", value))]
    return max(matches, default=0) + 1


def _current_user_count(df: pd.DataFrame) -> int:
    if "record_type" not in df.columns:
        return 0
    return int((df["record_type"] == "user").sum())


def _append_rows(frame: pd.DataFrame, extra_rows: pd.DataFrame) -> pd.DataFrame:
    out = pd.concat([frame, extra_rows], ignore_index=True, sort=False)
    if "record_type" in out.columns:
        order = pd.Categorical(
            out["record_type"],
            categories=["company", "crypto", "user", "wallet", "portfolio", "transaction"],
            ordered=True,
        )
        out = out.assign(_record_order=order).sort_values(
            by=["_record_order", "source", "sector", "market_cap", "ticker"],
            ascending=[True, True, True, False, True],
            na_position="last",
        ).drop(columns=["_record_order"], errors="ignore")
    return out.reset_index(drop=True)


def _load_frame(path: Path) -> pd.DataFrame:
    if path.suffix == ".csv":
        return pd.read_csv(path)
    if path.suffix == ".json":
        with path.open("r", encoding="utf-8-sig") as fh:
            return pd.DataFrame(json.load(fh))
    raise ValueError(f"Unsupported file: {path}")


def _write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8")


def _write_json(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(df.to_dict(orient="records"), ensure_ascii=False, indent=2), encoding="utf-8")


def _generate_users(count: int) -> pd.DataFrame:
    rng = random.Random(EXTRA_USER_SEED)
    rows: list[dict] = []
    for idx in range(1, count + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        email = f"{first.lower()}.{last.lower()}{rng.randint(10, 99)}@{rng.choice(DOMAINS)}"
        phone = _phone_number(rng)
        address = _address(rng)
        rows.append(
            {
                "record_type": "user",
                "user_id": f"USR-{idx:05d}",
                "full_name": full_name,
                "email": email,
                "phone_number": phone,
                "address": address,
                "country": rng.choice(COUNTRIES),
                "occupation": rng.choice(OCCUPATIONS),
                "risk_level": rng.choices(RISK_LEVELS, weights=[45, 25, 20, 10], k=1)[0],
                "source": "synthetic",
                "timestamp": utc_now_iso(),
                "asset_type": None,
            }
        )
    return pd.DataFrame(rows)


def _generate_wallets(users: pd.DataFrame) -> pd.DataFrame:
    rng = random.Random(EXTRA_USER_SEED)
    rows: list[dict] = []
    for _, user in users.iterrows():
        blockchain = rng.choice(BLOCKCHAINS)
        seed_text = f"{user['user_id']}|{user['email']}|{blockchain}"
        rows.append(
            {
                "record_type": "wallet",
                "user_id": user["user_id"],
                "wallet_address": _wallet_address(blockchain, seed_text),
                "blockchain": blockchain,
                "wallet_type": rng.choice(WALLET_TYPES),
                "source": "synthetic",
                "timestamp": utc_now_iso(),
            }
        )
    return pd.DataFrame(rows)


def _wallet_address(blockchain: str, seed: str) -> str:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    if blockchain == "Ethereum":
        return f"0x{digest[:40]}"
    if blockchain == "Bitcoin":
        return f"bc1q{digest[:39]}"
    if blockchain == "Solana":
        return digest[:44]
    return f"0x{digest[:40]}"


def _phone_number(rng: random.Random) -> str:
    area = rng.randint(200, 999)
    exchange = rng.randint(200, 999)
    line = rng.randint(1000, 9999)
    if rng.random() < 0.5:
        return f"+1-{area}-{exchange}-{line}"
    return f"({area}){exchange}-{line}"


def _address(rng: random.Random) -> str:
    number = rng.randint(10, 99999)
    street = rng.choice(STREET_NAMES)
    suffix = rng.choice(STREET_SUFFIXES)
    city = rng.choice(CITY_NAMES)
    state = rng.choice(["CA", "NY", "TX", "FL", "WA", "IL", "GA", "NC", "VA", "NJ"])
    postal = rng.randint(10000, 99999)
    return f"{number} {street} {suffix}, {city}, {state} {postal:05d}"


if __name__ == "__main__":
    main()
