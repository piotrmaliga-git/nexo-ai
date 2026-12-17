$ErrorActionPreference = "Stop"

function Fail([string]$Message) {
    [Console]::Error.WriteLine("[ERROR] $Message")
    exit 1
}

function Refresh-Path {
    $env:Path = @(
        $env:Path
        [Environment]::GetEnvironmentVariable("Path", "Machine")
        [Environment]::GetEnvironmentVariable("Path", "User")
    ) -join ";"
}

function Has-Node {
    if (-not (Get-Command node -ErrorAction SilentlyContinue) -or
        -not (Get-Command npx -ErrorAction SilentlyContinue)) { return $false }
    & node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 20 ? 1 : 0)'
    return $LASTEXITCODE -eq 0
}

function Has-Python {
    if (Get-Command python -ErrorAction SilentlyContinue) {
        & python -c 'import sys; sys.exit(sys.version_info < (3, 10))'
        if ($LASTEXITCODE -eq 0) { return $true }
    }
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'
        if ($LASTEXITCODE -eq 0) { return $true }
    }
    return $false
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

Write-Host "==> Checking Git, Node.js, and Python..."
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Install-Package "Git.Git" }
if (-not (Has-Node)) { Install-Package "OpenJS.NodeJS.LTS" }
if (-not (Has-Python)) { Install-Package "Python.Python.3.12" }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Fail "Git is not available on PATH." }
if (-not (Has-Node)) { Fail "Node.js 20+ and npx are required on PATH." }
if (-not (Has-Python)) { Fail "Python 3.10+ is required on PATH." }

Write-Host "==> Checking Copilot CLI..."
if (-not (Get-Command copilot -ErrorAction SilentlyContinue)) { Install-Package "GitHub.Copilot" }
if (-not (Get-Command copilot -ErrorAction SilentlyContinue)) { Fail "Copilot CLI is not available on PATH after installation." }
& copilot --version
if ($LASTEXITCODE -ne 0) { Fail "Copilot CLI could not start." }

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
    Write-Host "==> Installing $plugin..."
    $installed = @(& copilot plugin list)
    if ($LASTEXITCODE -ne 0) { Fail "Could not list installed plugins." }
    $line = $installed | Where-Object { $_ -match "(?:^|\s)$([regex]::Escape($plugin)) \(" }
    if ($line) {
        if ($line.Contains("[disabled]")) {
            & copilot plugin enable $plugin
            if ($LASTEXITCODE -ne 0) { Fail "Could not enable $plugin." }
        } else {
            Write-Host "$plugin is already installed."
        }
    } else {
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

Write-Host "[SUCCESS] Nexo AI and TokenEconomizer are installed and enabled."
Write-Host 'Start a new Copilot session. Ask for "caveman mode" to use the included skill.'
Write-Host "Browser MCP servers also need a compatible browser; GitHub MCP and hooks may require authentication or trust approval."
