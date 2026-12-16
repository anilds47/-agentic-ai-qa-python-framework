"""Tests for the command-line entry point."""

from pathlib import Path
from unittest.mock import Mock

import pytest

import src.main
from src.models.qa_responses import parse_test_case_response


def _batch():
    return parse_test_case_response(
        """{
          "test_cases": [
            {
              "test_case_id": "TC-001",
              "requirement_id": "REQ-001",
              "title": "Add product to cart",
              "steps": ["Select a product", "Add it to cart"],
              "expected_result": "The product is in the cart",
              "scenario_type": "positive"
            }
          ]
        }"""
    )


def test_main_generates_test_cases_from_requirement(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    generator = Mock()
    generator.generate.return_value = _batch()
    generator_type = Mock(return_value=generator)
    monkeypatch.setattr(src.main, "TestCaseGenerator", generator_type)
    monkeypatch.setattr(src.main, "QAOrchestrator", Mock())

    src.main.main([
        "--task",
        "test-cases",
        "--requirement",
        "User adds a product to the cart.",
    ])

    generator.generate.assert_called_once_with(
        user_story="User adds a product to the cart.",
        input_files=[],
    )
    assert "TC-001" in capsys.readouterr().out


def test_main_exports_test_cases_from_input_file(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    generator = Mock()
    generator.generate_and_export.return_value = (
        _batch(),
        Path("generated/test-cases.xlsx"),
    )
    generator_type = Mock(return_value=generator)
    monkeypatch.setattr(src.main, "TestCaseGenerator", generator_type)
    monkeypatch.setattr(src.main, "QAOrchestrator", Mock())

    src.main.main([
        "--task",
        "test-cases",
        "--input-file",
        "requirements.docx",
        "--export-excel",
        "generated/test-cases.xlsx",
    ])

    generator.generate_and_export.assert_called_once_with(
        "generated/test-cases.xlsx",
        user_story="",
        input_files=["requirements.docx"],
    )
    assert "Exported test cases" in capsys.readouterr().out


def test_main_accepts_api_testing_task(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    orchestrator = Mock()
    orchestrator.execute.return_value = '{"task": "api-testing"}'
    monkeypatch.setattr(
        src.main,
        "QAOrchestrator",
        Mock(return_value=orchestrator),
    )

    src.main.main([
        "--task",
        "api-testing",
        "--requirement",
        "Test GET /api/users pagination.",
    ])

    orchestrator.execute.assert_called_once_with(
        task="api-testing",
        requirement="Test GET /api/users pagination.",
    )
    assert "api-testing" in capsys.readouterr().out
