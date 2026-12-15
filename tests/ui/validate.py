import pytest
from playwright.sync_api import sync_playwright

class TestValidate:
    def test_positive_filter(self, page):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto("http://example.com/products")
            page.get_by_role("button", name="Filter Products").click()
            page.get_by_placeholder("Search products...").fill("Laptop")
            page.get_by_role("button", name="Search").click()
            assert page.text_content("product-name:Laptop") != ""
            browser.close()

    def test_negative_filter(self, page):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto("http://example.com/products")
            page.get_by_role("button", name="Filter Products").click()
            page.get_by_placeholder("Search products...").fill("Nonexistent")
            page.get_by_role("button", name="Search").click()
            assert page.text_content("product-name:Nonexistent") == ""
            browser.close()