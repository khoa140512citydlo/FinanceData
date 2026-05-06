from __future__ import annotations

import re

from bs4 import BeautifulSoup
from loguru import logger


class HtmlParser:
    def extract_tickers(self, html: str) -> list[str]:
        soup = BeautifulSoup(html, "lxml")
        candidates: set[str] = set()

        for link in soup.select("a[href*='/quote/']"):
            href = link.get("href", "")
            match = re.search(r"/quote/([^/?#]+)", href)
            if match:
                ticker = match.group(1).strip().upper()
                if self._looks_like_public_symbol(ticker):
                    candidates.add(ticker)

        logger.info("Extracted {} ticker candidates from HTML", len(candidates))
        return sorted(candidates)

    @staticmethod
    def _looks_like_public_symbol(value: str) -> bool:
        return bool(re.fullmatch(r"[A-Z0-9.\-=]{1,15}", value))
