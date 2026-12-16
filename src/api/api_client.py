
"""Reusable Playwright API client."""

from playwright.sync_api import APIRequestContext


class APIClient:

    def __init__(self, request: APIRequestContext):
        self.request = request

    def get(self, endpoint: str, params=None, headers=None):
        """Execute GET request."""
        return self.request.get(
            endpoint,
            params=params,
            headers=headers
        )
