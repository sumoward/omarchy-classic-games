# Development

Python 3.10+, standard library only.

## Layout

```text
src/omarchy_classic_games/
  __init__.py          version (0.2.0)
  launcher.py          interactive menu, fast sibling discovery, CLI, --selftest
  scores.py            offline local high-score store + NO_COLOR policy
  games/
    _terminal.py       shared curses terminal checks for Snake and Falling Blocks
    solitaire.py       KlondikeGame engine + terminal UI
    minesweeper.py     MinesweeperGame engine + curses & line-mode UI
    snake.py           SnakeEngine + curses arcade loop
    blocks.py          BlocksEngine (7-bag, wall kicks, ghost, hold) + curses UI
    game2048.py        Game2048 engine + curses & line-mode UI
tests/
  test_arcade_terminal.py  curses terminal requirements and error handling
  test_launcher.py     catalog, status, EOF handling, scores, demo/selftest
  test_games.py        unit tests for all 5 built-in game engines
  test_launch_script.py    shell launcher and terminal dispatch
  test_scores.py       local score validation and writes
scripts/launch.sh      Omarchy launcher (runs headless commands directly)
BarWidget.qml          Omarchy bar launcher tile
manifest.json          Omarchy plugin manifest (io.github.sumoward.classic-games)
.github/workflows/ci.yml   syntax, manifest, tests, demo and selftest on Python 3.10–3.13
```

The shell launcher runs directly when stdin and stdout are terminals, or
when passed `--demo`, `--selftest`, `--list`, `--scores`, `--help`, or
`--version`. Otherwise it tries the executable named by `TERMINAL` first,
then Alacritty, Ghostty, Kitty, Foot, WezTerm, Konsole, GNOME Terminal, and
xterm in that order. Foot requires a non-empty `WAYLAND_DISPLAY`, or an unset
`WAYLAND_DISPLAY` with a default `wayland-0` socket in `XDG_RUNTIME_DIR`.

## Running checks

Run these from the repository root:

```bash
bash -n scripts/launch.sh
python3 -m json.tool manifest.json
python3 -m py_compile src/omarchy_classic_games/*.py src/omarchy_classic_games/games/*.py tests/*.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m omarchy_classic_games.launcher --demo
PYTHONPATH=src python3 -m omarchy_classic_games.launcher --selftest
```
