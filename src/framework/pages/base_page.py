from playwright.sync_api import Locator, Page, Response

from src.framework.utils.action_logger import ActionLogger


class BasePage:

    def __init__(self, page: Page) -> None:
        self.page = page

    def click(self, locator: Locator, name: str = "Element") -> None:
        ActionLogger.execute(
            "CLICK",
            name,
            lambda: locator.click()
        )

    def fill(
        self,
        locator: Locator,
        value: str,
        name: str = "Input Field",
        sensitive: bool = False,
    ) -> None:
        ActionLogger.info(
            f"ENTERING TEXT INTO: {name} | "
            f"Value: {'********' if sensitive else value}"
        )

        ActionLogger.execute(
            "FILL",
            name,
            lambda: locator.fill(value)
        )

    def type_text(
        self,
        locator: Locator,
        value: str,
        name: str = "Input Field",
        sensitive: bool = False,
    ) -> None:
        ActionLogger.info(
            f"BEFORE TYPE: {name} | "
            f"Value: {'********' if sensitive else value}"
        )

        ActionLogger.execute(
            "TYPE",
            name,
            lambda: locator.press_sequentially(value)
        )

    def select_option(
        self,
        locator: Locator,
        value: str,
        name: str = "Dropdown",
    ) -> str | list[str]:
        return ActionLogger.execute(
            "SELECT OPTION",
            name,
            lambda: locator.select_option(value)
        )

    def check(self, locator: Locator, name: str = "Checkbox") -> None:
        ActionLogger.execute(
            "CHECK",
            name,
            lambda: locator.check()
        )

    def uncheck(self, locator: Locator, name: str = "Checkbox") -> None:
        ActionLogger.execute(
            "UNCHECK",
            name,
            lambda: locator.uncheck()
        )

    def wait_for_visible(
        self,
        locator: Locator,
        name: str = "Element",
    ) -> None:
        ActionLogger.execute(
            "WAIT FOR VISIBLE",
            name,
            lambda: locator.wait_for(state="visible")
        )

    def get_text(self, locator: Locator, name: str = "Element") -> str:
        return ActionLogger.execute(
            "GET TEXT",
            name,
            lambda: locator.inner_text()
        )

    def navigate(self, url: str) -> Response | None:
        return ActionLogger.execute(
            "NAVIGATE",
            url,
            lambda: self.page.goto(url)
        )

    def get_current_url(self) -> str:
        ActionLogger.info(
            f"CURRENT URL: {self.page.url}"
        )
        return self.page.url
