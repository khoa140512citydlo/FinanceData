from __future__ import annotations

from datetime import datetime, timezone

from loguru import logger

from app.collectors.yahoo.api_client import YahooApiClient
from app.config.settings import settings


class TickerCollector:
    def __init__(self, client: YahooApiClient | None = None) -> None:
        self.client = client or YahooApiClient()

    def collect_quotes(self, tickers: list[str]) -> dict:
        if not tickers:
            logger.warning("No tickers supplied for quote collection")
            return {}

        url = f"{settings.yf_query_base_url}/v7/finance/quote"
        try:
            payload = self.client.get_json(url, params={"symbols": ",".join(tickers)})
        except Exception as exc:
            logger.warning("Yahoo quote endpoint failed; using yfinance public fallback: {}", exc)
            payload = self._collect_quotes_with_yfinance(tickers)

        self.client.save_raw(payload, "ticker_quotes", "json")
        return payload

    def collect_profile(self, ticker: str) -> dict:
        url = f"{settings.yf_query_base_url}/v10/finance/quoteSummary/{ticker}"
        payload = self.client.get_json(url, params={"modules": "assetProfile,price,summaryDetail"})
        self.client.save_raw(payload, f"profile_{ticker}", "json")
        return payload

    def _collect_quotes_with_yfinance(self, tickers: list[str]) -> dict:
        try:
            import yfinance as yf
        except ImportError as exc:
            raise RuntimeError("yfinance fallback is not installed.") from exc

        results = []
        timestamp = int(datetime.now(timezone.utc).timestamp())
        for ticker in tickers:
            self.client.rate_limiter.wait()
            yf_ticker = yf.Ticker(ticker)
            fast_info = {}
            info = {}
            try:
                fast_info = dict(yf_ticker.fast_info or {})
            except Exception as exc:
                logger.debug("fast_info unavailable for {}: {}", ticker, exc)
            try:
                info = yf_ticker.info or {}
            except Exception as exc:
                logger.debug("info unavailable for {}: {}", ticker, exc)

            if not fast_info and not info:
                continue

            results.append(
                {
                    "symbol": ticker,
                    "longName": info.get("longName") or info.get("shortName"),
                    "shortName": info.get("shortName"),
                    "sector": info.get("sector"),
                    "marketCap": info.get("marketCap") or fast_info.get("market_cap"),
                    "regularMarketPrice": fast_info.get("last_price") or info.get("regularMarketPrice"),
                    "regularMarketVolume": info.get("volume") or fast_info.get("last_volume"),
                    "currency": fast_info.get("currency") or info.get("currency"),
                    "quoteType": info.get("quoteType") or ("CRYPTOCURRENCY" if ticker.endswith("-USD") else "EQUITY"),
                    "regularMarketTime": timestamp,
                }
            )

        return {"quoteResponse": {"result": results, "error": None}}
