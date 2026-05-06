from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import requests

from loguru import logger

from app.collectors.common.rate_limit import RateLimiter
from app.collectors.common.session import create_session
from app.config.settings import settings
from app.utils.retry import retry_request


class YahooApiClient:
    """Public-only Yahoo Finance HTTP client."""

    def __init__(self, session: requests.Session | None = None, rate_limiter: RateLimiter | None = None) -> None:
        self.session = session or create_session()
        self.rate_limiter = rate_limiter or RateLimiter()
        settings.raw_data_dir.mkdir(parents=True, exist_ok=True)

    @retry_request
    def get_text(self, url: str, params: dict[str, Any] | None = None) -> str:
        self.rate_limiter.wait()
        logger.info("GET {} params={}", url, params or {})
        response = self.session.get(url, params=params, timeout=settings.request_timeout)
        response.raise_for_status()
        return response.text

    @retry_request
    def get_json(self, url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self.rate_limiter.wait()
        logger.info("GET {} params={}", url, params or {})
        response = self.session.get(url, params=params, timeout=settings.request_timeout)
        response.raise_for_status()
        return response.json()

    def save_raw(self, content: str | dict[str, Any], name: str, extension: str) -> Path:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in name)
        path = settings.raw_data_dir / f"{timestamp}_{safe_name}.{extension}"

        if isinstance(content, dict):
            path.write_text(json.dumps(content, indent=2), encoding="utf-8")
        else:
            path.write_text(content, encoding="utf-8")

        logger.debug("Saved raw data to {}", path)
        return path

    def fetch_with_playwright(self, url: str, wait_selector: str = "body", params: dict[str, Any] | None = None) -> str:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise RuntimeError("Playwright is not installed. Run `pip install playwright`.") from exc

        self.rate_limiter.wait()
        full_url = requests.Request("GET", url, params=params).prepare().url if params else url
        logger.info("Playwright GET {} wait_selector={}", full_url, wait_selector)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(extra_http_headers=self.session.headers)
            page.goto(full_url, wait_until="domcontentloaded", timeout=settings.request_timeout * 1000)
            page.wait_for_selector(wait_selector, timeout=settings.request_timeout * 1000)
            html = page.content()
            browser.close()
            return html
