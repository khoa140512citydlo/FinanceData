from __future__ import annotations

from app.collectors.yahoo.sector_collector import SectorCollector


class MarketCollector:
    def __init__(self, sector_collector: SectorCollector | None = None) -> None:
        self.sector_collector = sector_collector or SectorCollector()

    def collect_page(self, url: str, raw_name: str, params: dict | None = None, wait_selector: str = "body") -> str:
        return self.sector_collector.collect_page(url, raw_name, wait_selector=wait_selector, params=params)
