from __future__ import annotations

from app.collectors.yahoo.api_client import YahooApiClient
from app.collectors.yahoo.market_collector import MarketCollector


class StockCollector:
    def __init__(self, market_collector: MarketCollector | None = None, client: YahooApiClient | None = None) -> None:
        self.market_collector = market_collector or MarketCollector()
        self.client = client or YahooApiClient()

    def collect_page(self, url: str, raw_name: str, params: dict | None = None, wait_selector: str = "body") -> str:
        return self.market_collector.collect_page(url, raw_name, params=params, wait_selector=wait_selector)
