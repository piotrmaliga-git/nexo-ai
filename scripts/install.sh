#!/usr/bin/env sh

set -u

fail() {
    printf '[ERROR] %s\n' "$1" >&2
    exit 1
}

step() {
    printf '\n==> %s\n' "$1"
}

has_python() {
    command -v python3 >/dev/null 2>&1 &&
        python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'
}

has_node() {
    command -v node >/dev/null 2>&1 && command -v npx >/dev/null 2>&1 &&
        node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 20 ? 1 : 0)'
}

install_dependencies() {
    if [ "$(uname -s)" = Darwin ]; then
        command -v brew >/dev/null 2>&1 || fail "Homebrew is required to install missing prerequisites on macOS: https://brew.sh/"
        command -v git >/dev/null 2>&1 || brew install git || fail "Git installation failed."
        has_node || brew install node@22 || fail "Node.js installation failed."
        has_python || brew install python@3.12 || fail "Python installation failed."
        PATH="$(brew --prefix node@22)/bin:$(brew --prefix python@3.12)/libexec/bin:$PATH"
        export PATH
    elif command -v apt-get >/dev/null 2>&1; then
        if [ "$(id -u)" -eq 0 ]; then
            apt-get update && apt-get install -y git nodejs npm python3 || fail "Prerequisite installation failed."
        else
            command -v sudo >/dev/null 2>&1 || fail "sudo is required to install missing prerequisites."
            sudo apt-get update && sudo apt-get install -y git nodejs npm python3 || fail "Prerequisite installation failed."
        fi
    else
        fail "Install Git, Node.js 20+ (with npx), and Python 3.10+ using your system package manager, then rerun this script."
    fi
}

step "Checking Git, Node.js, and Python..."
if ! command -v git >/dev/null 2>&1 || ! has_node || ! has_python; then
    install_dependencies
fi
command -v git >/dev/null 2>&1 || fail "Git is not available on PATH."
has_node || fail "Node.js 20+ and npx are required; your package manager did not provide them on PATH."
has_python || fail "Python 3.10+ is required; your package manager did not provide it on PATH."

step "Checking Copilot CLI..."
if ! command -v copilot >/dev/null 2>&1; then
    command -v curl >/dev/null 2>&1 || fail "curl is required to install Copilot CLI."
    command -v bash >/dev/null 2>&1 || fail "bash is required to install Copilot CLI."
    installer="$(mktemp)" || fail "Could not create a temporary installer file."
    trap 'rm -f "$installer"' EXIT HUP INT TERM
    curl -fsSL https://gh.io/copilot-install -o "$installer" || fail "Could not download the official Copilot CLI installer."
    bash "$installer" || fail "Copilot CLI installation failed."
    PATH="$HOME/.local/bin:$PATH"
    export PATH
    hash -r
fi
command -v copilot >/dev/null 2>&1 || fail "Copilot CLI is not on PATH after installation."
copilot --version || fail "Copilot CLI could not start."

step "Sign in to GitHub Copilot"
printf 'Press Enter to sign in, or enter s to keep your existing authentication: '
IFS= read -r answer || fail "Interactive input is required for sign-in."
if [ "$answer" != s ] && [ "$answer" != S ]; then
    copilot login || fail "Copilot sign-in failed."
else
    printf 'Using existing authentication; its validity has not been checked.\n'
fi

step "Registering the marketplace..."
marketplaces="$(copilot plugin marketplace list)" || fail "Could not list marketplaces."
if printf '%s\n' "$marketplaces" | grep -E '(^|[[:space:]])nexo-ai-marketplace \(GitHub: piotrmaliga-git/nexo-ai\)' >/dev/null; then
    printf 'Marketplace is already registered.\n'
elif printf '%s\n' "$marketplaces" | grep -E '(^|[[:space:]])nexo-ai-marketplace \(' >/dev/null; then
    fail "nexo-ai-marketplace is registered to a different source. Resolve the conflict before retrying."
else
    copilot plugin marketplace add piotrmaliga-git/nexo-ai || fail "Marketplace registration failed."
fi

for plugin in nexo-ai@nexo-ai-marketplace tokeneconomizer@nexo-ai-marketplace; do
    step "Installing $plugin..."
    installed="$(copilot plugin list)" || fail "Could not list installed plugins."
    line="$(printf '%s\n' "$installed" | grep -E "(^|[[:space:]])$plugin \\(" || true)"
    if [ -n "$line" ]; then
        if printf '%s\n' "$line" | grep -F '[disabled]' >/dev/null; then
            copilot plugin enable "$plugin" || fail "Could not enable $plugin."
        else
            printf '%s is already installed.\n' "$plugin"
        fi
    else
        copilot plugin install "$plugin" || fail "Could not install $plugin."
    fi
done

step "Verifying plugins..."
installed="$(copilot plugin list)" || fail "Could not verify plugins."
for plugin in nexo-ai@nexo-ai-marketplace tokeneconomizer@nexo-ai-marketplace; do
    line="$(printf '%s\n' "$installed" | grep -E "(^|[[:space:]])$plugin \\(" || true)"
    [ -n "$line" ] || fail "$plugin is missing from the installed plugin list."
    if printf '%s\n' "$line" | grep -F '[disabled]' >/dev/null; then
        fail "$plugin is disabled."
    fi
done

printf '\n[SUCCESS] Nexo AI and TokenEconomizer are installed and enabled.\n'
printf 'Start a new Copilot session. Ask for "caveman mode" to use the included skill.\n'
printf 'Browser MCP servers also need a compatible browser; GitHub MCP and hooks may require authentication or trust approval.\n'
