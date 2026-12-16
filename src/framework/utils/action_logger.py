
import logging
import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar


T = TypeVar("T")


class ActionLogger:

    LOG_DIR = Path("reports/logs")
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("PLAYWRIGHT_AUTOMATION")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        file_handler = logging.FileHandler(
            LOG_DIR / "execution.log",
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    @classmethod
    def execute(
        cls,
        action: str,
        description: str,
        callback: Callable[[], T],
    ) -> T:
        start_time = time.perf_counter()

        cls.logger.info(
            "BEFORE %s: %s",
            action,
            description
        )

        try:
            result = callback()

            duration = time.perf_counter() - start_time

            cls.logger.info(
                "AFTER %s: %s | Duration: %.3fs",
                action,
                description,
                duration
            )

            return result

        except Exception:
            duration = time.perf_counter() - start_time

            cls.logger.exception(
                "ACTION FAILED: %s | %s | Duration: %.3fs",
                action,
                description,
                duration
            )

            raise

    @classmethod
    def info(cls, message: str) -> None:
        cls.logger.info(message)

    @classmethod
    def error(cls, message: str) -> None:
        cls.logger.error(message)
