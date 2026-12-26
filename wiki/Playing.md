# Playing Omarchy Classic Games

Launch the interactive menu with `omarchy-classic-games` (or click **Games** in
your Omarchy bar), or jump straight into any title by name:

```bash
omarchy-classic-games                 # interactive menu
omarchy-classic-games solitaire       # built-in terminal Klondike Solitaire
omarchy-classic-games minesweeper     # built-in terminal Minesweeper
omarchy-classic-games snake           # built-in terminal Snake
omarchy-classic-games blocks          # built-in Falling Blocks (Tetris-style)
omarchy-classic-games 2048            # built-in 2048 puzzle
omarchy-classic-games hangman         # launches the optional Hangman game
omarchy-classic-games roguelike       # launches the optional ASCII Roguelike
omarchy-classic-games mud             # launches the optional Away Team MUD
omarchy-classic-games --scores        # view local high scores
omarchy-classic-games --list          # list built-in / ready / missing status
```

The optional sibling games have separate repos and executable names:

| CLI key | Repository | Executable |
| --- | --- | --- |
| `hangman` | [omarchy-hangman](https://github.com/sumoward/omarchy-hangman) | `omarchy-hangman` |
| `roguelike` | [omarchy-ascii-roguelike](https://github.com/sumoward/omarchy-ascii-roguelike) | `omarchy-rogue` |
| `mud` | [omarchy-away-team-mud](https://github.com/sumoward/omarchy-away-team-mud) | `away-team-mud` |

## Terminal and colour

Pass `--no-colour` (`--no-color`) or set `NO_COLOR` to turn off ANSI colour
in the menu and built-in games. `TERM=dumb` also disables colour.
Solitaire always uses line input. Minesweeper and 2048 fall back to typed
commands when curses cannot run. Snake and Falling Blocks require curses and
interactive input and output. They reject `TERM=dumb` and, outside Windows,
an unset or empty `TERM`.

## Built-in game controls

In curses mode, `Esc` is an alternative to `q` for quitting.

### Klondike Solitaire (`solitaire`)
- `d` — draw from stock (or recycle waste)
- `w <1-7>` / `w f` — move top waste card to tableau column or foundation
- `<1-7> <1-7>` (optional count, e.g. `3 5 2`) — move stack between columns
- `<1-7> f` — move top card of column to foundation
- `a` — auto-move all ready cards to foundations
- `u` undo · `h` hint · `new` fresh deal · `?` help · `q` quit
- Pass `--gui` to launch Aisleriot (`sol`) instead (`sudo pacman -Syu aisleriot`).

### Minesweeper (`minesweeper`)
- **Curses mode:** Arrows / `hjkl` / `wasd` move cursor, `Space` / `Enter` reveal or chord, `f` flag, `n` new game, `q` quit.
- **Line mode fallback:** `r <col> <row>` reveal, `f <col> <row>` flag, `c <col> <row>` chord, `q` quit. Column and row numbers start at 1 and use ASCII digits (0–9).
- First click is guaranteed safe. Pass `--gui` to launch `gnome-mines` (`sudo pacman -Syu gnome-mines`).

### Snake (`snake`)
- Arrows / `hjkl` / `wasd` steer, `p` pause, `r` restart after game over, `q` quit.

### Falling Blocks (`blocks`)
- Left/Right (`h`/`l` or `a`/`d`) move, Up (`k`/`w`) rotate with wall kicks, Down (`j`/`s`) soft drop, `Space` hard drop, `c` hold piece, `p` pause, `r` restart after game over, `q` quit.

### 2048 (`2048`)
- **Curses mode:** Arrows / `hjkl` / `wasd` slide tiles, `u` undo, `n` new game, `q` quit.
- **Line mode fallback:** Type a direction (`up`, `down`, `left`, `right`, or a
  single `hjkl`/`wasd` key), `u` to undo, or `q` to quit, then press Enter.
  To start a new game, leave the current game and launch 2048 again.

## High scores

Local best scores (and fastest Minesweeper times) are saved offline to
`${XDG_DATA_HOME}/omarchy-classic-games/scores.json` if `XDG_DATA_HOME` is
non-empty, or `~/.local/share/omarchy-classic-games/scores.json` otherwise.
View them from the menu with `s` or via `omarchy-classic-games --scores`.
Snake and Falling Blocks save positive scores when you quit an active game
as well as at game over.
