"""Classic 2048 sliding-tile puzzle for the terminal (pure stdlib)."""

from __future__ import annotations

import copy
import random
import sys

from ..scores import record_best, should_colour

TILE_ANSI = {
    2: "\033[37m",
    4: "\033[1;37m",
    8: "\033[1;33m",
    16: "\033[1;31m",
    32: "\033[1;91m",
    64: "\033[1;35m",
    128: "\033[1;36m",
    256: "\033[1;96m",
    512: "\033[1;32m",
    1024: "\033[1;92m",
    2048: "\033[1;93m",
}
ANSI_RESET = "\033[0m"


def _slide_row_left(row: list[int]) -> tuple[list[int], int]:
    tiles = [v for v in row if v != 0]
    merged: list[int] = []
    gained = 0
    i = 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            val = tiles[i] * 2
            merged.append(val)
            gained += val
            i += 2
        else:
            merged.append(tiles[i])
            i += 1
    merged.extend([0] * (len(row) - len(merged)))
    return merged, gained


class Game2048:
    """Pure, deterministic 2048 engine with undo."""

    def __init__(self, size: int = 4, seed: int | None = None) -> None:
        self.size = size
        self.rng = random.Random(seed)
        self.grid: list[list[int]] = [[0] * size for _ in range(size)]
        self.score = 0
        self.won = False
        self._undo_stack: list[tuple[list[list[int]], int, bool, tuple]] = []
        self._spawn()
        self._spawn()

    def _spawn(self) -> bool:
        empties = [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if self.grid[r][c] == 0
        ]
        if not empties:
            return False
        r, c = self.rng.choice(empties)
        self.grid[r][c] = 4 if self.rng.random() < 0.1 else 2
        return True

    def move(self, direction: str) -> bool:
        """Slide board in direction ('left', 'right', 'up', 'down'). Returns True if changed."""
        before = copy.deepcopy(self.grid)
        gained = 0
        if direction == "left":
            for r in range(self.size):
                self.grid[r], pts = _slide_row_left(self.grid[r])
                gained += pts
        elif direction == "right":
            for r in range(self.size):
                rev, pts = _slide_row_left(list(reversed(self.grid[r])))
                self.grid[r] = list(reversed(rev))
                gained += pts
        elif direction == "up":
            for c in range(self.size):
                col = [self.grid[r][c] for r in range(self.size)]
                slid, pts = _slide_row_left(col)
                gained += pts
                for r in range(self.size):
                    self.grid[r][c] = slid[r]
        elif direction == "down":
            for c in range(self.size):
                col = [self.grid[r][c] for r in reversed(range(self.size))]
                slid, pts = _slide_row_left(col)
                gained += pts
                for r, val in zip(reversed(range(self.size)), slid):
                    self.grid[r][c] = val
        else:
            return False

        if self.grid == before:
            return False
        self._undo_stack.append((before, self.score, self.won, self.rng.getstate()))
        if len(self._undo_stack) > 30:
            self._undo_stack.pop(0)
        self.score += gained
        if any(v >= 2048 for row in self.grid for v in row):
            self.won = True
        self._spawn()
        return True

    def undo(self) -> bool:
        if not self._undo_stack:
            return False
        self.grid, self.score, self.won, rng_state = self._undo_stack.pop()
        self.rng.setstate(rng_state)
        return True

    def can_move(self) -> bool:
        for r in range(self.size):
            for c in range(self.size):
                val = self.grid[r][c]
                if val == 0:
                    return True
                if r + 1 < self.size and self.grid[r + 1][c] == val:
                    return True
                if c + 1 < self.size and self.grid[r][c + 1] == val:
                    return True
        return False

    def render(self, colour: bool = False) -> str:
        bar = "+" + "+".join(["------"] * self.size) + "+"
        lines = [f"2048   Score: {self.score}" + ("   ★ 2048 REACHED!" if self.won else ""), bar]
        for row in self.grid:
            cells = []
            for v in row:
                txt = f"{v:^6d}" if v else "  .   "
                if colour and v:
                    cells.append(TILE_ANSI.get(v, "\033[1;95m") + txt + ANSI_RESET)
                else:
                    cells.append(txt)
            lines.append("|" + "|".join(cells) + "|")
            lines.append(bar)
        return "\n".join(lines)


def play_2048(no_colour: bool = False) -> int:
    colour = should_colour(no_colour=no_colour)
    game = Game2048()
    if sys.stdin.isatty() and sys.stdout.isatty():
        try:
            import curses

            def loop(std):
                curses.curs_set(0)
                std.keypad(True)
                key_map = {
                    curses.KEY_LEFT: "left", ord("h"): "left", ord("a"): "left",
                    curses.KEY_RIGHT: "right", ord("l"): "right", ord("d"): "right",
                    curses.KEY_UP: "up", ord("k"): "up", ord("w"): "up",
                    curses.KEY_DOWN: "down", ord("j"): "down", ord("s"): "down",
                }
                while True:
                    std.erase()
                    for idx, line in enumerate(game.render(colour=False).splitlines()):
                        try:
                            std.addstr(idx, 0, line)
                        except curses.error:
                            pass
                    try:
                        std.addstr(12, 0, "Arrows/WASD/hjkl move, u undo, n new, q quit.")
                        if not game.can_move():
                            best = record_best("2048", game.score)
                            std.addstr(13, 0, f"NO MOVES LEFT! Score: {game.score} (Best: {best}). Press n or q.", curses.A_BOLD)
                    except curses.error:
                        pass
                    std.refresh()
                    k = std.getch()
                    if k in (ord("q"), 27):
                        record_best("2048", game.score)
                        break
                    elif k == ord("u"):
                        game.undo()
                    elif k == ord("n"):
                        record_best("2048", game.score)
                        game.__init__()
                    elif k in key_map:
                        game.move(key_map[k])

            curses.wrapper(loop)
            return 0
        except Exception:
            pass

    # Line-based fallback.
    dir_map = {"w": "up", "up": "up", "k": "up", "s": "down", "down": "down", "j": "down",
               "a": "left", "left": "left", "h": "left", "d": "right", "right": "right", "l": "right"}
    while True:
        print("\n" + game.render(colour=colour))
        if not game.can_move():
            best = record_best("2048", game.score)
            print(f"Game over! Score: {game.score} (Best: {best}).")
            return 0
        try:
            raw = input("Move (w/a/s/d, u undo, q quit)> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if raw in ("q", "quit", "exit"):
            record_best("2048", game.score)
            return 0
        if raw in ("u", "undo"):
            game.undo()
        elif raw in dir_map:
            game.move(dir_map[raw])
