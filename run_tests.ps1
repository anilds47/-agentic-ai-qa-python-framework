param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("ui", "api", "all", "mobile")]
    [string]$Module,

    [switch]$NoOpenReport
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot

if ($Module -eq "all") {
    $TestPath = Join-Path $ProjectRoot "tests"
}
else {
    $TestPath = Join-Path $ProjectRoot "tests\$Module"
}

if (-not (Test-Path -LiteralPath $TestPath -PathType Container)) {
    throw "Test directory not found for '$Module': $TestPath"
}

$ReportPath = Join-Path $ProjectRoot "reports\$Module"
$ResultsPath = Join-Path $ReportPath "allure-results"
$AllureReportPath = Join-Path $ReportPath "allure-report"
$HistoryPath = Join-Path $ReportPath "history"
$ArchivesPath = Join-Path $ReportPath "archives"
$indiaTimeZone = "India Standard Time"
try {
    $indiaTime = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId(
        [DateTime]::UtcNow,
        $indiaTimeZone
    )
}
catch {
    $indiaTime = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId(
        [DateTime]::UtcNow,
        "Asia/Kolkata"
    )
}
$RunTimestamp = $indiaTime.ToString("yyyy-MM-dd_hh-mm-tt")

function Copy-DirectoryContents {
    param(
        [Parameter(Mandatory = $true)]
        [string]$SourcePath,

        [Parameter(Mandatory = $true)]
        [string]$DestinationPath
    )

    if (-not (Test-Path -LiteralPath $SourcePath -PathType Container)) {
        return
    }

    New-Item -ItemType Directory -Force -Path $DestinationPath | Out-Null
    Get-ChildItem -LiteralPath $SourcePath -Force | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName `
            -Destination $DestinationPath `
            -Recurse `
            -Force
    }
}

function Save-AllureArchive {
    param(
        [Parameter(Mandatory = $true)]
        [string]$SourcePath,

        [Parameter(Mandatory = $true)]
        [string]$Timestamp
    )

    New-Item -ItemType Directory -Force -Path $ArchivesPath | Out-Null

    if ($Timestamp -match '^\d{8}_\d{6}$') {
        $LegacyTimestamp = [datetime]::ParseExact(
            $Timestamp,
            "yyyyMMdd_HHmmss",
            $null
        )
        $Timestamp = $LegacyTimestamp.ToString("yyyy-MM-dd_hh-mm-tt")
    }

    $ArchiveName = "Automation_run_{0}_{1}" -f $Module, $Timestamp
    $ArchivePath = Join-Path $ArchivesPath $ArchiveName
    $Suffix = 1
    while (Test-Path -LiteralPath $ArchivePath) {
        $ArchiveName = "Automation_run_{0}_{1}_{2:D3}" -f `
            $Module, $Timestamp, $Suffix
        $ArchivePath = Join-Path $ArchivesPath $ArchiveName
        $Suffix++
    }

    Copy-DirectoryContents -SourcePath $SourcePath `
        -DestinationPath $ArchivePath
    Write-Host "Archived report: $ArchivePath"
}

Write-Host "===================================="
Write-Host "Running $Module Automation Tests"
Write-Host "===================================="

New-Item -ItemType Directory -Force -Path $ReportPath | Out-Null
New-Item -ItemType Directory -Force -Path $HistoryPath | Out-Null
New-Item -ItemType Directory -Force -Path $ArchivesPath | Out-Null

# Preserve the existing report before its first replacement by this script.
$ExistingArchiveCount = @(
    Get-ChildItem -LiteralPath $ArchivesPath -Directory
).Count
$ExistingIndexPath = Join-Path $AllureReportPath "index.html"
if ((Test-Path -LiteralPath $ExistingIndexPath -PathType Leaf) -and
    $ExistingArchiveCount -eq 0) {
    $ExistingReportItem = Get-Item -LiteralPath $ExistingIndexPath
    $PreviousTimestamp = $ExistingReportItem.LastWriteTime.ToString(
        "yyyyMMdd_HHmmss"
    )
    Save-AllureArchive -SourcePath $AllureReportPath `
        -Timestamp $PreviousTimestamp
}

# Carry Allure trend data forward into the next results directory.
$ReportHistoryPath = Join-Path $AllureReportPath "history"
Copy-DirectoryContents -SourcePath $ReportHistoryPath `
    -DestinationPath $HistoryPath

if (Test-Path -LiteralPath $ResultsPath) {
    Remove-Item -LiteralPath $ResultsPath -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $ResultsPath | Out-Null

$HistoryFiles = @(Get-ChildItem -LiteralPath $HistoryPath -Force)
if ($HistoryFiles.Count -gt 0) {
    $ResultsHistoryPath = Join-Path $ResultsPath "history"
    Copy-DirectoryContents -SourcePath $HistoryPath `
        -DestinationPath $ResultsHistoryPath
    Write-Host "Previous Allure history copied into current results."
}

# Run the selected tests and retain their exit code while still generating a report.
& python -m pytest $TestPath -v "--alluredir=$ResultsPath"
$TestExitCode = $LASTEXITCODE

Write-Host "Test execution completed with exit code $TestExitCode."

& allure generate $ResultsPath --clean -o $AllureReportPath
$AllureExitCode = $LASTEXITCODE
if ($AllureExitCode -ne 0) {
    throw "Allure report generation failed with exit code $AllureExitCode."
}

Copy-DirectoryContents `
    -SourcePath (Join-Path $AllureReportPath "history") `
    -DestinationPath $HistoryPath
Save-AllureArchive -SourcePath $AllureReportPath `
    -Timestamp $RunTimestamp

Write-Host "===================================="
Write-Host "$Module REPORT GENERATED"
Write-Host "Current report: $AllureReportPath"
Write-Host "===================================="

if (-not $NoOpenReport) {
    & allure open $AllureReportPath
}

exit $TestExitCode
