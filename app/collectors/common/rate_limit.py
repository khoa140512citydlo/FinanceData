from __future__ import annotations

import random
import time

from loguru import logger

from app.config.settings import settings


class RateLimiter:
    def __init__(self, min_delay: float | None = None, max_delay: float | None = None) -> None:
        self.min_delay = settings.min_delay_seconds if min_delay is None else min_delay
        self.max_delay = settings.max_delay_seconds if max_delay is None else max_delay

    def wait(self) -> None:
        delay = random.uniform(self.min_delay, self.max_delay)
        logger.debug("Rate limit delay: {:.2f}s", delay)
        time.sleep(delay)
