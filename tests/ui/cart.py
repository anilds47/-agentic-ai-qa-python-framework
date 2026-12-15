import pytest
from playwright.sync_api import Page

class TestCart:
    @pytest.mark.parametrize("status", [True, False])
    def test_add_to_cart(self, page: Page, status: bool):
        URL = "https://example.com/cart"
        locator_add_to_cart = 'button.add-to-cart'
        locator_cart_icon = 'div.cart-icon'

        page.goto(URL)
        page.wait_for_url(rf"{URL}")

        if status:
            # Positive test: Add to cart
            page.click(locator_add_to_cart)
            page.wait_for_selector(locator_cart_icon)
            assert page.locator(locator_cart_icon).count() == 1
        else:
            # Negative test: Add to cart (already added)
            assert page.locator(locator_cart_icon).count() == 0