from pathlib import Path

import pytest

from generate_report_portal import generate_portal


def _create_report(report_path: Path) -> None:
    report_path.mkdir(parents=True)
    (report_path / "index.html").write_text(
        "<!doctype html><title>Allure report</title>",
        encoding="utf-8",
    )


def test_generate_portal_uses_site_reports_and_current_pipeline_run(
    tmp_path: Path,
) -> None:
    reports_root = tmp_path / "site" / "reports"
    latest_ui = reports_root / "ui" / "run-43-49804515740"
    ui_archive = reports_root / "ui" / "ui_20261216_190409"
    api_archive = reports_root / "api" / "api_20261216_190640"
    combined_report = reports_root / "all" / "run-44-49805000000"
    for report_path in (latest_ui, ui_archive, api_archive, combined_report):
        _create_report(report_path)

    output = generate_portal(
        reports_root,
        tmp_path / "site" / "index.html",
        latest_suite="ui",
        latest_report_name=latest_ui.name,
    )
    content = output.read_text(encoding="utf-8")

    assert 'href="reports/ui/run-43-49804515740/"' in content
    assert 'href="reports/ui/ui_20261216_190409/"' in content
    assert 'href="reports/api/api_20261216_190640/"' in content
    assert 'href="reports/all/run-44-49805000000/"' in content
    assert 'id="all"' in content


def test_generate_portal_rejects_missing_pipeline_report(
    tmp_path: Path,
) -> None:
    with pytest.raises(ValueError, match="was not found for ui"):
        generate_portal(
            tmp_path / "site" / "reports",
            tmp_path / "site" / "index.html",
            latest_suite="ui",
            latest_report_name="run-43-49804515740",
        )
