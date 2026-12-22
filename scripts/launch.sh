#!/usr/bin/env bash
# Launch Omarchy Classic Games suite in a terminal.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"

run_direct() {
    if command -v omarchy-classic-games >/dev/null 2>&1; then
        exec omarchy-classic-games "$@"
    fi
    export PYTHONPATH="${REPO_ROOT}/src${PYTHONPATH:+:${PYTHONPATH}}"
    exec "${PYTHON_BIN}" -m omarchy_classic_games.launcher "$@"
}

if [ -t 0 ] && [ -t 1 ]; then
    run_direct "$@"
fi

for arg in "$@"; do
    case "$arg" in
        --demo|--selftest|--list|--scores|--help|--version)
            run_direct "$@"
            ;;
    esac
done

quoted_args=""
if [ $# -gt 0 ]; then
    printf -v quoted_args '%q ' "$@"
fi
cmd="PYTHONPATH='${REPO_ROOT}/src' '${PYTHON_BIN}' -m omarchy_classic_games.launcher ${quoted_args}; echo; read -r -p 'Press Enter to close…' _"

for term in "${TERMINAL:-}" alacritty ghostty kitty foot wezterm konsole gnome-terminal xterm; do
    [ -n "$term" ] || continue
    if command -v "$term" >/dev/null 2>&1; then
        case "$term" in
            gnome-terminal) exec "$term" -- bash -c "$cmd" ;;
            *) exec "$term" -e bash -c "$cmd" ;;
        esac
    fi
done

echo "omarchy-classic-games: no terminal emulator found; run:" >&2
echo "  PYTHONPATH=\"${REPO_ROOT}/src\" ${PYTHON_BIN} -m omarchy_classic_games.launcher" >&2
exit 1
