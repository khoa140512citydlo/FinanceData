from __future__ import annotations

from datetime import datetime, timedelta, timezone

from loguru import logger


class HistoricalCollector:
    def collect_history(self, ticker: str, period_days: int = 30):
        try:
            import yfinance as yf
        except ImportError:
            logger.warning("yfinance is not installed; skipping historical collection")
            return None

        end = datetime.now(timezone.utc)
        start = end - timedelta(days=period_days)
        logger.info("Collecting public historical prices for {}", ticker)
        return yf.download(ticker, start=start.date(), end=end.date(), progress=False)
