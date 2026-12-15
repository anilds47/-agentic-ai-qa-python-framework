from src.models.test_case import TestCase
import pytest
from pydantic import ValidationError


def test_test_case_defaults():
    case = TestCase(
        test_case_id="TC-001",
        requirement_id="REQ-001",
        title="Valid login",
        expected_result="User is signed in",
    )
    assert case.priority == "Medium"
    assert case.steps == []


def test_test_case_rejects_invalid_scenario_type():
    with pytest.raises(ValidationError):
        TestCase(
            test_case_id="TC-001",
            requirement_id="REQ-001",
            title="Invalid scenario",
            expected_result="Validation fails",
            scenario_type="unknown",
        )


def test_test_case_normalizes_model_output_shapes():
    case = TestCase(
        test_case_id="TC-001",
        requirement_id="REQ-001",
        title="Valid login",
        preconditions="User is registered",
        steps="Enter valid credentials",
        test_type="Negative",
        priority="normal",
        test_data=[
            {"name": "Email", "value": "user@example.com"},
            {"title": "Product", "description": "P001"},
        ],
        expected_result="An error is displayed",
        scenario_type="Negative",
    )

    assert case.preconditions == ["User is registered"]
    assert case.steps == ["Enter valid credentials"]
    assert case.test_type == "Functional"
    assert case.priority == "Medium"
    assert case.test_data == {
        "Email": "user@example.com",
        "Product": "P001",
    }
