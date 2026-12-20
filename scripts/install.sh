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
    command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1 &&
        command -v npx >/dev/null 2>&1 &&
        node -e 'const [major, minor] = process.versions.node.split(".").map(Number); process.exit(major > 22 || (major === 22 && minor >= 20) ? 0 : 1)'
}

use_brew_runtimes() {
    formulas="$(brew list --formula)" || fail "Could not list installed Homebrew formulae."
    for formula in $formulas; do
        case "$formula" in
            node|node@[0-9]*)
                if ! has_node; then
                    node_prefix="$(brew --prefix --installed "$formula")" || fail "Could not locate $formula."
                    if [ -x "$node_prefix/bin/node" ] && [ -x "$node_prefix/bin/npm" ] &&
                        [ -x "$node_prefix/bin/npx" ] &&
                        (PATH="$node_prefix/bin:$PATH"; hash -r; has_node); then
                        PATH="$node_prefix/bin:$PATH"
                        export PATH
                        hash -r
                    fi
                fi;;
            python|python@[0-9]*)
                if ! has_python; then
                    python_prefix="$(brew --prefix --installed "$formula")" || fail "Could not locate $formula."
                    for python_bin in "$python_prefix/libexec/bin" "$python_prefix/bin"; do
                        if [ -x "$python_bin/python3" ] &&
                            "$python_bin/python3" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
                            PATH="$python_bin:$PATH"
                            export PATH
                            hash -r
                            break
                        fi
                    done
                fi;;
        esac
    done
}

install_dependencies() {
    if [ "$(uname -s)" = Darwin ]; then
        command -v brew >/dev/null 2>&1 || fail "Homebrew is required to install missing prerequisites on macOS: https://brew.sh/"
        use_brew_runtimes
        command -v git >/dev/null 2>&1 || brew install git || fail "Git installation failed."
        if ! has_node; then
            if brew --prefix --installed node >/dev/null 2>&1; then
                brew upgrade node || fail "Node.js update failed."
            else
                brew install node || fail "Node.js installation failed."
            fi
        fi
        if ! has_python; then
            if brew --prefix --installed python >/dev/null 2>&1; then
                brew upgrade python || fail "Python update failed."
            else
                brew install python || fail "Python installation failed."
            fi
        fi
        use_brew_runtimes
    elif command -v apt-get >/dev/null 2>&1; then
        packages=""
        command -v git >/dev/null 2>&1 || packages="$packages git"
        has_node || packages="$packages nodejs npm"
        has_python || packages="$packages python3"
        [ -n "$packages" ] || return
        set -- $packages
        if [ "$(id -u)" -eq 0 ]; then
            apt-get update && apt-get install -y "$@" || fail "Prerequisite installation or update failed."
        else
            command -v sudo >/dev/null 2>&1 || fail "sudo is required to install missing prerequisites."
            sudo apt-get update && sudo apt-get install -y "$@" || fail "Prerequisite installation or update failed."
        fi
    else
        fail "Install Git, Node.js 22.20.0+ (with npm and npx), and Python 3.10+ using your system package manager, then rerun this script."
    fi
}

step "Checking Git, Node.js, and Python..."
if ! command -v git >/dev/null 2>&1 || ! has_node || ! has_python; then
    install_dependencies
fi
command -v git >/dev/null 2>&1 || fail "Git is not available on PATH."
has_node || fail "Node.js 22.20.0+, npm, and npx are required; install them on PATH and rerun this script."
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
copilot update || fail "Copilot CLI update check failed."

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
    step "Checking $plugin..."
    installed="$(copilot plugin list)" || fail "Could not list installed plugins."
    line="$(printf '%s\n' "$installed" | grep -E "(^|[[:space:]])$plugin \\(" || true)"
    if [ -n "$line" ]; then
        if printf '%s\n' "$line" | grep -F '[disabled]' >/dev/null; then
            copilot plugin enable "$plugin" || fail "Could not enable $plugin."
        fi
        printf 'Checking for updates to %s...\n' "$plugin"
        copilot plugin update "$plugin" || fail "Could not update $plugin."
    else
        printf 'Installing %s...\n' "$plugin"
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

ensure_cli() {
    step "Checking $1..."
    if command -v "$2" >/dev/null 2>&1; then
        printf '%s is already installed.\n' "$1"
        return
    fi
    printf 'Installing %s...\n' "$1"
    npm install --global "$3" || fail "Could not install $1."
    hash -r
    command -v "$2" >/dev/null 2>&1 || fail "$1 is not on PATH after installation. Add the npm global bin directory to PATH and rerun this script."
}

ensure_cli "Caveman" caveman '@caveman-ai/cli@latest'
ensure_cli "OpenSpec" openspec '@fission-ai/openspec@latest'

printf '\n[SUCCESS] Nexo AI and TokenEconomizer are installed and enabled.\n'
printf 'Start a new Copilot session. Ask for "caveman mode" to use the included skill.\n'
printf 'To route implementation requests to the Orchestrator, set up each project once: https://github.com/piotrmaliga-git/nexo-ai#implementation-workflow\n'
printf 'Browser MCP servers also need a compatible browser; GitHub MCP and hooks may require authentication or trust approval.\n'
