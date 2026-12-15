import pytest
from playwright.sync_api import Playwright, Page

class TestPayment:
    def test_valid_payment(self, page: Page):
        page.goto("https://example.com/payment")
        page.fill("#amountInput", "100")
        page.click("button[type='submit']")
        assert page.url == "https://example.com/payment/confirmation"
        assert page.locator("#confirmationMessage").inner_text() == "Payment successful."

    def test_invalid_payment(self, page: Page):
        page.goto("https://example.com/payment")
        page.fill("#amountInput", "abc")
        page.click("button[type='submit']")
        assert page.url == "https://example.com/payment"
        assert page.locator("#invalidMessage").inner_text() == "Invalid amount. Please enter a valid amount."
