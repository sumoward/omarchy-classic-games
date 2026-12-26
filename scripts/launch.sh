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

terminal_command=(bash -c '
    repo_root=$1
    python_bin=$2
    shift 2
    PYTHONPATH="$repo_root/src" "$python_bin" -m omarchy_classic_games.launcher "$@"
    status=$?
    echo
    read -r -p "Press Enter to close… " _ || true
    exit "$status"
' -- "$REPO_ROOT" "$PYTHON_BIN" "$@")

for term in "${TERMINAL:-}" alacritty ghostty kitty foot wezterm konsole gnome-terminal xterm; do
    [ -n "$term" ] || continue
    if [ "${term##*/}" = "foot" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
        [ -z "${WAYLAND_DISPLAY+x}" ] && [ -S "${XDG_RUNTIME_DIR:-}/wayland-0" ] || continue
    fi
    if command -v "$term" >/dev/null 2>&1; then
        case "${term##*/}" in
            wezterm) exec "$term" start -- "${terminal_command[@]}" ;;
            gnome-terminal) exec "$term" -- "${terminal_command[@]}" ;;
            *) exec "$term" -e "${terminal_command[@]}" ;;
        esac
    fi
done

echo "omarchy-classic-games: no terminal emulator found; run:" >&2
echo "  PYTHONPATH=\"${REPO_ROOT}/src\" ${PYTHON_BIN} -m omarchy_classic_games.launcher" >&2
exit 1
