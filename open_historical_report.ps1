param(
    [string]$RunName
)

$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$baseDir = Join-Path $projectDir "allure-history-reports"

if (-not (Test-Path -LiteralPath $baseDir)) {
    Write-Error "Allure history folder not found: $baseDir"
    exit 1
}

$runs = Get-ChildItem -LiteralPath $baseDir -Directory |
    Where-Object {
        if ($_.Name -notlike "run_*") {
            return $false
        }

        $newReport = Join-Path $_.FullName "allure-report\index.html"
        $legacyReport = Join-Path $_.FullName "report\index.html"
        return (Test-Path -LiteralPath $newReport) -or
            (Test-Path -LiteralPath $legacyReport)
    } |
    Sort-Object Name -Descending

if ($runs.Count -eq 0) {
    Write-Error "No generated Allure history reports found in $baseDir"
    exit 1
}

if ([string]::IsNullOrWhiteSpace($RunName)) {
    Write-Host "Available Allure history reports:" -ForegroundColor Cyan
    for ($index = 0; $index -lt $runs.Count; $index++) {
        Write-Host ("[{0}] {1}" -f $index, $runs[$index].Name)
    }

    $selection = Read-Host "Enter the number to open"
    if ($selection -notmatch "^\d+$" -or
        [int]$selection -ge $runs.Count) {
        Write-Error "Invalid report selection."
        exit 1
    }

    $selectedRun = $runs[[int]$selection]
}
else {
    $selectedRun = $runs | Where-Object Name -eq $RunName | Select-Object -First 1
    if ($null -eq $selectedRun) {
        Write-Error "Run report not found: $RunName"
        exit 1
    }
}

$reportDir = Join-Path $selectedRun.FullName "allure-report"
if (-not (Test-Path -LiteralPath (Join-Path $reportDir "index.html"))) {
    $reportDir = Join-Path $selectedRun.FullName "report"
}
Write-Host "Opening Allure history report: $($selectedRun.Name)" -ForegroundColor Green
allure open "$reportDir"
