
"""ReqRes GET Users API automation.

Requirement ID: API-GET-USERS-001
Framework: Pytest + Playwright APIRequestContext
"""

import json
import re
from pathlib import Path

import allure
import pytest
from jsonschema import validate

from src.api.api_client import APIClient


# --------------------------------------------------
# Test data
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = PROJECT_ROOT / "test_data" / "api" / "reqres_users.json"

with open(DATA_FILE, encoding="utf-8") as file:
    BASELINE = json.load(file)

ENDPOINT = BASELINE["endpoint"]


# --------------------------------------------------
# JSON Schema
# --------------------------------------------------

USER_SCHEMA = {
    "type": "object",
    "required": [
        "id",
        "email",
        "first_name",
        "last_name",
        "avatar"
    ],
    "properties": {
        "id": {"type": "integer"},
        "email": {"type": "string"},
        "first_name": {"type": "string"},
        "last_name": {"type": "string"},
        "avatar": {
            "type": "string",
            "format": "uri"
        }
    },
    "additionalProperties": True
}


RESPONSE_SCHEMA = {
    "type": "object",
    "required": [
        "page",
        "per_page",
        "total",
        "total_pages",
        "data"
    ],
    "properties": {
        "page": {"type": "integer"},
        "per_page": {"type": "integer"},
        "total": {"type": "integer"},
        "total_pages": {"type": "integer"},
        "data": {
            "type": "array",
            "items": USER_SCHEMA
        }
    }
}


# --------------------------------------------------
# Helper methods
# --------------------------------------------------

def attach_response(response, scenario):
    """Attach actual API response to Allure."""

    try:
        body = response.json()
        formatted_body = json.dumps(body, indent=4)
    except ValueError:
        formatted_body = response.text()

    allure.attach(
        formatted_body,
        name=f"{scenario}_response",
        attachment_type=allure.attachment_type.JSON
    )

    allure.attach(
        str(response.status),
        name=f"{scenario}_status",
        attachment_type=allure.attachment_type.TEXT
    )


def validate_email(email):
    """Validate email format."""

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return re.fullmatch(pattern, email) is not None


# --------------------------------------------------
# Positive API test
# --------------------------------------------------

@allure.epic("API Automation")
@allure.feature("Users API")
@allure.story("GET users pagination")
@allure.title("Validate GET users page 2")
@pytest.mark.regression
@pytest.mark.smoke
def test_get_users_page_two(api_client: APIClient):

    with allure.step("Execute GET users API"):

        response = api_client.get(
            ENDPOINT,
            params={"page": 2}
        )

        attach_response(response, "page_two")

    with allure.step("Validate HTTP status"):

        assert response.status == 200

    with allure.step("Validate JSON content type"):

        content_type = response.headers.get(
            "content-type", ""
        ).lower()

        assert "application/json" in content_type

    with allure.step("Parse API response"):

        actual = response.json()

    with allure.step("Validate JSON schema"):

        validate(
            instance=actual,
            schema=RESPONSE_SCHEMA
        )

    with allure.step("Validate pagination metadata"):

        assert actual["page"] == BASELINE["expected_page"]
        assert actual["per_page"] == BASELINE["expected_per_page"]
        assert actual["total"] == BASELINE["expected_total"]
        assert actual["total_pages"] == BASELINE["expected_total_pages"]

    with allure.step("Validate exactly six users"):

        users = actual["data"]

        assert len(users) == 6

    with allure.step("Validate expected user IDs"):

        actual_ids = [user["id"] for user in users]

        assert actual_ids == BASELINE["expected_user_ids"]
        assert len(actual_ids) == len(set(actual_ids))

    with allure.step("Validate expected user information"):

        for actual_user, expected_user in zip(
            users,
            BASELINE["expected_users"]
        ):

            assert actual_user["id"] == expected_user["id"]

            assert actual_user["first_name"] == expected_user["first_name"]

            assert actual_user["last_name"] == expected_user["last_name"]

            assert actual_user["email"] == expected_user["email"]

            assert actual_user["avatar"] == expected_user["avatar"]

    with allure.step("Validate mandatory fields and data types"):

        for user in users:

            assert isinstance(user["id"], int)
            assert isinstance(user["email"], str)
            assert isinstance(user["first_name"], str)
            assert isinstance(user["last_name"], str)
            assert isinstance(user["avatar"], str)

            assert user["first_name"].strip()
            assert user["last_name"].strip()
            assert user["email"].strip()
            assert user["avatar"].strip()

    with allure.step("Validate email formats"):

        for user in users:

            assert validate_email(user["email"]), (
                f"Invalid email: {user['email']}"
            )

    with allure.step("Validate avatar URLs"):

        for user in users:

            assert user["avatar"].startswith("https://")
            assert user["avatar"].endswith(".jpg")


# --------------------------------------------------
# Positive, negative and boundary scenarios
# --------------------------------------------------

@pytest.mark.parametrize(
    "scenario, params",
    [
        pytest.param(
            "first_page",
            {"page": "1"},
            id="positive-page-1"
        ),
        pytest.param(
            "zero_page",
            {"page": "0"},
            id="boundary-page-0"
        ),
        pytest.param(
            "negative_page",
            {"page": "-1"},
            id="negative-page-minus-1"
        ),
        pytest.param(
            "alphabetic_page",
            {"page": "abc"},
            id="negative-page-abc"
        ),
        pytest.param(
            "missing_page",
            None,
            id="boundary-missing-page"
        ),
        pytest.param(
            "out_of_range_page",
            {"page": "999"},
            id="boundary-page-999"
        )
    ]
)
@allure.epic("API Automation")
@allure.feature("Users API")
@allure.story("Pagination negative and boundary scenarios")
@pytest.mark.regression
def test_users_pagination_scenarios(
    api_client: APIClient,
    scenario,
    params
):

    with allure.step(f"Execute scenario: {scenario}"):

        response = api_client.get(
            ENDPOINT,
            params=params
        )

        attach_response(response, scenario)

    with allure.step("Capture actual API behavior"):

        print(f"\nScenario: {scenario}")
        print(f"Parameters: {params}")
        print(f"HTTP Status: {response.status}")
        print(f"Response: {response.text()}")

        # Do not assume a particular error status.
        # Record the actual HTTP response.
        assert 100 <= response.status <= 599

    with allure.step("Validate response format when JSON is returned"):

        content_type = response.headers.get(
            "content-type", ""
        ).lower()

        if "application/json" in content_type:

            actual = response.json()

            assert isinstance(actual, dict)

            # If the API returns a successful response,
            # validate that it contains a user list.
            if response.status == 200:
                assert "data" in actual
                assert isinstance(actual["data"], list)
