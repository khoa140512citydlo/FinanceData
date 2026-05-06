from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from bs4 import BeautifulSoup
from loguru import logger


class FinancialParser:
    def parse_sector_html(
        self,
        html: str,
        source: str,
        sector: str = "Financial Services",
        quote_type: str | None = None,
    ) -> list[dict[str, Any]]:
        soup = BeautifulSoup(html, "lxml")
        timestamp = datetime.now(timezone.utc).isoformat()
        rows: list[dict[str, Any]] = []

        for table in soup.select("table"):
            headers = [cell.get_text(strip=True) for cell in table.select("thead th")]
            if not headers:
                first_row = table.select_one("tr")
                headers = [cell.get_text(strip=True) for cell in first_row.select("th,td")] if first_row else []

            if not ({"Name", "Last Price"}.issubset(set(headers)) or {"Symbol", "Name", "Price"}.issubset(set(headers))):
                continue

            for tr in table.select("tbody tr"):
                cells = [cell.get_text(" ", strip=True) for cell in tr.select("td")]
                if len(cells) < 3:
                    continue

                record = self._parse_sector_row(cells, headers, source, sector, timestamp, quote_type)
                if record:
                    rows.append(record)

        logger.info("Parsed {} financial rows from sector HTML tables", len(rows))
        return rows

    def parse_quote_response(self, payload: dict[str, Any], source: str) -> list[dict[str, Any]]:
        results = payload.get("quoteResponse", {}).get("result", [])
        rows: list[dict[str, Any]] = []
        timestamp = datetime.now(timezone.utc).isoformat()

        for item in results:
            rows.append(
                {
                    "ticker": item.get("symbol"),
                    "name": item.get("longName") or item.get("shortName"),
                    "sector": item.get("sector"),
                    "marketCap": item.get("marketCap"),
                    "price": item.get("regularMarketPrice"),
                    "volume": item.get("regularMarketVolume"),
                    "currency": item.get("currency"),
                    "source": source,
                    "timestamp": timestamp,
                    "quoteType": item.get("quoteType"),
                }
            )

        logger.info("Parsed {} financial quote rows", len(rows))
        return rows

    @staticmethod
    def _parse_sector_row(
        cells: list[str],
        headers: list[str],
        source: str,
        sector: str,
        timestamp: str,
        quote_type: str | None = None,
    ) -> dict[str, Any] | None:
        volume = None
        if headers and headers[0] == "Symbol":
            ticker = (cells[0] or "").split()[-1] if cells[0] else cells[0]
            name = cells[1] if len(cells) > 1 else None
            price = cells[3] if len(cells) > 3 else None
        else:
            # Yahoo sector tables often combine ticker and company name in the first visible cell.
            first_cell = cells[0] or ""
            first_parts = first_cell.split(" ", 1)
            ticker = first_parts[0]
            name = first_parts[1] if len(first_parts) > 1 else (cells[1] if len(cells) > 1 else None)
            price = cells[1] if len(cells) > 1 else None

        market_cap = None
        if "Market Cap" in headers:
            index = headers.index("Market Cap")
            market_cap = cells[index] if index < len(cells) else None
        elif "Net Assets" in headers:
            index = headers.index("Net Assets")
            market_cap = cells[index] if index < len(cells) else None

        if "Volume" in headers:
            index = headers.index("Volume")
            volume = cells[index] if index < len(cells) else None

        if not ticker or ticker.lower() == "name":
            return None

        return {
            "ticker": ticker,
            "name": name,
            "sector": sector,
            "marketCap": market_cap,
            "price": price,
            "volume": volume,
            "currency": "USD",
            "source": source,
            "timestamp": timestamp,
            "quoteType": quote_type or ("ETF" if "Expense Ratio" in headers else "EQUITY"),
        }
