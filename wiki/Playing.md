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
omarchy-classic-games hangman         # launches omarchy-hangman
omarchy-classic-games roguelike       # launches omarchy-ascii-roguelike
omarchy-classic-games mud             # launches omarchy-away-team-mud
omarchy-classic-games --scores        # view local high scores
omarchy-classic-games --list          # list ready / built-in status
```

## Built-in game controls

### Klondike Solitaire (`solitaire`)
- `d` — draw from stock (or recycle waste)
- `w <1-7>` / `w f` — move top waste card to tableau column or foundation
- `<1-7> <1-7>` (optional count, e.g. `3 5 2`) — move stack between columns
- `<1-7> f` — move top card of column to foundation
- `a` — auto-move all ready cards to foundations
- `u` undo · `h` hint · `new` fresh deal · `?` help · `q` quit
- Pass `--gui` to launch Arch's `aisleriot` instead (`sudo pacman -Syu aisleriot`).

### Minesweeper (`minesweeper`)
- **Curses mode:** Arrows / `hjkl` / `wasd` move cursor, `Space` / `Enter` reveal or chord, `f` flag, `n` new game, `q` quit.
- **Line mode fallback:** `r <col> <row>` reveal, `f <col> <row>` flag, `c <col> <row>` chord, `q` quit.
- First click is guaranteed safe. Pass `--gui` to launch `gnome-mines` (`sudo pacman -Syu gnome-mines`).

### Snake (`snake`)
- Arrows / `hjkl` / `wasd` steer, `p` pause, `r` restart after game over, `q` quit.

### Falling Blocks (`blocks`)
- Left/Right (`h`/`l` or `a`/`d`) move, Up (`k`/`w`) rotate with wall kicks, Down (`j`/`s`) soft drop, `Space` hard drop, `c` hold piece, `p` pause, `q` quit.

### 2048 (`2048`)
- Arrows / `hjkl` / `wasd` slide tiles, `u` undo, `n` new game, `q` quit.

## High scores

Local best scores (and fastest Minesweeper times) are saved offline to
`~/.local/share/omarchy-classic-games/scores.json`. View them from the menu
with `s` or via `omarchy-classic-games --scores`.
