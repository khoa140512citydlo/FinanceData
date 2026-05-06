from __future__ import annotations

from app.collectors.yahoo.api_client import YahooApiClient
from app.collectors.yahoo.ticker_collector import TickerCollector


class CryptoCollector:
    CRYPTO_URL = "https://finance.yahoo.com/markets/crypto/all/"

    def __init__(
        self,
        ticker_collector: TickerCollector | None = None,
        client: YahooApiClient | None = None,
    ) -> None:
        self.ticker_collector = ticker_collector or TickerCollector()
        self.client = client or YahooApiClient()

    def collect_quotes(self, symbols: list[str]) -> dict:
        return self.ticker_collector.collect_quotes(symbols)

    def collect_listing(self, url: str | None = None, raw_name: str = "crypto_listing") -> str:
        html = self.client.get_text(url or self.CRYPTO_URL)
        self.client.save_raw(html, raw_name, "html")
        return html

    def collect_page(self, url: str, raw_name: str, params: dict | None = None) -> str:
        html = self.client.get_text(url, params=params)
        self.client.save_raw(html, raw_name, "html")
        return html
