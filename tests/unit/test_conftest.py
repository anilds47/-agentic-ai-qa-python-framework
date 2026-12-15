"""Tests for the shared pytest hooks."""

from types import SimpleNamespace
from typing import Any, cast

import pytest

import conftest


class FakePage:
    def __init__(self) -> None:
        self.full_page: bool | None = None

    def screenshot(self, *, full_page: bool) -> bytes:
        self.full_page = full_page
        return b"synthetic-screenshot"


@pytest.mark.parametrize(
    "fixture_name",
    ["registration_page", "payment_page"],
)
def test_failure_hook_attaches_page_object_screenshot(
    monkeypatch: pytest.MonkeyPatch,
    fixture_name: str,
) -> None:
    page = FakePage()
    item = cast(
        pytest.Item,
        SimpleNamespace(
            name="test_checkout_failure",
            funcargs={fixture_name: SimpleNamespace(page=page)},
        ),
    )
    report = SimpleNamespace(when="call", failed=True)
    outcome = SimpleNamespace(get_result=lambda: report)
    attachments: list[tuple[Any, ...]] = []

    monkeypatch.setattr(
        conftest.allure,
        "attach",
        lambda *args, **kwargs: attachments.append((*args, kwargs)),
    )

    hook = conftest.pytest_runtest_makereport(item, cast(Any, None))
    next(hook)
    with pytest.raises(StopIteration):
        hook.send(outcome)

    assert page.full_page is True
    assert attachments == [
        (
            b"synthetic-screenshot",
            {
                "name": "test_checkout_failure_failed",
                "attachment_type": conftest.allure.attachment_type.PNG,
            },
        )
    ]


def test_get_page_accepts_direct_page_fixture() -> None:
    page = FakePage()
    item = cast(
        pytest.Item,
        SimpleNamespace(funcargs={"page": page}),
    )

    assert conftest._get_page(item) is page
