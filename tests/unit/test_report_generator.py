from pathlib import Path

from src.report_generator import generate_report, parse_junit_xml


def test_generate_report_uses_observed_junit_counts(tmp_path: Path) -> None:
    xml_path = tmp_path / "ui-results.xml"
    xml_path.write_text(
        """<?xml version="1.0"?>
<testsuites>
  <testsuite tests="3" failures="1" errors="0" skipped="1">
    <testcase classname="ui.login" name="passed" time="1.0"/>
    <testcase classname="ui.login" name="failed" time="2.0">
      <failure message="assertion failed"/>
    </testcase>
    <testcase classname="ui.login" name="skipped" time="0">
      <skipped message="not available"/>
    </testcase>
  </testsuite>
</testsuites>
""",
        encoding="utf-8",
    )

    records = parse_junit_xml(xml_path)
    output = generate_report(xml_path, tmp_path / "dashboard.html")
    content = output.read_text(encoding="utf-8")

    assert [record.status for record in records] == [
        "passed",
        "failed",
        "skipped",
    ]
    assert "Total Tests<strong>3</strong>" in content
    assert "Passed<strong>1</strong>" in content
    assert "Failed<strong>1</strong>" in content
