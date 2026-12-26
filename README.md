# Omarchy Classic Games

[![CI](https://github.com/sumoward/omarchy-classic-games/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/omarchy-classic-games/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Classic games that should exist on [Omarchy](https://omarchy.org/), built to a
high standard: terminal-first, offline, zero dependencies beyond the Python
3.10+ standard library.

Five timeless classics are **built right in** and ready to play immediately,
alongside instant discovery and launching for the standalone Omarchy game
repos (and optional `--gui` wrappers for Aisleriot and GNOME Mines).

```text
Omarchy Classic Games v0.2.0
================================================================
  1. Hangman                [install]   ASCII gallows, 9 categories, hints & 2P mode
  2. ASCII Roguelike        [install]   Line-of-sight dungeon hack, permadeath & MUD mode
  3. Away Team MUD          [install]   14-room sci-fi starship & planet text adventure
  4. Solitaire (Klondike)   [built-in]  Built-in terminal Klondike (or --gui Aisleriot)
  5. Minesweeper            [built-in]  Built-in terminal minefield (or --gui GNOME Mines)
  6. Snake                  [built-in]  Classic arcade terminal Snake with speed scaling
  7. Falling Blocks         [built-in]  7-bag tetrominoes, ghost piece, hold & levels
  8. 2048                   [built-in]  Sliding-tile puzzle with undo & best score
  s. High Scores   q. Quit
```

The three sibling games are installed separately. The launcher checks
`PATH`, executable launchers in `~/.local/bin` and the Omarchy plugin
directory (`~/.config/omarchy/plugins`), then adjacent source checkouts with
the expected entry point. The menu shows `[ready]` when it finds a game and
`[install]` otherwise. Use `omarchy-classic-games --list` for the same
status without opening the menu (`missing` instead of `[install]`).

## Games Included

| Game | Mode | Highlights |
| --- | --- | --- |
| **Solitaire (Klondike)** | Built-in terminal (`--gui` -> Aisleriot) | Coloured suits, undo, hints, auto-foundation, score |
| **Minesweeper** | Built-in terminal (`--gui` -> GNOME Mines) | Safe first click, flood-fill, flags, chord reveal, curses + line mode |
| **Snake** | Built-in terminal | Smooth curses arcade loop, speed scaling, high score |
| **Falling Blocks** | Built-in terminal | 7-bag pieces, wall kicks, ghost preview, hold, levels |
| **2048** | Built-in terminal | 4×4 sliding puzzle, undo, best score, curses + line mode |
| **Hangman** | Suite sibling (`omarchy-hangman`) | 9 categories, visual keyboard, 2-player mode, stats |
| **ASCII Roguelike** | Suite sibling (`omarchy-ascii-roguelike`) | Line-of-sight dungeon hack, Amulet quest, Hall of Fame |
| **Away Team MUD** | Suite sibling (`omarchy-away-team-mud`) | 14-room sci-fi text adventure, crew dialogue, saves |

## Install & Run

```bash
# Run directly from source
PYTHONPATH=src python3 -m omarchy_classic_games.launcher

# Or install the command in an isolated virtual environment (no sudo)
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
omarchy-classic-games                 # interactive menu
omarchy-classic-games solitaire       # jump straight into Klondike
omarchy-classic-games minesweeper     # jump straight into Minesweeper
omarchy-classic-games snake           # jump straight into Snake
omarchy-classic-games blocks          # jump straight into Falling Blocks
omarchy-classic-games 2048            # jump straight into 2048
omarchy-classic-games --scores        # view local high scores

# Optional GUI wrappers on Omarchy / Arch (capital S in -Syu)
sudo pacman -Syu aisleriot gnome-mines
omarchy-classic-games solitaire --gui
```

Aisleriot is installed as the `aisleriot` package and normally launched as `sol`.

## Accessibility

The built-in games are keyboard-first and do not rely on colour to play.
Set `NO_COLOR` or pass `--no-colour` (`--no-color`) to disable ANSI colour
in the launcher and built-in games; `TERM=dumb` also disables it.
Solitaire uses line input, and Minesweeper and 2048 have line-mode fallbacks.
Snake and Falling Blocks require curses and interactive input and output.
They reject `TERM=dumb` and, on non-Windows systems, an unset or empty `TERM`.
See [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Local scores

View best scores with `omarchy-classic-games --scores` or select **High Scores**
in the menu. Snake and Falling Blocks save positive scores when you quit an
active game as well as at game over. Scores are stored offline in
`${XDG_DATA_HOME}/omarchy-classic-games/scores.json` if `XDG_DATA_HOME` is non-empty,
or `~/.local/share/omarchy-classic-games/scores.json` otherwise.

## Development

```bash
bash -n scripts/launch.sh
python -m json.tool manifest.json
python -m py_compile src/omarchy_classic_games/*.py src/omarchy_classic_games/games/*.py tests/*.py
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m omarchy_classic_games.launcher --demo
PYTHONPATH=src python -m omarchy_classic_games.launcher --selftest
```

## Licence

MIT. See [LICENSE](LICENSE).


## Install and remove

```sh
omarchy plugin add https://github.com/sumoward/omarchy-classic-games.git --enable
omarchy plugin remove io.github.sumoward.classic-games
```
