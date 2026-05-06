from __future__ import annotations

from typing import Any

from loguru import logger

from app.collectors.yahoo.api_client import YahooApiClient
from app.config.settings import settings


class SectorCollector:
    SECTOR_URL = "https://finance.yahoo.com/sectors/financial-services/financial-data-stock-exchanges/"

    def __init__(self, client: YahooApiClient | None = None) -> None:
        self.client = client or YahooApiClient()

    def collect(self) -> str:
        return self.collect_page(self.SECTOR_URL, "financial_data_stock_exchanges")

    def collect_homepage(self) -> str:
        return self.collect_page(f"{settings.yf_base_url}/", "finance_homepage")

    def collect_page(
        self,
        url: str,
        raw_name: str,
        wait_selector: str = "body",
        params: dict[str, Any] | None = None,
    ) -> str:
        try:
            html = self.client.get_text(url, params=params)
        except Exception:
            logger.warning("Static fetch failed for {}; trying Playwright fallback", url)
            html = self.client.fetch_with_playwright(url, wait_selector=wait_selector, params=params)

        self.client.save_raw(html, raw_name, "html")
        return html
