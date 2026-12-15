"""Playwright driver creation and cleanup."""

from contextlib import ExitStack, contextmanager
from typing import Any, Iterator

from playwright.sync_api import Page, sync_playwright


class DriverFactory:
    """Create isolated Playwright pages with deterministic cleanup."""

    SUPPORTED_BROWSERS = {"chromium", "firefox", "webkit"}

    @classmethod
    @contextmanager
    def create_page(
        cls,
        browser_name: str = "chromium",
        *,
        headless: bool = False,# Set to True for headless mode
        viewport: dict[str, int] | None = None,
        launch_options: dict[str, Any] | None = None,
    ) -> Iterator[Page]:
        if browser_name not in cls.SUPPORTED_BROWSERS:
            supported = ", ".join(sorted(cls.SUPPORTED_BROWSERS))
            raise ValueError(
                f"Unsupported browser '{browser_name}'. Choose one of: {supported}"
            )

        options = dict(launch_options or {})
        options["headless"] = headless
        context_options: dict[str, Any] = {}
        if viewport is not None:
            context_options["viewport"] = viewport

        with ExitStack() as stack:
            playwright = sync_playwright().start()
            stack.callback(playwright.stop)

            browser = getattr(playwright, browser_name).launch(**options)
            stack.callback(browser.close)

            context = browser.new_context(**context_options)
            stack.callback(context.close)

            yield context.new_page()
