$ErrorActionPreference = "Stop"

function Fail([string]$Message) {
    [Console]::Error.WriteLine("[ERROR] $Message")
    exit 1
}

function Refresh-Path {
    $pathEntries = @(
        [Environment]::GetEnvironmentVariable("Path", "User")
        [Environment]::GetEnvironmentVariable("Path", "Machine")
        $env:Path
    ) | Where-Object { $_ } | Select-Object -Unique
    $env:Path = $pathEntries -join ";"
}

function Test-NodeRuntime {
    $ErrorActionPreference = "Continue"
    foreach ($command in @("node", "npm", "npx")) {
        if (-not (Get-Command $command -ErrorAction SilentlyContinue)) { return $false }
    }
    $version = (& node --version 2>$null | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or $version -notmatch '^v?(\d+\.\d+\.\d+)$') { return $false }
    return [Version]$Matches[1] -ge [Version]"22.20.0"
}

function Get-PythonVersion {
    $ErrorActionPreference = "Continue"
    $versionCommand = 'import sys; print(sys.version_info.major, sys.version_info.minor)'
    $versions = @()
    if (Get-Command python -ErrorAction SilentlyContinue) {
        $version = (& python -c $versionCommand 2>$null | Out-String).Trim()
        if ($LASTEXITCODE -eq 0 -and $version -match '^(\d+)\s+(\d+)$') {
            $versions += [Version]"$($Matches[1]).$($Matches[2])"
        }
    }
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $version = (& py -3 -c $versionCommand 2>$null | Out-String).Trim()
        if ($LASTEXITCODE -eq 0 -and $version -match '^(\d+)\s+(\d+)$') {
            $versions += [Version]"$($Matches[1]).$($Matches[2])"
        }
    }
    if ($versions.Count -eq 0) { return $null }
    return $versions | Sort-Object -Descending | Select-Object -First 1
}

function Install-Package([string]$Id) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Fail "WinGet is required to install $Id. Install it and rerun this script."
    }
    Write-Host "==> Installing $Id..."
    & winget install --id $Id --exact --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { Fail "Installation of $Id failed." }
    Refresh-Path
}

function Get-LatestPythonPackage {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Fail "WinGet is required to find the latest Python release."
    }
    $results = @(& winget search --id "Python.Python.3" --source winget --accept-source-agreements --disable-interactivity)
    if ($LASTEXITCODE -ne 0) { Fail "Could not find Python releases in WinGet." }
    if (($results | Out-String) -match 'Failed in attempting to update the source') {
        Fail "WinGet could not refresh its source; cannot determine the latest Python release."
    }
    $packages = foreach ($line in $results) {
        if ($line -match '^\s*Python\s+3\.\d+\s+(Python\.Python\.3\.\d+)\s+(\d+\.\d+\.\d+)\s*$') {
            [PSCustomObject]@{ Id = $Matches[1]; Version = [Version]$Matches[2] }
        }
    }
    $latest = $packages | Sort-Object Version -Descending | Select-Object -First 1
    if (-not $latest) { Fail "WinGet did not return any stable Python releases." }
    return $latest.Id
}

function Ensure-Cli([string]$Name, [string]$Command, [string]$Package) {
    Write-Host "==> Checking $Name..."
    if (Get-Command $Command -ErrorAction SilentlyContinue) {
        Write-Host "$Name is already installed."
        return
    }
    Write-Host "Installing $Name..."
    & npm install --global $Package
    if ($LASTEXITCODE -ne 0) { Fail "Could not install $Name." }
    Refresh-Path
    if (-not (Get-Command $Command -ErrorAction SilentlyContinue)) {
        Fail "$Name is not on PATH after installation. Add the npm global bin directory to PATH and rerun this script."
    }
}

Refresh-Path
Write-Host "==> Checking Git, Node.js, and Python..."
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Install-Package "Git.Git" }
if (-not (Test-NodeRuntime)) { Install-Package "OpenJS.NodeJS" }
$pythonVersion = Get-PythonVersion
if ($null -eq $pythonVersion -or $pythonVersion -lt [Version]"3.10") {
    Install-Package (Get-LatestPythonPackage)
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Fail "Git is not available on PATH." }
if (-not (Test-NodeRuntime)) {
    Fail "Node.js 22.20.0+, npm, and npx are required; install them on PATH and rerun this script."
}
$pythonVersion = Get-PythonVersion
if ($null -eq $pythonVersion -or $pythonVersion -lt [Version]"3.10") {
    Fail "Python 3.10+ is required on PATH."
}

Write-Host "==> Checking Copilot CLI..."
if (-not (Get-Command copilot -ErrorAction SilentlyContinue)) { Install-Package "GitHub.Copilot" }
if (-not (Get-Command copilot -ErrorAction SilentlyContinue)) { Fail "Copilot CLI is not available on PATH after installation." }
& copilot --version
if ($LASTEXITCODE -ne 0) { Fail "Copilot CLI could not start." }
& copilot update
if ($LASTEXITCODE -ne 0) { Fail "Copilot CLI update check failed." }

Write-Host "==> Sign in to GitHub Copilot"
$answer = Read-Host "Press Enter to sign in, or enter s to keep your existing authentication"
if ($answer -ne "s") {
    & copilot login
    if ($LASTEXITCODE -ne 0) { Fail "Copilot sign-in failed." }
} else {
    Write-Host "Using existing authentication; its validity has not been checked."
}

Write-Host "==> Registering the marketplace..."
$marketplaces = (& copilot plugin marketplace list | Out-String)
if ($LASTEXITCODE -ne 0) { Fail "Could not list marketplaces." }
if ($marketplaces -match '(?m)(?:^|\s)nexo-ai-marketplace \(GitHub: piotrmaliga-git/nexo-ai\)') {
    Write-Host "Marketplace is already registered."
} elseif ($marketplaces -match '(?m)(?:^|\s)nexo-ai-marketplace \(') {
    Fail "nexo-ai-marketplace is registered to a different source. Resolve the conflict before retrying."
} else {
    & copilot plugin marketplace add piotrmaliga-git/nexo-ai
    if ($LASTEXITCODE -ne 0) { Fail "Marketplace registration failed." }
}

$plugins = @("nexo-ai@nexo-ai-marketplace", "tokeneconomizer@nexo-ai-marketplace")
foreach ($plugin in $plugins) {
    Write-Host "==> Checking $plugin..."
    $installed = @(& copilot plugin list)
    if ($LASTEXITCODE -ne 0) { Fail "Could not list installed plugins." }
    $line = $installed | Where-Object { $_ -match "(?:^|\s)$([regex]::Escape($plugin)) \(" }
    if ($line) {
        if ($line.Contains("[disabled]")) {
            & copilot plugin enable $plugin
            if ($LASTEXITCODE -ne 0) { Fail "Could not enable $plugin." }
        }
        Write-Host "Checking for updates to $plugin..."
        & copilot plugin update $plugin
        if ($LASTEXITCODE -ne 0) { Fail "Could not update $plugin." }
    } else {
        Write-Host "Installing $plugin..."
        & copilot plugin install $plugin
        if ($LASTEXITCODE -ne 0) { Fail "Could not install $plugin." }
    }
}

Write-Host "==> Verifying plugins..."
$installed = @(& copilot plugin list)
if ($LASTEXITCODE -ne 0) { Fail "Could not verify plugins." }
foreach ($plugin in $plugins) {
    $line = $installed | Where-Object { $_ -match "(?:^|\s)$([regex]::Escape($plugin)) \(" }
    if (-not $line) { Fail "$plugin is missing from the installed plugin list." }
    if ($line.Contains("[disabled]")) { Fail "$plugin is disabled." }
}

Ensure-Cli "Caveman" "caveman" "@caveman-ai/cli@latest"
Ensure-Cli "OpenSpec" "openspec" "@fission-ai/openspec@latest"

Write-Host "[SUCCESS] Nexo AI and TokenEconomizer are installed and enabled."
Write-Host 'Start a new Copilot session. Ask for "caveman mode" to use the included skill.'
Write-Host "To route implementation requests to the Orchestrator, set up each project once: https://github.com/piotrmaliga-git/nexo-ai#implementation-workflow"
Write-Host "Browser MCP servers also need a compatible browser; GitHub MCP and hooks may require authentication or trust approval."
