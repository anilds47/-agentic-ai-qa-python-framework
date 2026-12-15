
from typing import Protocol, cast

import pytest
import allure


class ScreenshotPage(Protocol):
    def screenshot(self, *, full_page: bool) -> bytes:
        ...


def _find_screenshot_page(value: object) -> ScreenshotPage | None:
    if callable(getattr(value, "screenshot", None)):
        return cast(ScreenshotPage, value)

    page = getattr(value, "page", None)
    if callable(getattr(page, "screenshot", None)):
        return cast(ScreenshotPage, page)

    return None


def _get_page(item: pytest.Item) -> ScreenshotPage | None:
    for value in item.funcargs.values():
        page = _find_screenshot_page(value)
        if page is not None:
            return page

    return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call):
    del call
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        page = _get_page(item)

        if page:
            screenshot = page.screenshot(
                full_page=True
            )

            allure.attach(
                screenshot,
                name=f"{item.name}_failed",
                attachment_type=allure.attachment_type.PNG
            )
