# Agentic AI QA Framework

A Windows-friendly Agentic AI QA framework for requirement analysis, test-case
generation, Playwright UI automation, API testing, execution reporting and
Allure history deployment.

## Technology

- Python 3.11+
- pytest and pytest-playwright
- Playwright for UI automation
- Requests for API testing
- Pydantic for response validation
- Ollama for local AI generation
- Allure for historical test reporting
- GitHub Actions and GitHub Pages for CI reporting

## Setup

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Install Ollama separately, then pull the local model:

```powershell
ollama pull qwen2.5:3b
```

Install Playwright Chromium for UI tests:

```powershell
python -m playwright install chromium
```

## Project Structure

```text
agentic-ai-qa/
├── .github/
│   ├── agents/                  # Copilot specialist definitions
│   ├── prompts/                 # Copilot prompt templates
│   ├── skills/                  # Requirement, test and reporting skills
│   └── workflows/
│       ├── playwright.yml       # Runs UI/API tests
│       └── deploy-allure.yml    # Generates and deploys Allure reports
├── config/
├── docs/
├── postman/
├── reports/
│   ├── ui/                      # Current UI results and report
│   ├── api/                     # Current API results and report
│   └── all/                     # Optional combined report
├── generated/
│   └── automation_plans/
├── src/
│   ├── core/                    # Routing, context, orchestration and Ollama
│   ├── framework/               # Playwright drivers, pages and locators
│   ├── generators/              # UI automation generation
│   ├── models/                  # Pydantic test-case contracts
│   ├── services/                # Ingestion, test-case and Excel generation
│   ├── api/                     # API client implementation
│   ├── main.py
│   └── report_generator.py
├── test_data/
├── tests/
│   ├── ui/                      # Playwright UI tests
│   ├── api/                     # REST API tests
│   └── unit/                    # Framework unit tests
├── generate_report_portal.py
├── run_tests.ps1
└── open_historical_report.ps1
```

## Test-Case Generation

Generate test cases from a requirement:

```powershell
python -m src.main --task test-cases `
  --requirement "A registered user can add a product to the cart."
```

Generate test cases from a document and export them to Excel:

```powershell
python -m src.main --task test-cases `
  --input-file requirements.docx `
  --export-excel generated/test-cases.xlsx
```

Supported input types include PDF, DOCX, XLSX and screenshots.

## UI Automation Generation

Generate a Playwright UI test file:

```powershell
python -m src.main --task ui-automation `
  --requirement "A registered user adds a product to the cart."
```

Generated scripts are written to `tests/ui/`. Model-generated locators and
URLs are placeholders until reviewed and replaced with application-specific
values. Do not execute unreviewed generated code automatically.

## Running Tests

Run all unit tests:

```powershell
python -m pytest tests/unit -v
```

Run UI tests:

```powershell
python -m pytest tests/ui -v
```

Run API tests:

```powershell
$env:REQRES_API_KEY = "your-synthetic-or-approved-key"
python -m pytest tests/api -v
```

API tests target the configured ReqRes-compatible environment. Keep test data
synthetic and do not commit credentials or `.env` files.

## Allure Reports

Run and archive UI, API, or combined tests:

```powershell
.\run_tests.ps1 -Module ui
.\run_tests.ps1 -Module api
.\run_tests.ps1 -Module all
```

Add `-NoOpenReport` for CI or non-interactive execution:

```powershell
.\run_tests.ps1 -Module ui -NoOpenReport
```

Each suite stores its current output under:

```text
reports/<suite>/allure-results/
reports/<suite>/allure-report/
reports/<suite>/history/
reports/<suite>/archives/
```

For example:

```text
reports/ui/allure-results/
reports/ui/allure-report/
reports/ui/archives/Automation_run_ui_2026-12-17_12-07-PM/
reports/api/archives/Automation_run_api_2026-12-17_12-10-PM/
```

Historical report names use:

```text
Automation_run_ui_YYYY-MM-DD_hh-mm-AM/PM
Automation_run_api_YYYY-MM-DD_hh-mm-AM/PM
```

Timestamps use Indian Standard Time (`Asia/Kolkata`, UTC+05:30).

## Failed-Test Screenshots

Failed Playwright tests create screenshots through the shared pytest hook in
`conftest.py`.

Screenshot locations:

```text
reports/<suite>/allure-results/*-attachment.png
reports/<suite>/archives/<run-name>/data/attachments/
```

Screenshots are attached to the corresponding failed Allure test and appear
under its Attachments section. For direct local runs, Playwright tracing may
also generate files in `test-results/` if tracing is enabled.

Do not use real credentials or personal data in screenshot evidence. Existing
screenshots should be reviewed before sharing or publishing.

## Historical Allure Viewer

Open an archived UI report:

```powershell
.\open_historical_report.ps1 -Module ui
```

Open a named report:

```powershell
.\open_historical_report.ps1 `
  -Module ui `
  -RunName Automation_run_ui_2026-12-17_12-07-PM
```

The same command supports API and combined suites:

```powershell
.\open_historical_report.ps1 -Module api
.\open_historical_report.ps1 -Module all
```

## Report Portal

Generate the local portal:

```powershell
python generate_report_portal.py
```

The portal is written to `index.html` and reads:

```text
reports/ui/
reports/api/
reports/all/
```

It shows:

- the latest report as the Open Latest link
- up to five previous UI/API report links
- API and combined report tabs when those reports exist

GitHub Actions deploys the same portal structure to GitHub Pages under
`reports/<suite>/`. The deployed dashboard URL and report links are available
from the `Generate and Deploy Allure Reports` workflow.

## GitHub Actions

The workflows are:

- `.github/workflows/playwright.yml` — runs the selected UI, API or combined suite
- `.github/workflows/deploy-allure.yml` — restores history, generates the portal,
  uploads the Pages artifact and deploys reports

GitHub Actions uploads the selected suite artifact only. The deployment
workflow downloads it and publishes it under `reports/<suite>/`.

Set `REQRES_API_KEY` in GitHub repository secrets when running API tests.
Never commit API keys or other credentials.

## Unit Tests

Run the framework unit suite:

```powershell
python -m pytest tests/unit -v
```

## Safety

- This framework is an automation aid, not an autonomous production executor.
- Review generated test cases and automation code before use.
- Use synthetic test data.
- Do not target production or destructive flows without explicit approval.
- Never hard-code secrets or commit `.env`.
