param(
    [ValidateSet("ui", "api", "all", "mobile")]
    [string]$Module = "ui",

    [string]$RunName
)

$ProjectRoot = $PSScriptRoot
$ArchivePath = Join-Path $ProjectRoot "reports\$Module\archives"
$LegacyArchivePath = Join-Path $ProjectRoot "allure-history-reports"
$UseLegacyLayout = $false

$Runs = @()
if (Test-Path -LiteralPath $ArchivePath -PathType Container) {
    $Runs = @(
        Get-ChildItem -LiteralPath $ArchivePath -Directory |
            Where-Object {
                Test-Path -LiteralPath (Join-Path $_.FullName "index.html")
            } |
            Sort-Object Name -Descending
    )
}

# Keep access to older UI reports created before per-suite archives existed.
if ($Runs.Count -eq 0 -and $Module -eq "ui" -and
    (Test-Path -LiteralPath $LegacyArchivePath -PathType Container)) {
    $UseLegacyLayout = $true
    $Runs = @(
        Get-ChildItem -LiteralPath $LegacyArchivePath -Directory |
            Where-Object {
                $AllureReport = Join-Path $_.FullName "allure-report\index.html"
                $LegacyReport = Join-Path $_.FullName "report\index.html"
                (Test-Path -LiteralPath $AllureReport) -or
                    (Test-Path -LiteralPath $LegacyReport)
            } |
            Sort-Object Name -Descending
    )
}

if ($Runs.Count -eq 0) {
    Write-Error "No archived Allure reports found for '$Module'."
    exit 1
}

if ([string]::IsNullOrWhiteSpace($RunName)) {
    Write-Host "Available $Module Allure reports:" -ForegroundColor Cyan
    for ($Index = 0; $Index -lt $Runs.Count; $Index++) {
        Write-Host ("[{0}] {1}" -f $Index, $Runs[$Index].Name)
    }

    $Selection = Read-Host "Enter the number to open"
    if ($Selection -notmatch "^\d+$" -or [int]$Selection -ge $Runs.Count) {
        Write-Error "Invalid report selection."
        exit 1
    }
    $SelectedRun = $Runs[[int]$Selection]
}
else {
    $SelectedRun = $Runs |
        Where-Object Name -eq $RunName |
        Select-Object -First 1
    if ($null -eq $SelectedRun) {
        Write-Error "Report not found for '$Module': $RunName"
        exit 1
    }
}

$ReportDirectory = $SelectedRun.FullName
if ($UseLegacyLayout) {
    $ReportDirectory = Join-Path $SelectedRun.FullName "allure-report"
    if (-not (Test-Path -LiteralPath (Join-Path $ReportDirectory "index.html"))) {
        $ReportDirectory = Join-Path $SelectedRun.FullName "report"
    }
}

Write-Host "Opening $Module Allure report: $($SelectedRun.Name)" `
    -ForegroundColor Green
& allure open $ReportDirectory
