from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from src.models.test_case import TestCase


def _excel_text(value: object) -> str:
    text = str(value)
    if text.startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


def export_test_cases_excel(test_cases: Iterable[TestCase], output_path: str | Path) -> Path:
    destination = Path(output_path)
    if destination.suffix.lower() != ".xlsx":
        raise ValueError("Excel output path must end with .xlsx")
    destination.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Test Cases"
    headers = [
        "Test Case ID",
        "Requirement ID",
        "Title",
        "Scenario Type",
        "Priority",
        "Test Type",
        "Preconditions",
        "Steps",
        "Test Data",
        "Expected Result",
        "Source",
        "Assumptions",
    ]
    sheet.append(headers)

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill

    for case in test_cases:
        sheet.append([
            _excel_text(case.test_case_id),
            _excel_text(case.requirement_id),
            _excel_text(case.title),
            _excel_text(case.scenario_type),
            _excel_text(case.priority),
            _excel_text(case.test_type),
            _excel_text("\n".join(case.preconditions)),
            _excel_text("\n".join(
                f"{index}. {step}" for index, step in enumerate(case.steps, 1)
            )),
            _excel_text(case.test_data),
            _excel_text(case.expected_result),
            _excel_text(case.source),
            _excel_text("\n".join(case.assumptions)),
        ])

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column in sheet.columns:
        max_length = max(
            len(str(cell.value)) if cell.value is not None else 0
            for cell in column
        )
        sheet.column_dimensions[column[0].column_letter].width = min(
            max(max_length + 2, 12),
            60,
        )

    workbook.save(destination)
    return destination
