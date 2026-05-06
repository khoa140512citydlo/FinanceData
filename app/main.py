from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml
from loguru import logger

from app.collectors.yahoo.crypto_collector import CryptoCollector
from app.collectors.yahoo.sector_collector import SectorCollector
from app.collectors.yahoo.ticker_collector import TickerCollector
from app.config.settings import PROJECT_ROOT, settings
from app.generators.fake_portfolio_generator import generate_portfolios
from app.generators.fake_transaction_generator import generate_transactions
from app.generators.fake_user_generator import UserGeneratorConfig, generate_users
from app.generators.fake_wallet_generator import generate_wallets
from app.parsers.financial_parser import FinancialParser
from app.parsers.html_parser import HtmlParser
from app.storage.csv_writer import CsvWriter
from app.storage.json_writer import JsonWriter
from app.transformers.enrich import enrich_financial_data
from app.transformers.psi_classifier import classify_psi
from app.transformers.normalize import normalize_records
from app.transformers.training_dataset import build_training_dataset, write_training_dataset
from app.transformers.virtual_fill import fill_virtual_values
from app.utils.logger import setup_logger
from app.utils.validator import ensure_columns, validate_assets


FINAL_COLUMNS = [
    "record_type",
    "ticker",
    "asset_name",
    "asset_type",
    "sector",
    "market_cap",
    "price",
    "volume",
    "exchange",
    "user_id",
    "full_name",
    "email",
    "phone_number",
    "address",
    "country",
    "occupation",
    "risk_level",
    "wallet_address",
    "blockchain",
    "wallet_type",
    "holding_amount",
    "holding_usd_value",
    "portfolio_risk",
    "tx_hash",
    "transaction_type",
    "transaction_amount",
    "transaction_usd_value",
    "transaction_timestamp",
    "source",
    "timestamp",
]

MARKET_CONTEXT_COLUMNS = [
    "user_id",
    "full_name",
    "email",
    "phone_number",
    "address",
    "country",
    "occupation",
    "risk_level",
    "wallet_address",
    "blockchain",
    "wallet_type",
    "holding_amount",
    "holding_usd_value",
    "portfolio_risk",
    "tx_hash",
    "transaction_type",
    "transaction_amount",
    "transaction_usd_value",
    "transaction_timestamp",
]


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def collect_paginated_records(
    collector,
    parser: FinancialParser,
    page: dict,
    crypto: bool = False,
) -> list[dict]:
    records: list[dict] = []
    page_size = int(page.get("page_size", 100))
    max_pages = int(page.get("max_pages", 1))
    for page_index in range(max_pages):
        start = page_index * page_size
        raw_name = f"{page['raw_name']}_p{page_index + 1:02d}"
        params = {"count": page_size, "start": start}
        html = collector.collect_page(page["url"], raw_name, params=params)
        parsed = parser.parse_sector_html(
            html,
            source=page["source"],
            sector=page["sector"],
            quote_type="CRYPTOCURRENCY" if crypto else None,
        )
        if not parsed:
            break
        records.extend(parsed)
        if len(parsed) < page_size:
            break
    return records


def build_market_frame() -> pd.DataFrame:
    sector_collector = SectorCollector()
    ticker_collector = TickerCollector()
    crypto_collector = CryptoCollector(ticker_collector)
    html_parser = HtmlParser()
    financial_parser = FinancialParser()

    page_config = load_yaml(PROJECT_ROOT / "app" / "config" / "pages.yaml")
    records: list[dict] = []

    for page in page_config.get("sector_pages", []):
        records.extend(collect_paginated_records(sector_collector, financial_parser, page))
    for page in page_config.get("market_pages", []):
        records.extend(collect_paginated_records(sector_collector, financial_parser, page))
    for page in page_config.get("crypto_pages", []):
        records.extend(collect_paginated_records(crypto_collector, financial_parser, page, crypto=True))

    homepage_html = sector_collector.collect_homepage()
    discovered_tickers = html_parser.extract_tickers(homepage_html)
    logger.info("Discovered {} public stock symbols", len(discovered_tickers))

    normalized = normalize_records(records)
    market_df = enrich_financial_data(normalized)
    market_df = market_df.rename(columns={"name": "asset_name"})
    market_df["record_type"] = market_df["asset_type"].map({"Stock": "company", "Crypto": "crypto"}).fillna("market")
    market_df["exchange"] = market_df.get("exchange")
    for column in MARKET_CONTEXT_COLUMNS:
        market_df[column] = None
    return market_df


def merge_user_context(df: pd.DataFrame, users: pd.DataFrame) -> pd.DataFrame:
    merged = df.copy()
    user_cols = [
        "user_id",
        "full_name",
        "email",
        "phone_number",
        "address",
        "country",
        "occupation",
        "risk_level",
    ]
    context = users[user_cols].drop_duplicates(subset=["user_id"])
    merged = merged.merge(context, on="user_id", how="left", suffixes=("", "_user"))
    for column in user_cols[1:]:
        user_column = f"{column}_user"
        if user_column in merged.columns:
            merged[column] = merged[column].fillna(merged[user_column])
            merged = merged.drop(columns=[user_column])
    return merged


def finalize_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = ensure_columns(df, FINAL_COLUMNS)
    out = out[FINAL_COLUMNS]
    return out


def build_synthetic_frames(
    assets: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    users = generate_users(UserGeneratorConfig(count=settings.synthetic_user_count, seed=settings.synthetic_seed))
    wallets = generate_wallets(users, seed=settings.synthetic_seed)
    portfolios = generate_portfolios(users, wallets, assets, seed=settings.synthetic_seed)
    transactions = generate_transactions(users, wallets, portfolios, seed=settings.synthetic_seed)

    users = classify_psi(users)
    wallets = merge_user_context(wallets, users)
    wallets = classify_psi(wallets)
    wallets["record_type"] = "wallet"
    wallets["asset_type"] = None
    wallets["asset_name"] = None

    portfolios = merge_user_context(portfolios, users)
    portfolios = classify_psi(portfolios)
    portfolios["record_type"] = "portfolio"

    transactions = merge_user_context(transactions, users)
    transactions = classify_psi(transactions)
    transactions["record_type"] = "transaction"

    users["record_type"] = "user"
    users["asset_type"] = None
    users["asset_name"] = None
    users["wallet_address"] = None
    users["blockchain"] = None
    users["wallet_type"] = None
    users["holding_amount"] = None
    users["holding_usd_value"] = None
    users["portfolio_risk"] = None
    users["tx_hash"] = None
    users["transaction_type"] = None
    users["transaction_amount"] = None
    users["transaction_usd_value"] = None
    users["transaction_timestamp"] = None

    wallets["asset_name"] = None
    wallets["holding_amount"] = None
    wallets["holding_usd_value"] = None
    wallets["portfolio_risk"] = None
    wallets["tx_hash"] = None
    wallets["transaction_type"] = None
    wallets["transaction_amount"] = None
    wallets["transaction_usd_value"] = None
    wallets["transaction_timestamp"] = None

    portfolios["asset_name"] = portfolios["asset_name"].fillna(portfolios["ticker"])
    portfolios["tx_hash"] = None
    portfolios["transaction_type"] = None
    portfolios["transaction_amount"] = None
    portfolios["transaction_usd_value"] = None
    portfolios["transaction_timestamp"] = None

    transactions["holding_amount"] = None
    transactions["holding_usd_value"] = None
    transactions["portfolio_risk"] = None

    synthetic = pd.concat([users, wallets, portfolios, transactions], ignore_index=True, sort=False)
    synthetic = finalize_frame(synthetic)
    return users, wallets, portfolios, transactions, synthetic


def run_pipeline() -> Path:
    setup_logger()
    logger.info("Starting public-only Yahoo Finance research pipeline")

    market_df = build_market_frame()
    market_assets = market_df[market_df["asset_type"].isin(["Stock", "Crypto"])].copy()
    market_assets = market_assets.rename(columns={"name": "asset_name"})
    market_assets = market_assets.drop_duplicates(subset=["ticker", "asset_type"], keep="first")
    validate_assets(market_assets)

    users_df, wallets_df, portfolios_df, transactions_df, synthetic_df = build_synthetic_frames(market_assets)
    market_df["record_type"] = market_df["asset_type"].map({"Stock": "company", "Crypto": "crypto"}).fillna("market")
    market_df["asset_name"] = market_df["asset_name"].fillna(market_df["ticker"])
    market_df = finalize_frame(market_df)

    combined_unmasked = pd.concat(
        [market_df, users_df, wallets_df, portfolios_df, transactions_df],
        ignore_index=True,
        sort=False,
    )
    combined_unmasked = fill_virtual_values(combined_unmasked)
    combined_unmasked = finalize_frame(combined_unmasked)

    combined_masked = pd.concat([market_df, synthetic_df], ignore_index=True, sort=False)
    combined_masked = fill_virtual_values(combined_masked)
    combined_masked = finalize_frame(combined_masked)

    writer = CsvWriter()
    json_writer = JsonWriter()
    writer.write(combined_unmasked, settings.processed_dir / "financial_data_unmasked.csv")
    json_writer.write(combined_unmasked, settings.processed_dir / "financial_data_unmasked.json")

    output_path = writer.write(combined_masked, settings.export_path)
    json_writer.write(combined_masked, settings.export_path.with_suffix(".json"))
    writer.write_split_exports(combined_masked, settings.export_path.parent)
    json_writer.write(combined_masked, settings.masked_dir / "financial_data_masked.json")
    writer.write(combined_masked, settings.masked_dir / "financial_data_masked.csv")

    training_df = build_training_dataset(combined_masked)
    write_training_dataset(
        training_df,
        settings.training_dir / "financial_data_training.json",
        settings.training_dir / "financial_data_training.csv",
    )

    logger.info("Pipeline completed")
    return output_path


if __name__ == "__main__":
    run_pipeline()
