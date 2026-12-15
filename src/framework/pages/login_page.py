"""Page Object Model classes for UI automation."""

from playwright.sync_api import Locator, Page

from src.framework.locators.login_locators import LoginLocators
from src.framework.utils.ui_utils import LocatorCandidate, UIUtils


class LoginPage:
    """Actions and controls for the login page."""

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self, base_url: str) -> None:
        self.page.goto(f"{base_url.rstrip('/')}{LoginLocators.LOGIN_PATH}")

    def email_input(self) -> Locator:
        return UIUtils.resolve_locator([
            LocatorCandidate(
                "email_label",
                self.page.get_by_label(LoginLocators.EMAIL),
            ),
            LocatorCandidate(
                "email_placeholder",
                self.page.get_by_placeholder(LoginLocators.EMAIL),
            ),
            LocatorCandidate(
                "email_role",
                self.page.get_by_role(
                    "textbox",
                    name=LoginLocators.EMAIL,
                ),
            ),
        ])

    def password_input(self) -> Locator:
        return UIUtils.resolve_locator([
            LocatorCandidate(
                "password_label",
                self.page.get_by_label(LoginLocators.PASSWORD),
            ),
            LocatorCandidate(
                "password_placeholder",
                self.page.get_by_placeholder(LoginLocators.PASSWORD),
            ),
            LocatorCandidate(
                "password_role",
                self.page.get_by_role(
                    "textbox",
                    name=LoginLocators.PASSWORD,
                ),
            ),
        ])

    def login_button(self) -> Locator:
        return UIUtils.resolve_locator([
            LocatorCandidate(
                "login_button_role",
                self.page.get_by_role(
                    "button",
                    name=LoginLocators.LOGIN_BUTTON,
                ),
            ),
            LocatorCandidate(
                "login_button_text",
                self.page.get_by_text(LoginLocators.LOGIN_BUTTON),
            ),
        ])

    def error_message(self) -> Locator:
        return UIUtils.resolve_locator([
            LocatorCandidate(
                "error_id",
                self.page.locator("#error"),
            ),
            LocatorCandidate(
                "error_text",
                self.page.get_by_text(LoginLocators.ERROR_MESSAGE),
            ),
            LocatorCandidate(
                "error_alert",
                self.page.get_by_role("alert"),
            ),
        ])

    def fill_email(self, email: str) -> None:
        UIUtils.fill(self.email_input(), email)

    def fill_password(self, password: str) -> None:
        UIUtils.fill(self.password_input(), password)

    def submit(self) -> None:
        UIUtils.click(self.login_button())

    def login(self, email: str, password: str) -> None:
        self.fill_email(email)
        self.fill_password(password)
        self.submit()
