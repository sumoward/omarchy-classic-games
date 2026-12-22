# Changelog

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
