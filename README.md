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

Run the read-only ReqRes API tests:

```powershell
python -m pytest tests/api -v `
    --alluredir=allure-current-reports/allure-results `
    --clean-alluredir
allure generate allure-current-reports/allure-results `
    --clean `
    -o allure-current-reports/allure-report
```

The suite uses GET requests only and closes its HTTP session after the run. No
server-side cleanup is required. Set `REQRES_BASE_URL` to target an approved
compatible test environment. The anonymous ReqRes demo endpoint has a low
daily limit; set `REQRES_API_KEY` to your own ReqRes key (for example, through
your terminal environment or CI secrets) to avoid relying on the shared
keyless quota. Do not hard-code or commit the key. `--clean-alluredir` clears
previous results in that report directory before the test run.

Create a timestamped Allure history report for every UI test run:

```powershell
.\run_tests.ps1
```

The current report is stored in
`allure-current-reports\allure-report`, with raw results in
`allure-current-reports\allure-results`. A timestamped copy is also archived in
`allure-history-reports\run_YYYYMMDD_HHMMSS`. Previous Allure history is copied
into the current run before report generation. The current report is opened
automatically, and existing timestamped run folders remain unchanged.

Open a stored historical Allure report:

```powershell
.\open_historical_report.ps1
```

The script lists available `run_YYYYMMDD_HHMMSS` folders. To open a specific
run directly:

```powershell
.\open_historical_report.ps1 -RunName run_20261215_101841
```

Supported test-case inputs are user-story text and PDF, DOCX, XLSX or screenshot files.
Generated test cases are Pydantic-validated and exported through the human-review workflow.

This is a starter scaffold, not a production-ready autonomous test platform. Review generated content before use. Never run destructive tests or target production without authorization.
