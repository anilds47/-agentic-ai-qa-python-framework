from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from openpyxl import Workbook, load_workbook
from docx import Document

from src.core.orchestrator import QAOrchestrator
from src.models.qa_responses import parse_test_case_response
from src.services.document_ingestion import (
    DocumentIngestionError,
    ingest_file,
)
from src.services.test_case_export import export_test_cases_excel
from src.services.test_case_generator import TestCaseGenerator


def test_generate_validates_structured_test_cases():
    orchestrator = Mock(spec=QAOrchestrator)
    orchestrator.run.return_value = """{
      "test_cases": [
        {
          "test_case_id": "TC-001",
          "requirement_id": "REQ-001",
          "title": "Valid age",
          "steps": ["Enter the minimum allowed age"],
          "expected_result": "The age is accepted",
          "scenario_type": "boundary"
        }
      ],
      "requirement_ids": ["REQ-001"],
      "assumptions": [],
      "open_questions": []
    }"""

    batch = TestCaseGenerator(orchestrator).generate(
        user_story="A user must enter an allowed age."
    )

    assert batch.test_cases[0].requirement_id == "REQ-001"
    assert batch.test_cases[0].scenario_type == "boundary"
    orchestrator.run.assert_called_once()


def test_parse_accepts_single_test_case_object():
    batch = parse_test_case_response("""{
      "test_case_id": "TC-001",
      "requirement_id": "REQ-001",
      "title": "Add product",
      "steps": ["Add product to cart"],
      "expected_result": "Product is in the cart"
    }""")

    assert len(batch.test_cases) == 1
    assert batch.test_cases[0].test_case_id == "TC-001"


def test_generate_requires_source():
    with pytest.raises(ValueError, match="user story"):
        TestCaseGenerator(Mock(spec=QAOrchestrator)).generate()


def test_ingest_docx(tmp_path: Path):
    path = tmp_path / "requirements.docx"
    document = Document()
    document.add_paragraph("A registered user can sign in.")
    document.save(path)

    ingested = ingest_file(path)

    assert "registered user" in ingested.text
    assert ingested.image_base64 is None


def test_ingest_xlsx(tmp_path: Path):
    path = tmp_path / "requirements.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Requirements"
    sheet.append(["Requirement ID", "Description"])
    sheet.append(["REQ-001", "User can sign in"])
    workbook.save(path)

    ingested = ingest_file(path)

    assert "[Worksheet: Requirements]" in ingested.text
    assert "REQ-001" in ingested.text


def test_ingest_pdf(tmp_path: Path):
    path = tmp_path / "requirements.pdf"
    path.write_bytes(b"%PDF-1.4 synthetic")
    page = Mock()
    page.extract_text.return_value = "REQ-001: User can sign in."
    reader = Mock()
    reader.pages = [page]

    with patch("src.services.document_ingestion.PdfReader", return_value=reader):
        ingested = ingest_file(path)

    assert ingested.path == path
    assert "REQ-001" in ingested.text
    assert ingested.image_base64 is None


def test_ingest_screenshot_as_vision_image(tmp_path: Path):
    path = tmp_path / "requirements.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\nsynthetic-screenshot")

    ingested = ingest_file(path)

    assert ingested.image_base64
    assert "[Screenshot:" in ingested.text


def test_ingest_rejects_unsupported_extension(tmp_path: Path):
    path = tmp_path / "requirements.txt"
    path.write_text("Requirement", encoding="utf-8")

    with pytest.raises(DocumentIngestionError, match="Unsupported input type"):
        ingest_file(path)


def test_export_test_cases_to_excel(tmp_path: Path):
    batch = parse_test_case_response("""{
      "test_cases": [
        {
          "test_case_id": "TC-001",
          "requirement_id": "REQ-001",
          "title": "Valid login",
          "steps": ["Enter valid credentials"],
          "expected_result": "User is signed in",
          "scenario_type": "positive"
        }
      ]
    }""")
    output = tmp_path / "test-cases.xlsx"

    destination = export_test_cases_excel(batch.test_cases, output)

    assert destination == output
    workbook = load_workbook(output)
    sheet = workbook.active
    assert sheet["A1"].value == "Test Case ID"
    assert sheet["A2"].value == "TC-001"
    assert sheet["B2"].value == "REQ-001"
    workbook.close()


def test_export_neutralizes_formula_prefixes(tmp_path: Path):
    batch = parse_test_case_response("""{
      "test_cases": [
        {
          "test_case_id": "TC-001",
          "requirement_id": "REQ-001",
          "title": "=HYPERLINK",
          "steps": ["=1+1"],
          "expected_result": "@SUM(1,1)"
        }
      ]
    }""")
    output = tmp_path / "formula-safe.xlsx"

    export_test_cases_excel(batch.test_cases, output)

    workbook = load_workbook(output)
    sheet = workbook.active
    assert sheet["C2"].value == "'=HYPERLINK"
    assert sheet["H2"].value == "1. =1+1"
    assert sheet["J2"].value.startswith("'@SUM")
    workbook.close()
