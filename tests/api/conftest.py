
import pytest
from playwright.sync_api import sync_playwright

from src.api.api_client import APIClient


@pytest.fixture(scope="session")
def api_client():

    with sync_playwright() as playwright:

        request_context = playwright.request.new_context(
            base_url="https://reqres.in",
            extra_http_headers={
                "Accept": "application/json"
            },
            timeout=30000
        )

        yield APIClient(request_context)

        request_context.dispose()
