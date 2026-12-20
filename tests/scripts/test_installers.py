"""Exercise installers without changing the user's machine or Copilot state."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

SHELL_DRIVER = r'''
if command -v cygpath >/dev/null 2>&1; then
    INSTALLER="$(cygpath -u "$INSTALLER")"
    MOCK_STATE="$(cygpath -u "$MOCK_STATE")"
fi
git() { return 0; }
node() {
    case "$SCENARIO" in
        mac-*)
            case ":$PATH:" in *":$MOCK_STATE/node/bin:"*) ;; *) return 1;; esac
            [ -f "$MOCK_STATE/node-ready" ];;
        *) return 0;;
    esac
}
npx() { return 0; }
command() {
    case "$*" in
        "-v caveman") [ -f "$MOCK_STATE/caveman" ];;
        "-v openspec") [ -f "$MOCK_STATE/openspec" ];;
        *) builtin command "$@";;
    esac
}
npm() {
    case "$*" in
        "install --global @caveman-ai/cli@latest") tool=caveman;;
        "install --global @fission-ai/openspec@latest") tool=openspec;;
        *) echo "Unexpected npm command: $*" >&2; return 1;;
    esac
    [ ! -f "$MOCK_STATE/$tool" ] || return 1
    [ "$tool:$SCENARIO" != openspec:cli-install-failure ] || return 1
    [ "$tool:$SCENARIO" != openspec:cli-not-on-path ] || return 0
    : > "$MOCK_STATE/$tool"
}
python3() {
    case "$SCENARIO" in
        mac-*)
            case ":$PATH:" in *":$MOCK_STATE/python/libexec/bin:"*) ;; *) return 1;; esac
            [ -f "$MOCK_STATE/python-ready" ];;
        *) return 0;;
    esac
}
case "$SCENARIO" in
    mac-*)
        uname() { echo Darwin; }
        make_node() {
            mkdir -p "$MOCK_STATE/node/bin"
            printf '#!/bin/sh\nexit %s\n' "$1" > "$MOCK_STATE/node/bin/node"
            printf '#!/bin/sh\nexit 0\n' > "$MOCK_STATE/node/bin/npm"
            printf '#!/bin/sh\nexit 0\n' > "$MOCK_STATE/node/bin/npx"
            chmod +x "$MOCK_STATE/node/bin/node" "$MOCK_STATE/node/bin/npm" "$MOCK_STATE/node/bin/npx"
            : > "$MOCK_STATE/node-installed"
            [ "$1" != 0 ] || : > "$MOCK_STATE/node-ready"
        }
        make_python() {
            mkdir -p "$MOCK_STATE/python/libexec/bin"
            printf '#!/bin/sh\nexit 0\n' > "$MOCK_STATE/python/libexec/bin/python3"
            chmod +x "$MOCK_STATE/python/libexec/bin/python3"
            : > "$MOCK_STATE/python-installed"
            : > "$MOCK_STATE/python-ready"
        }
        case "$SCENARIO" in
            mac-existing) make_node 0; make_python;;
            mac-outdated|mac-upgrade-failure) make_node 1; make_python;;
        esac
        brew() {
            case "$*" in
                "list --formula")
                    [ ! -f "$MOCK_STATE/node-installed" ] || echo node
                    [ ! -f "$MOCK_STATE/python-installed" ] || echo python@9.7
                    return 0;;
                "--prefix --installed node")
                    [ -f "$MOCK_STATE/node-installed" ] || return 1
                    echo "$MOCK_STATE/node";;
                "--prefix --installed python@9.7"|"--prefix --installed python")
                    [ -f "$MOCK_STATE/python-installed" ] || return 1
                    echo "$MOCK_STATE/python";;
                "install node") : > "$MOCK_STATE/node-install"; make_node 0;;
                "install python") : > "$MOCK_STATE/python-install"; make_python;;
                "upgrade node")
                    : > "$MOCK_STATE/node-upgrade"
                    [ "$SCENARIO" != mac-upgrade-failure ] || return 1
                    make_node 0;;
                *) echo "Unexpected brew command: $*" >&2; return 1;;
            esac
        };;
esac
copilot() {
    case "$*" in
        --version) echo "mock copilot";;
        update) : > "$MOCK_STATE/copilot-updated";;
        login) [ "$SCENARIO" != login-failure ];;
        "plugin marketplace list")
            if [ "$SCENARIO" = conflict ]; then
                echo "  * nexo-ai-marketplace (GitHub: someone/else)"
            elif [ -f "$MOCK_STATE/marketplace" ]; then
                echo "  * nexo-ai-marketplace (GitHub: piotrmaliga-git/nexo-ai)"
            fi;;
        "plugin marketplace add "*)
            [ "$SCENARIO" != add-failure ] || return 1
            : > "$MOCK_STATE/marketplace";;
        "plugin list")
            for name in nexo-ai tokeneconomizer; do
                if [ -f "$MOCK_STATE/$name" ]; then
                    if [ "$SCENARIO" = missing ] && [ "$name" = tokeneconomizer ]; then
                        continue
                    fi
                    if [ -f "$MOCK_STATE/$name.disabled" ]; then
                        echo "  * $name@nexo-ai-marketplace (v1.0.0) [disabled]"
                    else
                        echo "  * $name@nexo-ai-marketplace (v1.0.0)"
                    fi
                fi
            done;;
        "plugin install "*)
            [ "$SCENARIO" != install-failure ] || return 1
            name="${3%@*}"
            : > "$MOCK_STATE/$name";;
        "plugin update "*)
            name="${3%@*}"
            : > "$MOCK_STATE/updated-$name";;
        "plugin enable "*)
            name="${3%@*}"
            rm "$MOCK_STATE/$name.disabled";;
        *) echo "Unexpected command: $*" >&2; return 1;;
    esac
}
. "$INSTALLER"
'''

POWERSHELL_DRIVER = r'''
function global:git { $global:LASTEXITCODE = 0 }
function global:node {
    $global:LASTEXITCODE = 0
    if ($env:SCENARIO -eq "old-node" -and -not (Test-Path "$env:MOCK_STATE\node-updated")) {
        "v22.19.0"
    } else { "v22.20.0" }
}
function global:npx { $global:LASTEXITCODE = 0 }
function global:Get-Command {
    if ($args[0] -in @("caveman", "openspec")) {
        if (Test-Path "$env:MOCK_STATE\$($args[0])") { $args[0] }
    } else {
        Microsoft.PowerShell.Core\Get-Command @args
    }
}
function global:npm {
    $global:LASTEXITCODE = 0
    $tool = switch ($args -join " ") {
        "install --global @caveman-ai/cli@latest" { "caveman" }
        "install --global @fission-ai/openspec@latest" { "openspec" }
        default { $global:LASTEXITCODE = 1; return }
    }
    if ((Test-Path "$env:MOCK_STATE\$tool") -or "$($tool):$env:SCENARIO" -eq "openspec:cli-install-failure") {
        $global:LASTEXITCODE = 1
    } elseif ("$($tool):$env:SCENARIO" -ne "openspec:cli-not-on-path") {
        New-Item -ItemType File -Path "$env:MOCK_STATE\$tool" | Out-Null
    }
}
function global:python {
    $global:LASTEXITCODE = 0
    if ($env:SCENARIO -eq "missing-python" -and -not (Test-Path "$env:MOCK_STATE\python-updated")) {
        $global:LASTEXITCODE = 1
    } elseif ($env:SCENARIO -in @("python-search-failure", "python-search-stale")) {
        "3 9"
    } elseif ($env:SCENARIO -eq "old-python" -and -not (Test-Path "$env:MOCK_STATE\python-updated")) {
        "3 9"
    } else { "3 12" }
}
function global:py {
    $global:LASTEXITCODE = 0
    if ($env:SCENARIO -eq "missing-python" -and -not (Test-Path "$env:MOCK_STATE\python-updated")) {
        $global:LASTEXITCODE = 1
    } elseif ($env:SCENARIO -in @("python-search-failure", "python-search-stale")) {
        "3 9"
    } elseif ($env:SCENARIO -eq "old-python" -and -not (Test-Path "$env:MOCK_STATE\python-updated")) {
        "3 9"
    } else { "3 12" }
}
function global:winget {
    $argsText = $args -join " "
    $global:LASTEXITCODE = 0
    if ($argsText -like "search *Python.Python.3*") {
        if ($env:SCENARIO -eq "python-search-failure") {
            $global:LASTEXITCODE = 1
        } else {
            if ($env:SCENARIO -eq "python-search-stale") {
                "Failed in attempting to update the source: winget"
            }
            "Python 3.9  Python.Python.3.9  3.9.21"
            "Python 3.15 Python.Python.3.15 3.15.0rc1"
            "Python 3.14 Python.Python.3.14 3.14.2"
            "Python 3.13 Python.Python.3.13 3.13.9"
        }
    } elseif ($argsText -like "install *OpenJS.NodeJS*") {
        New-Item -ItemType File -Path "$env:MOCK_STATE\node-updated" -Force | Out-Null
    } elseif ($argsText -like "install *Python.Python.3.14*") {
        New-Item -ItemType File -Path "$env:MOCK_STATE\python-updated" -Force | Out-Null
    } else {
        $global:LASTEXITCODE = 1
        "Unexpected package command: $argsText"
    }
}
function global:Read-Host { return $(if ($env:SCENARIO -eq "login-failure") { "" } else { "s" }) }
function global:copilot {
    $argsText = $args -join " "
    $global:LASTEXITCODE = 0
    switch -Wildcard ($argsText) {
        "--version" { "mock copilot" }
        "update" { New-Item -ItemType File -Path "$env:MOCK_STATE\copilot-updated" -Force | Out-Null }
        "login" { if ($env:SCENARIO -eq "login-failure") { $global:LASTEXITCODE = 1 } }
        "plugin marketplace list" {
            if ($env:SCENARIO -eq "conflict") {
                "  * nexo-ai-marketplace (GitHub: someone/else)"
            } elseif (Test-Path "$env:MOCK_STATE\marketplace") {
                "  * nexo-ai-marketplace (GitHub: piotrmaliga-git/nexo-ai)"
            }
        }
        "plugin marketplace add *" {
            if ($env:SCENARIO -eq "add-failure") { $global:LASTEXITCODE = 1 }
            else { New-Item -ItemType File -Path "$env:MOCK_STATE\marketplace" -Force | Out-Null }
        }
        "plugin list" {
            foreach ($name in @("nexo-ai", "tokeneconomizer")) {
                if ($env:SCENARIO -eq "missing" -and $name -eq "tokeneconomizer") { continue }
                if (Test-Path "$env:MOCK_STATE\$name") {
                    if (Test-Path "$env:MOCK_STATE\$name.disabled") {
                        "  * $name@nexo-ai-marketplace (v1.0.0) [disabled]"
                    } else { "  * $name@nexo-ai-marketplace (v1.0.0)" }
                }
            }
        }
        "plugin install *" {
            if ($env:SCENARIO -eq "install-failure") { $global:LASTEXITCODE = 1 }
            else {
                $name = $args[2].Split("@")[0]
                New-Item -ItemType File -Path "$env:MOCK_STATE\$name" -Force | Out-Null
            }
        }
        "plugin update *" {
            $name = $args[2].Split("@")[0]
            New-Item -ItemType File -Path "$env:MOCK_STATE\updated-$name" -Force | Out-Null
        }
        "plugin enable *" {
            $name = $args[2].Split("@")[0]
            Remove-Item "$env:MOCK_STATE\$name.disabled"
        }
        default { $global:LASTEXITCODE = 1; "Unexpected command: $argsText" }
    }
}
& $env:INSTALLER
exit $LASTEXITCODE
'''


class InstallerTests(unittest.TestCase):
    def run_installer(self, kind, scenario, state):
        executable = shutil.which("bash" if kind == "shell" else "pwsh")
        if not executable and kind == "powershell":
            executable = shutil.which("powershell")
        if not executable:
            self.skipTest(f"{kind} is not available")
        env = os.environ.copy()
        env.update(
            INSTALLER=str(ROOT / "scripts" / ("install.sh" if kind == "shell" else "install.ps1")),
            MOCK_STATE=state,
            SCENARIO=scenario,
        )
        if kind == "shell":
            command = [executable, "-c", SHELL_DRIVER]
        else:
            driver = Path(state) / "driver.ps1"
            driver.write_text(POWERSHELL_DRIVER, encoding="utf-8")
            command = [executable, "-NoProfile"]
            if Path(executable).stem.lower() == "powershell":
                command.extend(("-ExecutionPolicy", "Bypass"))
            command.extend(("-File", str(driver)))
        answer = "\n" if scenario == "login-failure" else "s\n"
        return subprocess.run(command, input=answer, capture_output=True, text=True, env=env)

    def test_success_and_repeat(self):
        for kind in ("shell", "powershell"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as state:
                for attempt in range(2):
                    result = self.run_installer(kind, "success", state)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn("[SUCCESS]", result.stdout)
                    for tool in ("Caveman", "OpenSpec"):
                        message = f"Installing {tool}" if attempt == 0 else f"{tool} is already installed"
                        self.assertIn(message, result.stdout)
                self.assertTrue((Path(state) / "nexo-ai").exists())
                self.assertTrue((Path(state) / "tokeneconomizer").exists())
                self.assertTrue((Path(state) / "copilot-updated").exists())
                self.assertTrue((Path(state) / "updated-nexo-ai").exists())
                self.assertTrue((Path(state) / "updated-tokeneconomizer").exists())

    def test_cli_installation_failure_stops_without_success(self):
        for kind in ("shell", "powershell"):
            for scenario, error in (
                ("cli-install-failure", "Could not install OpenSpec."),
                ("cli-not-on-path", "OpenSpec is not on PATH after installation."),
            ):
                with self.subTest(kind=kind, scenario=scenario), tempfile.TemporaryDirectory() as state:
                    result = self.run_installer(kind, scenario, state)
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn(error, result.stderr)
                    self.assertNotIn("[SUCCESS]", result.stdout)

    def test_failures_stop_without_success(self):
        for kind in ("shell", "powershell"):
            for scenario in ("login-failure", "conflict", "add-failure", "install-failure", "missing"):
                with self.subTest(kind=kind, scenario=scenario), tempfile.TemporaryDirectory() as state:
                    result = self.run_installer(kind, scenario, state)
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn("[ERROR]", result.stderr)
                    self.assertNotIn("[SUCCESS]", result.stdout)

    def test_existing_disabled_plugin_is_enabled(self):
        for kind in ("shell", "powershell"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as state:
                (Path(state) / "nexo-ai").touch()
                (Path(state) / "nexo-ai.disabled").touch()
                result = self.run_installer(kind, "success", state)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertFalse((Path(state) / "nexo-ai.disabled").exists())

    def test_outdated_windows_prerequisites_are_upgraded(self):
        for scenario, marker in (
            ("old-node", "node-updated"),
            ("old-python", "python-updated"),
            ("missing-python", "python-updated"),
        ):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as state:
                result = self.run_installer("powershell", scenario, state)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue((Path(state) / marker).exists())
                self.assertIn("==> Installing", result.stdout)

    def test_windows_python_discovery_failure_stops_installation(self):
        for scenario, error in (
            ("python-search-failure", "Could not find Python releases"),
            ("python-search-stale", "could not refresh its source"),
        ):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as state:
                result = self.run_installer("powershell", scenario, state)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(error, result.stderr)
                self.assertNotIn("[SUCCESS]", result.stdout)

    def test_macos_homebrew_runtimes(self):
        for scenario, expected in (
            ("mac-existing", ()),
            ("mac-missing", ("node-install", "python-install")),
            ("mac-outdated", ("node-upgrade",)),
        ):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as state:
                result = self.run_installer("shell", scenario, state)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                for marker in ("node-install", "python-install", "node-upgrade"):
                    self.assertEqual((Path(state) / marker).exists(), marker in expected)

    def test_macos_homebrew_failure_stops_installation(self):
        with tempfile.TemporaryDirectory() as state:
            result = self.run_installer("shell", "mac-upgrade-failure", state)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Node.js update failed.", result.stderr)
            self.assertNotIn("[SUCCESS]", result.stdout)


if __name__ == "__main__":
    unittest.main()
