
param(
    [string]$PythonCommand,
    [ValidateSet("smoke", "regression")]
    [string]$TestType = "smoke"
)

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

if ([string]::IsNullOrWhiteSpace($PythonCommand)) {
    $PythonCommand = if ($env:CI) {
        "python"
    }
    else {
        ".\.venv\Scripts\python.exe"
    }
}

$baseDir = "allure-history-reports"
$runDir = Join-Path $baseDir "run_$timestamp"
$resultsDir = Join-Path $runDir "allure-results"
$reportDir = Join-Path $runDir "allure-report"
$historyDir = Join-Path $baseDir "history"

New-Item -ItemType Directory -Force -Path $resultsDir | Out-Null
New-Item -ItemType Directory -Force -Path $historyDir | Out-Null

Write-Host "Starting UI Automation Tests..." -ForegroundColor Cyan

$testPath = if ($TestType -eq "regression") {
    "tests/unit"
}
else {
    "tests/ui"
}

Write-Host "Test type: $TestType ($testPath)" -ForegroundColor Cyan

& $PythonCommand -m pytest $testPath -v `
    --alluredir="$resultsDir" --clean-alluredir

$testExitCode = $LASTEXITCODE

if (Test-Path (Join-Path $historyDir "history")) {
    Copy-Item `
        (Join-Path $historyDir "history") `
        (Join-Path $resultsDir "history") `
        -Recurse -Force
}

Write-Host "Generating Allure HTML report..." -ForegroundColor Cyan

allure generate "$resultsDir" -o "$reportDir" --clean

if ($LASTEXITCODE -ne 0) {
    Write-Host "Allure report generation failed." -ForegroundColor Red
    exit 1
}

if (Test-Path (Join-Path $reportDir "history")) {
    if (Test-Path (Join-Path $historyDir "history")) {
        Remove-Item (Join-Path $historyDir "history") -Recurse -Force
    }

    Copy-Item `
        (Join-Path $reportDir "history") `
        (Join-Path $historyDir "history") `
        -Recurse -Force
}

Write-Host "UI Automation Report Generated: $reportDir" -ForegroundColor Green

if (-not $env:CI) {
    allure open "$reportDir"
}

exit $testExitCode
