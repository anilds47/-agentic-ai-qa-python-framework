"""Reusable Playwright interaction helpers."""

from dataclasses import dataclass
from collections.abc import Sequence
import logging

from playwright.sync_api import Locator


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LocatorCandidate:
    """A named locator candidate used for safe self-healing."""

    name: str
    locator: Locator


class UIUtils:
    """Small, shared operations for Playwright locators."""

    @staticmethod
    def fill(locator: Locator, value: str) -> None:
        locator.fill(value)

    @staticmethod
    def click(locator: Locator) -> None:
        locator.click()

    @staticmethod
    def wait_for_visible(locator: Locator) -> None:
        locator.wait_for(state="visible")

    @staticmethod
    def is_visible(locator: Locator) -> bool:
        return locator.is_visible()

    @staticmethod
    def get_text(locator: Locator) -> str:
        return locator.inner_text()

    @staticmethod
    def resolve_locator(candidates: Sequence[LocatorCandidate]) -> Locator:
        """Return the first uniquely matching locator candidate."""
        if not candidates:
            raise ValueError("At least one locator candidate is required.")

        match_counts: list[str] = []
        for index, candidate in enumerate(candidates):
            match_count = candidate.locator.count()
            match_counts.append(f"{candidate.name}={match_count}")
            if match_count == 1:
                if index > 0:
                    logger.warning(
                        "Self-healed locator using fallback '%s'",
                        candidate.name,
                    )
                return candidate.locator

        raise RuntimeError(
            "No unique locator candidate matched: "
            + ", ".join(match_counts)
        )
