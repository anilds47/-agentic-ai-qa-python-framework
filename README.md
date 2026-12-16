# Agentic AI QA Starter

A Windows-friendly starter scaffold for a skill-driven QA assistant using Python, Ollama and GitHub Copilot.

## Setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Install Ollama separately, then:
```powershell
ollama pull qwen2.5:3b
python -m src.main --list-skills
python -m pytest -v
```

Example:
```powershell
python -m src.main --task test-cases --requirement "A registered user can sign in with valid credentials."
python -m src.main --task test-cases --input-file requirements.docx --export-excel generated/test-cases.xlsx
python -m src.main --task ui-automation --requirement "user validate the product filter"
python -m src.main --task api-testing --requirement "Validate GET https://reqres.in/api/users?page=2"
```

Generate an HTML dashboard from UI test results:

```powershell
python -m pytest tests/ui/test_login.py --junitxml=reports/ui-results.xml
python -m src.report_generator
```

The Extent-style report is written to `reports/extent-report.html`.

Run and archive UI, API, or combined Allure reports:

```powershell
.\run_tests.ps1 -Module ui
.\run_tests.ps1 -Module api
.\run_tests.ps1 -Module all
```

`all` runs every test under `tests/`. Each suite keeps its current results,
report, and Allure trend history under `reports/<suite>/`; generated report
snapshots are archived under `reports/<suite>/archives/<suite>_<timestamp>/`
(for example, `reports/api/archives/api_20261216_174332/`).
`-NoOpenReport` generates and archives the report without opening it, which is
useful in CI.
GitHub Pages publishes reports under `reports/<suite>/`, with the latest run
and timestamped suite archives kept separate.

The API suite uses GET requests only and closes its HTTP session after the
run. No server-side cleanup is required. Set `REQRES_BASE_URL` to target an
approved compatible test environment. The anonymous ReqRes demo endpoint has
a low daily limit; set `REQRES_API_KEY` to your own ReqRes key through your
terminal environment or CI secrets to avoid relying on the shared keyless
quota. Do not hard-code or commit the key.

Open an archived report:
```powershell
.\open_historical_report.ps1 -Module ui
.\open_historical_report.ps1 -Module api -RunName api_20261216_174332
```

Omit `-RunName` to select from the available archives. The report viewer also
supports existing UI archives under `allure-history-reports`.

Supported test-case inputs are user-story text and PDF, DOCX, XLSX or screenshot files.
Generated test cases are Pydantic-validated and exported through the human-review workflow.

This is a starter scaffold, not a production-ready autonomous test platform. Review generated content before use. Never run destructive tests or target production without authorization.
