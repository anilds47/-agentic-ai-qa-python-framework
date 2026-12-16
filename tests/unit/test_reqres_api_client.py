from unittest.mock import Mock

import pytest

from tests.api import api_client as api_client_module
from tests.api.api_client import ReqResApiClient


@pytest.mark.parametrize(
    ("api_key", "expected_headers"),
    [
        (None, {}),
        ("test-api-key", {"x-api-key": "test-api-key"}),
    ],
)
def test_client_uses_optional_api_key_header(
    monkeypatch: pytest.MonkeyPatch,
    api_key: str | None,
    expected_headers: dict[str, str],
) -> None:
    session = Mock()
    session.headers = {}
    monkeypatch.setattr(
        api_client_module.requests,
        "Session",
        Mock(return_value=session),
    )

    ReqResApiClient(api_key=api_key)

    assert session.headers == expected_headers
