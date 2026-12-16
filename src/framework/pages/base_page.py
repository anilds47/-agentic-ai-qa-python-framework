import allure
from playwright.sync_api import Locator, Page, Response

from src.framework.utils.action_logger import ActionLogger


class BasePage:

    def __init__(self, page: Page) -> None:
        self.page = page

    def click(self, locator: Locator, name: str = "Element") -> None:
        with allure.step(f"Click {name}"):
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
        with allure.step(f"Enter text into {name}"):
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
        with allure.step(f"Type text into {name}"):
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
        with allure.step(f"Select an option in {name}"):
            return ActionLogger.execute(
                "SELECT OPTION",
                name,
                lambda: locator.select_option(value)
            )

    def check(self, locator: Locator, name: str = "Checkbox") -> None:
        with allure.step(f"Check {name}"):
            ActionLogger.execute(
                "CHECK",
                name,
                lambda: locator.check()
            )

    def uncheck(self, locator: Locator, name: str = "Checkbox") -> None:
        with allure.step(f"Uncheck {name}"):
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
        with allure.step(f"Wait for {name} to become visible"):
            ActionLogger.execute(
                "WAIT FOR VISIBLE",
                name,
                lambda: locator.wait_for(state="visible")
            )

    def get_text(self, locator: Locator, name: str = "Element") -> str:
        with allure.step(f"Read text from {name}"):
            return ActionLogger.execute(
                "GET TEXT",
                name,
                lambda: locator.inner_text()
            )

    def navigate(self, url: str) -> Response | None:
        with allure.step("Navigate to page"):
            return ActionLogger.execute(
                "NAVIGATE",
                url,
                lambda: self.page.goto(url)
            )

    def get_current_url(self) -> str:
        with allure.step("Get current page URL"):
            ActionLogger.info(
                f"CURRENT URL: {self.page.url}"
            )
            return self.page.url
