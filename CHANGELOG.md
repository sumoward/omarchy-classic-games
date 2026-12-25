# Changelog

## Unreleased

### Fixed

- Pass paths and arguments directly to the terminal launcher and use
  `wezterm start --` for WezTerm. Non-interactive flags still run without
  opening a terminal.
- Verify sibling game launchers are executable and source checkouts have
  their expected entry points. Report external launch failures without
  crashing the menu.
- Snake and Falling Blocks report when a curses terminal is unavailable and
  can run when the terminal does not support hiding the cursor. On native
  Windows, `TERM` does not need to be set.
- Keep valid scores when other entries are invalid. Write score updates
  atomically while preserving score-file symlinks and existing file modes.
- Restore the win state and tile randomness when undoing a move in 2048.
- Prevent rapid turns from reversing Snake into its own body.
- Keep Solitaire tableau columns aligned with ANSI colour enabled.
- Reject non-ASCII digits in menu selections, Solitaire moves, and
  Minesweeper line-mode coordinates. Reject invalid Solitaire move counts.

### Tests

- Check shell syntax and the plugin manifest in CI, and cover terminal
  dispatch, score storage, launch errors, and gameplay regressions in tests.

## 0.2.0 - 2026-12-22

### Fixed

- Removed slow unbounded `parents[3].rglob()` filesystem crawl in `find()` and
  replaced it with instant `PATH`, `~/.local/bin`, Omarchy plugin directory,
  and sibling checkout lookup.
- Fixed `BarWidget.qml` and `scripts/launch.sh` so clicking the bar widget
  properly opens a terminal emulator instead of failing with no TTY.
- Fixed interactive menu crashing on `EOFError` / `KeyboardInterrupt` and made
  the menu loop cleanly after returning from a game.
- Added missing `.github/workflows/ci.yml` referenced by the README badge.

### Added

- Built-in, zero-dependency classic terminal games right inside the suite:
  - **Klondike Solitaire** (undo, hints, auto-foundation, scoring)
  - **Minesweeper** (safe first click, chording, curses + line-mode fallback)
  - **Snake** (curses arcade loop, speed scaling)
  - **Falling Blocks** (7-bag tetrominoes, wall kicks, ghost piece, hold, levels)
  - **2048** (undo, best score, curses + line-mode fallback)
- Local offline high-score store (`~/.local/share/omarchy-classic-games/scores.json`, `--scores`).
- `--selftest` headless engine verification and expanded unit test suite.
- Kept optional `--gui` wrappers for Aisleriot (`aisleriot`) and GNOME Mines (`gnome-mines`).

## 0.1.0 - 2026-12-22
- Suite launcher with Hangman, ASCII Roguelike, Away Team MUD, Solitaire (Aisleriot) and Minesweeper (GNOME Mines) wrappers.
