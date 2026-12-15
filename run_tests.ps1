
param(
    [string]$PythonCommand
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

$currentDir = "allure-current-reports"
$historyBaseDir = "allure-history-reports"
$archiveDir = Join-Path $historyBaseDir "run_$timestamp"
$resultsDir = Join-Path $currentDir "allure-results"
$reportDir = Join-Path $currentDir "allure-report"
$historyDir = Join-Path $historyBaseDir "history"

if (-not [string]::IsNullOrWhiteSpace($env:GITHUB_OUTPUT)) {
    "run_dir=$currentDir" | Out-File `
        -FilePath $env:GITHUB_OUTPUT `
        -Encoding utf8 `
        -Append
}

if (Test-Path -LiteralPath $currentDir) {
    Remove-Item -LiteralPath $currentDir -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $resultsDir | Out-Null
New-Item -ItemType Directory -Force -Path $historyDir | Out-Null

Write-Host "Starting UI Automation Tests..." -ForegroundColor Cyan

& $PythonCommand -m pytest tests/ui -v `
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

New-Item -ItemType Directory -Force -Path $archiveDir | Out-Null
Copy-Item `
    (Join-Path $currentDir "*") `
    $archiveDir `
    -Recurse -Force

if (-not $env:CI) {
    allure open "$reportDir"
}

exit $testExitCode
