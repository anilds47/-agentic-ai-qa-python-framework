from pathlib import Path

import pytest

from generate_report_portal import (
    create_historical_report_directory,
    generate_portal,
)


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
    latest_ui = reports_root / "ui" / "Automation_run_ui_2026-12-17_10-21-AM"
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

    assert 'href="reports/ui/Automation_run_ui_2026-12-17_10-21-AM/"' in content
    assert content.count(
        'href="reports/ui/Automation_run_ui_2026-12-17_10-21-AM/"'
    ) == 1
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
            latest_report_name="Automation_run_ui_2026-12-17_10-21-AM",
        )


def test_historical_report_directory_uses_suite_naming(
    tmp_path: Path,
) -> None:
    report_directory = create_historical_report_directory(
        tmp_path / "reports",
        "ui",
    )

    assert report_directory.parent == tmp_path / "reports" / "ui"
    assert report_directory.name.startswith("Automation_run_ui_")


def test_available_reports_excludes_latest_and_shows_five(tmp_path: Path) -> None:
    reports_root = tmp_path / "site" / "reports"
    latest = reports_root / "ui" / "Automation_run_ui_2026-12-17_12-20-PM"
    historical = [
        reports_root / "ui" / f"Automation_run_ui_2026-12-17_12-{minute:02d}-PM"
        for minute in range(15, 10, -1)
    ]

    for report_path in [latest, *historical]:
        _create_report(report_path)

    content = generate_portal(
        reports_root,
        tmp_path / "site" / "index.html",
        latest_suite="ui",
        latest_report_name=latest.name,
    ).read_text(encoding="utf-8")

    assert content.count('class="report-link"') == 5


def test_portal_ignores_legacy_run_id_directory(tmp_path: Path) -> None:
    reports_root = tmp_path / "site" / "reports"
    legacy = reports_root / "ui" / "run-62-499842225267"
    named = reports_root / "ui" / "Automation_run_ui_2026-12-17_12-20-PM"

    _create_report(legacy)
    _create_report(named)

    content = generate_portal(
        reports_root,
        tmp_path / "site" / "index.html",
    ).read_text(encoding="utf-8")

    assert "run-62-499842225267" not in content
