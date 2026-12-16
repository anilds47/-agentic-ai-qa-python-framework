"""
Playwright login tests using the shared page object.
"""
import allure
import os
import re
from collections.abc import Iterator

import pytest

from playwright.sync_api import expect

from src.framework.drivers.driver_factory import DriverFactory
from src.framework.locators.login_locators import LoginLocators
from src.framework.pages.login_page import LoginPage
from src.framework.utils.action_logger import ActionLogger


BASE_URL = os.getenv(
    "BASE_URL",
    'https://practicetestautomation.com'
)

TEST_EMAIL = os.getenv(
    "TEST_EMAIL",
    'student'
)

TEST_PASSWORD = os.getenv(
    "TEST_PASSWORD",
    'Password123'
)


@pytest.fixture
def login_page(request: pytest.FixtureRequest) -> Iterator[LoginPage]:
    ActionLogger.info(f"TEST START: {request.node.nodeid}")
    with DriverFactory.create_page() as page:
        login = LoginPage(page)
        login.open(BASE_URL)
        yield login


def test_valid_login(login_page: LoginPage):
    """Verify login using valid credentials."""

    login_page.login(TEST_EMAIL, TEST_PASSWORD)

    # Replace with the actual post-login URL or
    # a reliable dashboard element in your application.
    with allure.step("Assert login completed successfully"):
        expect(login_page.page).not_to_have_url(
            re.compile(r".*/login/?$")
        )


def test_invalid_password(login_page: LoginPage):
    """Verify invalid password displays an error."""

    login_page.fill_email(TEST_EMAIL)
    login_page.fill_password("WrongPassword123")
    login_page.submit()

    with allure.step("Assert invalid password error is displayed"):
        expect(login_page.error_message()).to_have_text(
            LoginLocators.ERROR_MESSAGE
        )


def test_empty_email(login_page: LoginPage):
    """Verify empty email validation."""

    login_page.fill_password(TEST_PASSWORD)
    login_page.submit()
    with allure.step("Assert empty email validation is displayed"):
        expect(login_page.error_message()).to_have_text(
            LoginLocators.ERROR_MESSAGE
        )


@allure.feature("Login")
@allure.story("Invalid Password")
def test_empty_password(login_page: LoginPage):
    """Verify empty password validation."""

    login_page.fill_email(TEST_EMAIL)
    login_page.submit()
    with allure.step("Assert empty password validation is displayed"):
        expect(login_page.error_message()).to_have_text(
            LoginLocators.ERROR_MESSAGE1
        )


