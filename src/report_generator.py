"""Generate a local HTML dashboard from pytest JUnit XML."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
from html import escape
from pathlib import Path
from xml.etree import ElementTree


@dataclass(frozen=True)
class TestRecord:
    """A test result read from JUnit XML."""

    name: str
    classname: str
    status: str
    duration: float
    detail: str = ""


def parse_junit_xml(xml_path: str | Path) -> list[TestRecord]:
    """Parse test cases and classify their observed status."""
    root = ElementTree.parse(xml_path).getroot()
    records: list[TestRecord] = []

    for case in root.iter("testcase"):
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")

        if failure is not None:
            status = "failed"
            detail = failure.get("message", "") or (failure.text or "")
        elif error is not None:
            status = "error"
            detail = error.get("message", "") or (error.text or "")
        elif skipped is not None:
            status = "skipped"
            detail = skipped.get("message", "") or (skipped.text or "")
        else:
            status = "passed"
            detail = ""

        try:
            duration = float(case.get("time", "0"))
        except ValueError:
            duration = 0.0

        records.append(
            TestRecord(
                name=case.get("name", "Unnamed test"),
                classname=case.get("classname", ""),
                status=status,
                duration=duration,
                detail=detail.strip(),
            )
        )

    return records


def _status_counts(records: list[TestRecord]) -> dict[str, int]:
    counts = {"passed": 0, "failed": 0, "error": 0, "skipped": 0}
    for record in records:
        counts[record.status] += 1
    return counts


def build_dashboard(records: list[TestRecord], source: str) -> str:
    """Build a static dashboard using only observed test records."""
    counts = _status_counts(records)
    total = len(records)
    duration = sum(record.duration for record in records)
    pass_rate = round((counts["passed"] / total) * 100) if total else 0

    rows = []
    for record in records:
        status_class = record.status
        rows.append(
            "<tr>"
            f"<td>{escape(record.classname)}</td>"
            f"<td>{escape(record.name)}</td>"
            f"<td><span class=\"status {status_class}\">{escape(record.status)}</span></td>"
            f"<td>{record.duration:.3f}s</td>"
            f"<td>{escape(record.detail)}</td>"
            "</tr>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>UI Extent Report</title>
  <style>
    body {{ margin: 0; background: #07111f; color: #e6edf7; font-family: Arial, sans-serif; }}
    main {{ max-width: 1200px; margin: auto; padding: 32px; }}
    h1 {{ margin-bottom: 6px; }}
    .source {{ color: #8da2bd; margin-bottom: 24px; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; }}
    .card, .panel {{ background: #10243b; border: 1px solid #23415f; border-radius: 12px; padding: 20px; }}
    .card strong {{ display: block; font-size: 32px; margin-top: 8px; }}
    .panel {{ margin-top: 20px; overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: 12px; border-bottom: 1px solid #23415f; text-align: left; }}
    th {{ color: #95a7bd; }}
    .status {{ padding: 4px 8px; border-radius: 999px; text-transform: capitalize; }}
    .passed {{ background: #165d3b; color: #89f0bd; }}
    .failed, .error {{ background: #742e34; color: #ffadb5; }}
    .skipped {{ background: #71591c; color: #ffe08a; }}
  </style>
</head>
<body>
  <main>
    <h1>UI Extent Report</h1>
    <div class="source">Source: {escape(source)}</div>
    <div class="source">Generated: {escape(datetime.now().isoformat(timespec="seconds"))}</div>
    <section class="cards">
      <div class="card">Total Tests<strong>{total}</strong></div>
      <div class="card">Passed<strong>{counts["passed"]}</strong></div>
      <div class="card">Failed<strong>{counts["failed"]}</strong></div>
      <div class="card">Errors<strong>{counts["error"]}</strong></div>
      <div class="card">Skipped<strong>{counts["skipped"]}</strong></div>
      <div class="card">Pass Rate<strong>{pass_rate}%</strong></div>
      <div class="card">Duration<strong>{duration:.3f}s</strong></div>
    </section>
    <section class="panel">
      <h2>Test Execution Details</h2>
      <table>
        <thead><tr><th>Class</th><th>Test</th><th>Status</th><th>Duration</th><th>Detail</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def generate_report(
    xml_path: str | Path,
    output_path: str | Path,
) -> Path:
    """Generate an HTML dashboard and return its path."""
    source = Path(xml_path)
    destination = Path(output_path)
    records = parse_junit_xml(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        build_dashboard(records, str(source)),
        encoding="utf-8",
    )
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a UI test dashboard")
    parser.add_argument(
        "--input",
        default="reports/ui-results.xml",
        help="JUnit XML input path",
    )
    parser.add_argument(
        "--output",
        default="reports/extent-report.html",
        help="HTML dashboard output path",
    )
    args = parser.parse_args()

    destination = generate_report(args.input, args.output)
    print(f"Generated report: {destination}")


if __name__ == "__main__":
    main()
