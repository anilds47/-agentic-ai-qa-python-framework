
from __future__ import annotations

import argparse
import re
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from typing import Final


# ==========================================
# Configuration
# ==========================================

ROOT: Final = Path(__file__).resolve().parent

MODULE_TITLES: Final = {
    "ui": "UI Automation Report",
    "api": "API Automation Report",
    "all": "Combined Automation Report",
}

MAX_AVAILABLE_REPORTS: Final = 5
DISCOVERED_REPORT_LIMIT: Final = MAX_AVAILABLE_REPORTS + 1

INDIA_TIMEZONE: Final = timezone(timedelta(hours=5, minutes=30))


def india_now() -> datetime:
    return datetime.now(INDIA_TIMEZONE)

# Historical naming convention:
# Automation_run_ui_2026-12-17_10-21-AM
# Automation_run_api_2026-12-17_10-21-AM

# Supports both new and older naming conventions.
ARCHIVE_DIRECTORY: Final = re.compile(
    r"Automation_(?:run_)?(ui|api|all|mobile|Api)_"
    r"(\d{4}-\d{2}-\d{2})_"
    r"(\d{2}-\d{2}-(?:AM|PM))"
    r"(?:_(\d+))?"
)


RUN_DIRECTORY: Final = re.compile(
    r"run-(\d+)-(\d+)"
)


# ==========================================
# Current Execution Report Directory
# ==========================================

def create_report_directory(
    reports_root: Path,
    module: str
) -> Path:

    module = module.lower()

    if module not in {"ui", "api"}:
        raise ValueError(f"Unsupported module: {module}")

    # Current execution naming remains unchanged.
    timestamp = india_now().strftime(
        "%Y-%m-%d_%I-%M-%p"
    )

    prefix = f"Automation_run_{module}"

    module_path = reports_root / module
    module_path.mkdir(parents=True, exist_ok=True)

    report_name = f"{prefix}_{timestamp}"
    report_directory = module_path / report_name

    sequence = 1

    while report_directory.exists():

        report_name = f"{prefix}_{timestamp}_{sequence}"
        report_directory = module_path / report_name

        sequence += 1

    report_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    return report_directory


# ==========================================
# Historical Report Directory
# ==========================================

def create_historical_report_directory(
    reports_root: Path,
    module: str
) -> Path:

    module = module.lower()

    if module not in {"ui", "api"}:
        raise ValueError(f"Unsupported module: {module}")

    # Fetch actual local system date and time
    current_time = india_now()

    timestamp = current_time.strftime(
        "%Y-%m-%d_%I-%M-%p"
    )

    # Historical naming convention
    report_name = (
        f"Automation_run_{module}_{timestamp}"
    )

    module_path = reports_root / module
    module_path.mkdir(parents=True, exist_ok=True)

    report_directory = module_path / report_name

    # Prevent overwriting historical reports
    sequence = 1

    while report_directory.exists():

        report_directory = (
            module_path /
            f"{report_name}_{sequence}"
        )

        sequence += 1

    report_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    return report_directory


# ==========================================
# Report Sorting
# ==========================================

def _report_sort_key(report: Path) -> tuple:

    if report.name == "allure-report":
        return (
            5,
            0,
            0,
            report.name
        )

    archive_match = ARCHIVE_DIRECTORY.fullmatch(
        report.name
    )

    if archive_match:

        date_time = datetime.strptime(
            (
                f"{archive_match.group(2)}_"
                f"{archive_match.group(3)}"
            ),
            "%Y-%m-%d_%I-%M-%p"
        )

        sequence = int(
            archive_match.group(4) or 0
        )

        return (
            4,
            date_time.timestamp(),
            sequence,
            report.name
        )

    run_match = RUN_DIRECTORY.fullmatch(
        report.name
    )

    if run_match:

        return (
            3,
            int(run_match.group(1)),
            int(run_match.group(2)),
            report.name
        )

    return (
        1,
        report.stat().st_mtime,
        0,
        report.name
    )


# ==========================================
# Discover Available Reports
# ==========================================

def discover_reports(
    reports_root: Path,
    module: str
) -> list[Path]:

    if module not in MODULE_TITLES:
        raise ValueError(
            f"Unsupported report suite: {module}"
        )

    module_path = reports_root / module

    if not module_path.is_dir():
        return []

    reports = [
        folder
        for folder in module_path.iterdir()
        if folder.is_dir()
        and folder.name not in {
            "allure-results",
            "allure-report",
            "history"
        }
        and (
            module == "all"
            or not folder.name.startswith("run-")
        )
        and (folder / "index.html").is_file()
    ]

    sorted_reports = sorted(
        reports,
        key=_report_sort_key,
        reverse=True
    )

    # Display only latest five UI/API reports
    if module in {"ui", "api"}:
        return sorted_reports[:DISCOVERED_REPORT_LIMIT]

    return sorted_reports


# ==========================================
# Generate Report Section
# ==========================================

def create_report_section(
    reports_root: Path,
    module: str,
    title: str,
    latest_report_name: str | None = None
) -> str:

    reports = discover_reports(
        reports_root,
        module
    )

    if latest_report_name is not None:

        latest = next(
            (
                report
                for report in reports
                if report.name == latest_report_name
            ),
            None
        )

        if latest is None:
            raise ValueError(
                f"Latest report '{latest_report_name}' "
                f"was not found for {module}"
            )

    elif reports:
        latest = reports[0]

    else:
        latest = None

    if latest is None:

        return f"""
        <h2>Latest {escape(title)}</h2>
        <div class="latest">
            No reports available yet.
        </div>
        """

    latest_link = (
        f"reports/{module}/{latest.name}/"
    )

    historical_reports = [
        report
        for report in reports
        if report.name != latest.name
    ][:MAX_AVAILABLE_REPORTS]

    links = "\n".join(
        (
            '<a class="report-link" '
            f'href="{escape(f"reports/{module}/{report.name}/", quote=True)}" '
            'target="_blank" rel="noopener noreferrer">'
            f"{escape(report.name)}</a>"
        )
        for report in historical_reports
    )

    return f"""
    <h2>Latest {escape(title)}</h2>

    <div class="latest">
        <a href="{escape(latest_link, quote=True)}"
           target="_blank"
           rel="noopener noreferrer">
           Open Latest {escape(title)}
        </a>
    </div>

    <h2>Available Reports (Latest {MAX_AVAILABLE_REPORTS})</h2>

    <div class="report-list">
        {links}
    </div>
    """


# ==========================================
# Render Dashboard
# ==========================================

def render_portal(
    reports_root: Path,
    latest_suite: str | None = None,
    latest_report_name: str | None = None
) -> str:

    if (latest_suite is None) != (
        latest_report_name is None
    ):
        raise ValueError(
            "Provide both latest_suite and latest_report_name."
        )

    if (
        latest_suite is not None
        and latest_suite not in MODULE_TITLES
    ):
        raise ValueError(
            f"Unsupported latest report suite: {latest_suite}"
        )

    suites = ["ui", "api"]

    # Show combined tab only when combined reports exist.
    if (
        discover_reports(reports_root, "all")
        or latest_suite == "all"
    ):
        suites.append("all")

    # Create dashboard tabs.
    tabs = "\n".join(
        (
            f'<button class="tab {suite}'
            f'{" active" if index == 0 else ""}" '
            f'onclick="showTab(\'{suite}\', this)">'
            f"{escape(MODULE_TITLES[suite])}</button>"
        )
        for index, suite in enumerate(suites)
    )

    # Create dashboard sections.
    section_markup = []

    for index, suite in enumerate(suites):

        active_class = (
            " active" if index == 0 else ""
        )

        latest_for_suite = (
            latest_report_name
            if suite == latest_suite
            else None
        )

        section = create_report_section(
            reports_root,
            suite,
            MODULE_TITLES[suite],
            latest_for_suite
        )

        section_markup.append(
            f'<div id="{suite}" '
            f'class="tab-content{active_class}">'
            f"{section}</div>"
        )

    sections = "\n".join(section_markup)

    return f"""<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Allure Test Execution Dashboard</title>

<style>

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    padding: 30px;
    font-family: Arial, sans-serif;
    background: #1f2937;
    color: white;
}}

h1 {{
    color: #4ade80;
    font-size: 30px;
}}

h2 {{
    margin-top: 28px;
}}

.tabs {{
    display: flex;
    gap: 12px;
    margin: 25px 0;
}}

.tab {{
    flex: 1;
    padding: 16px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-size: 17px;
    font-weight: bold;
    background: #374151;
    color: white;
}}

.tab.active {{
    background: #2563eb;
}}

.tab.api.active {{
    background: #0f766e;
}}

.tab.all.active {{
    background: #7c3aed;
}}

.tab-content {{
    display: none;
}}

.tab-content.active {{
    display: block;
}}

.latest,
.report-link {{
    display: block;
    padding: 18px;
    margin: 10px 0;
    background: #374151;
    border-radius: 8px;
}}

a {{
    color: #60a5fa;
    font-size: 16px;
}}

.latest a {{
    color: #4ade80;
    font-weight: bold;
}}

.report-link {{
    text-decoration: underline;
}}

.footer {{
    margin-top: 40px;
    color: #9ca3af;
    font-size: 13px;
}}

@media (max-width: 600px) {{

    body {{
        padding: 15px;
    }}

    .tabs {{
        flex-direction: column;
    }}

    h1 {{
        font-size: 24px;
    }}

}}

</style>

</head>

<body>

<h1>Allure Test Execution Dashboard</h1>

<div class="tabs">
    {tabs}
</div>

{sections}

<div class="footer">

    Python Playwright Automation Framework |
    UI, API &amp; Combined History

</div>

<script>

function showTab(tabId, button) {{

    document.querySelectorAll(".tab-content")
        .forEach(tab => tab.classList.remove("active"));

    document.querySelectorAll(".tab")
        .forEach(tab => tab.classList.remove("active"));

    document.getElementById(tabId)
        .classList.add("active");

    button.classList.add("active");
}}

</script>

</body>
</html>
"""


# ==========================================
# Generate Dashboard HTML
# ==========================================

def generate_portal(
    reports_root: Path,
    output: Path,
    latest_suite: str | None = None,
    latest_report_name: str | None = None
) -> Path:

    content = render_portal(
        reports_root,
        latest_suite,
        latest_report_name
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output.write_text(
        content,
        encoding="utf-8"
    )

    return output


# ==========================================
# Command Line Arguments
# ==========================================

def _parse_args() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description="Generate Allure report dashboard."
    )

    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=ROOT / "reports",
        help="Directory containing UI, API and combined reports."
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "index.html",
        help="Dashboard HTML output path."
    )

    parser.add_argument(
        "--latest-suite",
        choices=tuple(MODULE_TITLES),
        help="Suite of the current pipeline report."
    )

    parser.add_argument(
        "--latest-report",
        help="Directory name of the current pipeline report."
    )

    args = parser.parse_args()

    if (args.latest_suite is None) != (
        args.latest_report is None
    ):
        parser.error(
            "--latest-suite and --latest-report "
            "must be provided together."
        )

    return args


# ==========================================
# Main
# ==========================================

def main() -> int:

    args = _parse_args()

    output = generate_portal(
        args.reports_dir,
        args.output,
        args.latest_suite,
        args.latest_report
    )

    print(
        f"Dashboard generated successfully: {output}"
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
