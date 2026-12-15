"""Stable locator definitions for UI pages."""

import re


class LoginLocators:
    """Locators used by the login page."""

    LOGIN_PATH = "/practice-test-login"
    EMAIL = re.compile("username", re.IGNORECASE)
    PASSWORD = re.compile("password", re.IGNORECASE)
    LOGIN_BUTTON = re.compile("submit|Submit", re.IGNORECASE)
    ERROR_MESSAGE = re.compile(
        r"Your (?:username|password) is invalid!",
        re.IGNORECASE,
    )

    ERROR_MESSAGE1 = re.compile(
            r"Your (?:usernam|passwor) is invalid!",
            re.IGNORECASE,
        )
