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
node() { return 0; }
npx() { return 0; }
python3() { return 0; }
copilot() {
    case "$*" in
        --version) echo "mock copilot";;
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
function global:node { $global:LASTEXITCODE = 0 }
function global:npx { $global:LASTEXITCODE = 0 }
function global:python { $global:LASTEXITCODE = 0 }
function global:Read-Host { return $(if ($env:SCENARIO -eq "login-failure") { "" } else { "s" }) }
function global:copilot {
    $argsText = $args -join " "
    $global:LASTEXITCODE = 0
    switch -Wildcard ($argsText) {
        "--version" { "mock copilot" }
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
            command = [executable, "-NoProfile", "-File", str(driver)]
        answer = "\n" if scenario == "login-failure" else "s\n"
        return subprocess.run(command, input=answer, capture_output=True, text=True, env=env)

    def test_success_and_repeat(self):
        for kind in ("shell", "powershell"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as state:
                for _ in range(2):
                    result = self.run_installer(kind, "success", state)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn("[SUCCESS]", result.stdout)
                self.assertTrue((Path(state) / "nexo-ai").exists())
                self.assertTrue((Path(state) / "tokeneconomizer").exists())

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


if __name__ == "__main__":
    unittest.main()
