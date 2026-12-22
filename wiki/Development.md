# Development

Python 3.10+, standard library only.

## Layout

```text
src/omarchy_classic_games/
  __init__.py          version (0.2.0)
  launcher.py          interactive menu, fast sibling discovery, CLI, --selftest
  scores.py            offline local high-score store + NO_COLOR policy
  games/
    solitaire.py       KlondikeGame engine + terminal UI
    minesweeper.py     MinesweeperGame engine + curses & line-mode UI
    snake.py           SnakeEngine + curses arcade loop
    blocks.py          BlocksEngine (7-bag, wall kicks, ghost, hold) + curses UI
    game2048.py        Game2048 engine + curses & line-mode UI
tests/
  test_launcher.py     catalog, status, EOF handling, scores, demo/selftest
  test_games.py        unit tests for all 5 built-in game engines
scripts/launch.sh      executable Omarchy launcher (auto-opens terminal when no TTY)
BarWidget.qml          Omarchy bar launcher tile
manifest.json          Omarchy plugin manifest (io.github.sumoward.classic-games)
.github/workflows/ci.yml   tests + demo + selftest on Python 3.10–3.13
```

## Running checks

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m omarchy_classic_games.launcher --demo
PYTHONPATH=src python3 -m omarchy_classic_games.launcher --selftest
```
