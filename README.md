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
  1. Hangman                [ready]     ASCII gallows, 9 categories, hints & 2P mode
  2. ASCII Roguelike        [ready]     Line-of-sight dungeon hack, permadeath & MUD mode
  3. Away Team MUD          [ready]     14-room sci-fi starship & planet text adventure
  4. Solitaire (Klondike)   [built-in]  Built-in terminal Klondike (or --gui Aisleriot)
  5. Minesweeper            [built-in]  Built-in terminal minefield (or --gui GNOME Mines)
  6. Snake                  [built-in]  Classic arcade terminal Snake with speed scaling
  7. Falling Blocks         [built-in]  7-bag tetrominoes, ghost piece, hold & levels
  8. 2048                   [built-in]  Sliding-tile puzzle with undo & best score
  s. High Scores   q. Quit
```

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

# Or install the command
pip install .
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

## Accessibility

Keyboard-first, plain text supported everywhere, no colour-only meaning, and
`NO_COLOR` / `TERM=dumb` / `--no-colour` respected. See [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m omarchy_classic_games.launcher --selftest
```

## Licence

MIT. See [LICENSE](LICENSE).


## Install and remove

```sh
omarchy plugin add https://github.com/sumoward/omarchy-classic-games.git --enable
omarchy plugin remove io.github.sumoward.classic-games
```
