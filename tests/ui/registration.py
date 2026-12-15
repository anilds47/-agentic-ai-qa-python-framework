import pytest
from playwright.sync_api import sync_playwright

class TestRegistration:
    def setup_class(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch()
        self.page = self.browser.new_page()

    def teardown_class(self):
        self.page.close()
        self.playwright.stop()

    @pytest.mark.parametrize("email", ["validemail@example.com", "invalidemail"])
    def test_registration_valid_email(self, email):
        self.page.goto("https://example.com/register")
        self.page.fill("#email", email)
        self.page.fill("#password", "password123")
        self.page.click("button[type='submit']")
        assert self.page.url.endswith("/register")
        assert f"Email already exists: {email}" in self.page.text_content("div.error")

    def test_registration_invalid_email(self):
        self.page.goto("https://example.com/register")
        self.page.fill("#email", "invalidemail")
        self.page.fill("#password", "password123")
        self.page.click("button[type='submit']")
        assert self.page.url.endswith("/register")
        assert "Please enter a valid email address" in self.page.text_content("div.error")
