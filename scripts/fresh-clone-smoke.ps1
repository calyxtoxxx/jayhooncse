[CmdletBinding()]
param(
    [string]$Branch = "cleanup-world-simplification",
    [string]$EdgePath = "",
    [switch]$KeepClone
)

$ErrorActionPreference = "Stop"
$repoUrl = "https://github.com/calyxtoxxx/jayhooncse.git"
$runId = (Get-Date -Format "yyyyMMdd-HHmmss") + "-" + ([guid]::NewGuid().ToString("N").Substring(0, 8))
$clonePath = Join-Path $env:TEMP ("jayhooncse-fresh-" + $runId)
$reportPath = Join-Path $env:TEMP ("jayhooncse-fresh-clone-smoke-" + $runId + ".json")
$steps = New-Object System.Collections.Generic.List[object]
$state = [ordered]@{
    status = "failed"
    branch = $Branch
    commit = $null
    node = $null
    npm = $null
    edge = $null
    steps = @()
    error = $null
    clonePath = $null
    generatedAtUtc = [DateTime]::UtcNow.ToString("o")
    reportPath = $reportPath
}

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)][string]$File,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [Parameter(Mandatory = $true)][string]$Label
    )
    Write-Host ("=== " + $Label + " ===") -ForegroundColor Cyan
    & $File @Arguments
    $code = $LASTEXITCODE
    $steps.Add([pscustomobject]@{ name = $Label; exitCode = $code })
    if ($code -ne 0) {
        throw "$Label failed with exit code $code"
    }
}

$success = $false
try {
    Get-Command git -ErrorAction Stop | Out-Null
    Get-Command node -ErrorAction Stop | Out-Null
    Get-Command npm -ErrorAction Stop | Out-Null

    $state.node = (& node --version).Trim()
    if ($LASTEXITCODE -ne 0 -or $state.node -notmatch '^v?(\d+)' -or [int]$Matches[1] -lt 22) {
        throw "Node.js 22 or later is required; detected '$($state.node)'."
    }
    $state.npm = (& npm --version).Trim()
    if ($LASTEXITCODE -ne 0) { throw "Unable to read npm version." }

    if (-not $EdgePath -and $env:EDGE_PATH -and (Test-Path -LiteralPath $env:EDGE_PATH)) {
        $EdgePath = $env:EDGE_PATH
    }
    if (-not $EdgePath) {
        $candidates = @(
            "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
        ) | Where-Object { Test-Path -LiteralPath $_ }
        if ($candidates.Count -gt 0) { $EdgePath = $candidates[0] }
    }
    if (-not $EdgePath -or -not (Test-Path -LiteralPath $EdgePath)) {
        throw "Microsoft Edge was not found. Supply -EdgePath or set EDGE_PATH."
    }
    $env:EDGE_PATH = (Resolve-Path -LiteralPath $EdgePath).Path
    $state.edge = $env:EDGE_PATH

    Invoke-Checked -File "git" -Arguments @("clone", "--depth", "1", "--single-branch", "--branch", $Branch, $repoUrl, $clonePath) -Label "Fresh shallow clone"
    $state.commit = (& git -C $clonePath rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0 -or -not $state.commit) { throw "Could not resolve cloned HEAD." }

    $webPath = Join-Path $clonePath "atlas\web"
    Push-Location $webPath
    try {
        Invoke-Checked -File "npm" -Arguments @("ci") -Label "Install locked npm dependencies"
        Invoke-Checked -File "node" -Arguments @("stage-assets.mjs") -Label "Stage runtime assets"
        Invoke-Checked -File "node" -Arguments @("stage-assets.mjs", "--check") -Label "Verify staged runtime assets"
        Invoke-Checked -File "node" -Arguments @("qa/run-all.mjs") -Label "Run browser QA and inspection captures"
    }
    finally {
        Pop-Location
    }

    $state.status = "passed"
    $success = $true
    Write-Host "FRESH-CLONE SMOKE: PASS" -ForegroundColor Green
    Write-Host "Branch: $Branch"
    Write-Host "Commit: $($state.commit)"
    Write-Host "Node: $($state.node) | npm: $($state.npm)"
    Write-Host "Edge: $($state.edge)"
}
catch {
    $state.error = $_.Exception.Message
    Write-Host "FRESH-CLONE SMOKE: FAIL — $($state.error)" -ForegroundColor Red
    throw
}
finally {
    $state.steps = @($steps)
    if ($success -and -not $KeepClone) {
        if (Test-Path -LiteralPath $clonePath) {
            Remove-Item -LiteralPath $clonePath -Recurse -Force
        }
    }
    elseif (Test-Path -LiteralPath $clonePath) {
        $state.clonePath = $clonePath
        Write-Host "Clone retained for inspection: $clonePath"
    }

    $state.generatedAtUtc = [DateTime]::UtcNow.ToString("o")
    $state | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $reportPath -Encoding UTF8
    Write-Host "Result record: $reportPath"
}
