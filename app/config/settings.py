from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
import os


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    yf_base_url: str = os.getenv("YF_BASE_URL", "https://finance.yahoo.com")
    yf_query_base_url: str = os.getenv("YF_QUERY_BASE_URL", "https://query1.finance.yahoo.com")
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "20"))
    min_delay_seconds: float = float(os.getenv("MIN_DELAY_SECONDS", "1"))
    max_delay_seconds: float = float(os.getenv("MAX_DELAY_SECONDS", "3"))
    max_retries: int = int(os.getenv("MAX_RETRIES", "3"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    raw_data_dir: Path = PROJECT_ROOT / os.getenv("RAW_DATA_DIR", "data/raw")
    export_path: Path = PROJECT_ROOT / os.getenv("EXPORT_PATH", "data/exports/financial_data.csv")
    logs_dir: Path = PROJECT_ROOT / "logs"
    processed_dir: Path = PROJECT_ROOT / "data/processed"
    masked_dir: Path = PROJECT_ROOT / "data/masked"
    training_dir: Path = PROJECT_ROOT / "data/training"
    enable_supplemental_quotes: bool = os.getenv("ENABLE_SUPPLEMENTAL_QUOTES", "false").lower() == "true"
    synthetic_user_count: int = int(os.getenv("SYNTHETIC_USER_COUNT", "5000"))
    synthetic_seed: int = int(os.getenv("SYNTHETIC_SEED", "42"))
    synthetic_min_holdings: int = int(os.getenv("SYNTHETIC_MIN_HOLDINGS", "2"))
    synthetic_max_holdings: int = int(os.getenv("SYNTHETIC_MAX_HOLDINGS", "6"))


settings = Settings()
