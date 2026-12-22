# Omarchy Classic Games

[![CI](https://github.com/sumoward/omarchy-classic-games/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/omarchy-classic-games/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Classic games that should exist on Omarchy, to a very high standard: terminal-first, offline, no dependencies beyond Python 3.10+ stdlib.

```
Omarchy Classic Games
======================
1. Hangman                    [ready]
2. ASCII Roguelike            [ready]
3. Away Team MUD              [ready]
4. Solitaire (Aisleriot)      [ready]
5. Minesweeper (GNOME Mines)  [ready]
q. Quit
```

## Games
| Game | Repo / package | Notes |
|---|---|---|
| Hangman | `omarchy-hangman` | Categories, hints, ASCII gallows |
| ASCII Roguelike | `omarchy-ascii-roguelike` | Coloured dungeon hack, permadeath, MUD mode |
| Away Team MUD | `omarchy-away-team-mud` | Starship / away-team text MUD homage |
| Solitaire | Arch `aisleriot` | 80+ patience variants |
| Minesweeper | Arch `gnome-mines` | Classic minefield |

## Install (Omarchy / Arch)
```bash
sudo pacman -Syu aisleriot gnome-mines   # capital S in -Syu
pipx install .                            # or: python3 -m omarchy_classic_games.launcher --list
omarchy-classic-games
```
## Accessibility
Keyboard-first, plain text, no colour-only meaning, `NO_COLOR` respected by the games. See [ACCESSIBILITY.md](ACCESSIBILITY.md).
## Licence
MIT. See [LICENSE](LICENSE).
