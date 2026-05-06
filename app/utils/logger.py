from __future__ import annotations

import sys

from loguru import logger

from app.config.settings import settings


def setup_logger() -> None:
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    logger.remove()
    logger.add(sys.stderr, level=settings.log_level, enqueue=True)
    logger.add(
        settings.logs_dir / "crawler.log",
        rotation="10 MB",
        retention="14 days",
        level=settings.log_level,
        enqueue=True,
    )
