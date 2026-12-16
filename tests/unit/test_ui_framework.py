"""Tests for reusable UI automation components."""

from typing import Any, cast

import pytest
from playwright.sync_api import Locator, Page

from src.framework.drivers import driver_factory
from src.framework.drivers.driver_factory import DriverFactory
from src.framework.locators.login_locators import LoginLocators
from src.framework.pages.login_page import LoginPage
from src.framework.utils.action_logger import ActionLogger
from src.framework.utils.ui_utils import LocatorCandidate, UIUtils


class FakeLocator:
    def __init__(self, match_count: int = 1) -> None:
        self.filled: list[str] = []
        self.clicked = False
        self.waited_for: str | None = None
        self.match_count = match_count

    def fill(self, value: str) -> None:
        self.filled.append(value)

    def click(self) -> None:
        self.clicked = True

    def wait_for(self, *, state: str) -> None:
        self.waited_for = state

    def is_visible(self) -> bool:
        return True

    def inner_text(self) -> str:
        return "example text"

    def count(self) -> int:
        return self.match_count


class FakePage:
    def __init__(self) -> None:
        self.locators: dict[str, FakeLocator] = {}
        self.navigated_to: str | None = None

    def goto(self, url: str) -> None:
        self.navigated_to = url

    def get_by_label(self, locator: Any) -> FakeLocator:
        key = f"{locator.pattern}_label"
        return self.locators.setdefault(key, FakeLocator())

    def get_by_placeholder(self, locator: Any) -> FakeLocator:
        key = f"{locator.pattern}_placeholder"
        return self.locators.setdefault(key, FakeLocator())

    def get_by_role(
        self,
        role: str,
        *,
        name: Any = None,
    ) -> FakeLocator:
        if role == "alert":
            return self.locators.setdefault("alert", FakeLocator())
        key = "button" if role == "button" else f"{name.pattern}_role"
        return self.locators.setdefault(key, FakeLocator())

    def get_by_text(self, _locator: Any) -> Any:
        return self

    @property
    def first(self) -> FakeLocator:
        return self.locators.setdefault("error", FakeLocator())


def test_ui_utils_delegates_to_locator() -> None:
    locator = FakeLocator()

    playwright_locator = cast(Locator, locator)
    UIUtils.fill(playwright_locator, "value")
    UIUtils.click(playwright_locator)
    UIUtils.wait_for_visible(playwright_locator)

    assert locator.filled == ["value"]
    assert locator.clicked
    assert locator.waited_for == "visible"
    assert UIUtils.is_visible(playwright_locator)
    assert UIUtils.get_text(playwright_locator) == "example text"


def test_login_page_uses_shared_ui_methods() -> None:
    page = FakePage()
    login_page = LoginPage(cast(Page, page))

    login_page.login("user@example.com", "password")

    email = page.locators["username_label"]
    password = page.locators["password_label"]
    button = page.locators["button"]
    assert email.filled == ["user@example.com"]
    assert password.filled == ["password"]
    assert button.clicked


def test_login_page_logs_actions_without_credentials(
    caplog: pytest.LogCaptureFixture,
) -> None:
    page = FakePage()
    login_page = LoginPage(cast(Page, page))
    caplog.set_level("INFO", logger=ActionLogger.logger.name)

    login_page.open("https://example.test/")
    login_page.login("private@example.com", "secret-password")

    assert page.navigated_to == (
        f"https://example.test{LoginLocators.LOGIN_PATH}"
    )
    assert "AFTER NAVIGATE" in caplog.text
    assert "BEFORE FILL: Email" in caplog.text
    assert "BEFORE FILL: Password" in caplog.text
    assert "AFTER CLICK: Login" in caplog.text
    assert "********" in caplog.text
    assert "private@example.com" not in caplog.text
    assert "secret-password" not in caplog.text


def test_login_page_uses_unique_fallback_locator() -> None:
    page = FakePage()
    page.locators["username_label"] = FakeLocator(match_count=0)
    page.locators["username_placeholder"] = FakeLocator(match_count=1)
    login_page = LoginPage(cast(Page, page))

    assert login_page.email_input() is page.locators["username_placeholder"]


def test_resolve_locator_rejects_ambiguous_candidates() -> None:
    ambiguous = FakeLocator(match_count=2)
    candidates = [
        LocatorCandidate(
            "primary",
            cast(Locator, ambiguous),
        ),
        LocatorCandidate(
            "fallback",
            cast(Locator, ambiguous),
        ),
    ]

    with pytest.raises(RuntimeError, match="No unique locator candidate"):
        UIUtils.resolve_locator(candidates)


def test_driver_factory_cleans_up_in_reverse_order(monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []

    class FakeContext:
        def new_page(self) -> object:
            events.append("new_page")
            return object()

        def close(self) -> None:
            events.append("context_close")

    class FakeBrowser:
        def new_context(self, **_options: Any) -> FakeContext:
            events.append("new_context")
            return FakeContext()

        def close(self) -> None:
            events.append("browser_close")

    class FakeBrowserType:
        def launch(self, **_options: Any) -> FakeBrowser:
            events.append("launch")
            return FakeBrowser()

    class FakePlaywright:
        chromium = FakeBrowserType()

        def stop(self) -> None:
            events.append("playwright_stop")

    class FakeManager:
        def start(self) -> FakePlaywright:
            events.append("playwright_start")
            return FakePlaywright()

    monkeypatch.setattr(driver_factory, "sync_playwright", FakeManager)

    with DriverFactory.create_page() as page:
        assert page is not None

    assert events == [
        "playwright_start",
        "launch",
        "new_context",
        "new_page",
        "context_close",
        "browser_close",
        "playwright_stop",
    ]


def test_driver_factory_rejects_unknown_browser() -> None:
    with pytest.raises(ValueError, match="Unsupported browser"):
        with DriverFactory.create_page(browser_name="unknown"):
            pass
