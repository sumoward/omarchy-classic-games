"""Classic Minesweeper for the terminal (curses + plain line mode fallback)."""

from __future__ import annotations

import random
import sys
import time

from ..scores import record_best, should_colour

PRESETS = {
    "beginner": (9, 9, 10),
    "intermediate": (16, 16, 40),
    "expert": (30, 16, 99),
}

NUM_ANSI = {
    1: "\033[1;34m",
    2: "\033[1;32m",
    3: "\033[1;31m",
    4: "\033[34m",
    5: "\033[31m",
    6: "\033[36m",
    7: "\033[35m",
    8: "\033[37m",
}
ANSI_RESET = "\033[0m"


class MinesweeperGame:
    """Pure, deterministic Minesweeper engine with safe first click & chording."""

    def __init__(self, width: int = 9, height: int = 9, mines: int = 10, seed: int | None = None) -> None:
        self.width = width
        self.height = height
        self.mine_count = min(mines, width * height - 1)
        self.rng = random.Random(seed)
        self.mines: set[tuple[int, int]] = set()
        self.revealed: set[tuple[int, int]] = set()
        self.flagged: set[tuple[int, int]] = set()
        self.placed = False
        self.lost = False
        self.won = False
        self.start_time: float | None = None
        self.end_time: float | None = None

    def neighbors(self, x: int, y: int):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    yield nx, ny

    def _place_mines(self, safe_x: int, safe_y: int) -> None:
        # Keep the first clicked cell (and its neighbors if space allows) mine-free.
        forbidden = {(safe_x, safe_y)}
        if self.width * self.height - 9 >= self.mine_count:
            forbidden |= set(self.neighbors(safe_x, safe_y))
        candidates = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in forbidden
        ]
        self.mines = set(self.rng.sample(candidates, self.mine_count))
        self.placed = True
        self.start_time = time.monotonic()

    def adjacent_mines(self, x: int, y: int) -> int:
        return sum(1 for nb in self.neighbors(x, y) if nb in self.mines)

    def elapsed_seconds(self) -> int:
        if self.start_time is None:
            return 0
        end = self.end_time if self.end_time is not None else time.monotonic()
        return max(0, int(end - self.start_time))

    @property
    def flags_left(self) -> int:
        return self.mine_count - len(self.flagged)

    @property
    def is_over(self) -> bool:
        return self.won or self.lost

    def toggle_flag(self, x: int, y: int) -> str:
        if self.is_over or not (0 <= x < self.width and 0 <= y < self.height):
            return "Invalid cell."
        if (x, y) in self.revealed:
            return "Cell is already revealed."
        if (x, y) in self.flagged:
            self.flagged.remove((x, y))
            return f"Unflagged ({x + 1}, {y + 1})."
        self.flagged.add((x, y))
        return f"Flagged ({x + 1}, {y + 1})."

    def reveal(self, x: int, y: int) -> str:
        if self.is_over or not (0 <= x < self.width and 0 <= y < self.height):
            return "Invalid cell."
        if (x, y) in self.flagged:
            return "Cell is flagged — unflag it first."
        if not self.placed:
            self._place_mines(x, y)
        if (x, y) in self.revealed:
            return self.chord(x, y)
        if (x, y) in self.mines:
            self.revealed.add((x, y))
            self.lost = True
            self.end_time = time.monotonic()
            return "BOOM! You hit a mine."
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in self.revealed or (cx, cy) in self.flagged:
                continue
            self.revealed.add((cx, cy))
            if self.adjacent_mines(cx, cy) == 0:
                for nb in self.neighbors(cx, cy):
                    if nb not in self.revealed and nb not in self.mines:
                        stack.append(nb)
        if len(self.revealed) == self.width * self.height - self.mine_count:
            self.won = True
            self.end_time = time.monotonic()
            return f"Cleared the field in {self.elapsed_seconds()}s!"
        return f"Revealed ({x + 1}, {y + 1})."

    def chord(self, x: int, y: int) -> str:
        """If adjacent flags equal the cell's number, reveal all unflagged neighbors."""
        if (x, y) not in self.revealed or self.is_over:
            return "Reveal the cell first."
        needed = self.adjacent_mines(x, y)
        if needed == 0:
            return "Nothing to chord here."
        adj_flags = sum(1 for nb in self.neighbors(x, y) if nb in self.flagged)
        if adj_flags != needed:
            return f"Need {needed} adjacent flag(s) to chord (have {adj_flags})."
        for nx, ny in self.neighbors(x, y):
            if (nx, ny) not in self.flagged and (nx, ny) not in self.revealed:
                res = self.reveal(nx, ny)
                if self.is_over:
                    return res
        return f"Chorded around ({x + 1}, {y + 1})."

    def cell_char(self, x: int, y: int) -> str:
        pos = (x, y)
        if self.lost and pos in self.mines:
            return "*"
        if pos in self.flagged:
            return "F"
        if pos not in self.revealed:
            return "#"
        n = self.adjacent_mines(x, y)
        return "." if n == 0 else str(n)

    def render(self, colour: bool = False) -> str:
        header = (
            f"MINESWEEPER ({self.width}x{self.height}, {self.mine_count} mines)  "
            f"Flags left: {self.flags_left}  Time: {self.elapsed_seconds()}s"
        )
        col_hdr = "    " + " ".join(f"{x + 1:2d}" for x in range(self.width))
        lines = [header, col_hdr]
        for y in range(self.height):
            cells = []
            for x in range(self.width):
                ch = self.cell_char(x, y)
                if colour and ch.isdigit():
                    cells.append(f" {NUM_ANSI[int(ch)]}{ch}{ANSI_RESET}")
                elif colour and ch == "F":
                    cells.append(f" \033[1;33mF{ANSI_RESET}")
                elif colour and ch == "*":
                    cells.append(f" \033[1;91m*{ANSI_RESET}")
                else:
                    cells.append(f" {ch}")
            lines.append(f"{y + 1:2d} |" + " ".join(cells))
        return "\n".join(lines)


def _play_minesweeper_curses(game: MinesweeperGame, difficulty: str, colour: bool) -> int:
    import curses

    def loop(std):
        curses.curs_set(0)
        std.keypad(True)
        pairs = {}
        if colour and curses.has_colors():
            curses.start_color()
            try:
                curses.use_default_colors()
                bg = -1
            except curses.error:
                bg = curses.COLOR_BLACK
            color_map = {
                "1": curses.COLOR_BLUE, "2": curses.COLOR_GREEN, "3": curses.COLOR_RED,
                "4": curses.COLOR_MAGENTA, "5": curses.COLOR_YELLOW, "6": curses.COLOR_CYAN,
                "7": curses.COLOR_WHITE, "8": curses.COLOR_WHITE,
                "F": curses.COLOR_YELLOW, "*": curses.COLOR_RED, "#": curses.COLOR_WHITE,
            }
            for idx, (key, fg) in enumerate(color_map.items(), 1):
                curses.init_pair(idx, fg, bg)
                pairs[key] = idx

        cx, cy = game.width // 2, game.height // 2
        msg = "Arrows/hjkl move, Space/Enter reveal/chord, f flag, n new, q quit."
        while True:
            std.erase()
            h, w = std.getmaxyx()
            title = (
                f"MINESWEEPER ({difficulty})  Flags: {game.flags_left}  "
                f"Time: {game.elapsed_seconds()}s"
            )
            try:
                std.addstr(0, 0, title[:w - 1], curses.A_BOLD)
                for y in range(game.height):
                    if y + 2 >= h - 2:
                        break
                    for x in range(game.width):
                        if x * 2 + 2 >= w:
                            break
                        ch = game.cell_char(x, y)
                        attr = curses.color_pair(pairs[ch]) if ch in pairs else 0
                        if ch.isdigit() or ch in ("F", "*"):
                            attr |= curses.A_BOLD
                        if x == cx and y == cy:
                            attr |= curses.A_REVERSE
                        std.addstr(y + 2, x * 2, f"{ch} ", attr)
                std.addstr(min(h - 2, game.height + 3), 0, msg[:w - 1])
                if game.is_over:
                    end_text = (
                        f"YOU WON in {game.elapsed_seconds()}s! Press n for new game or q to quit."
                        if game.won else
                        "BOOM! Game over. Press n for new game or q to quit."
                    )
                    std.addstr(min(h - 1, game.height + 4), 0, end_text[:w - 1], curses.A_BOLD)
            except curses.error:
                pass
            std.refresh()
            k = std.getch()
            if k in (ord("q"), 27):
                break
            elif k == ord("n"):
                game.__init__(game.width, game.height, game.mine_count)
                cx, cy = game.width // 2, game.height // 2
                msg = "Fresh minefield!"
            elif k in (curses.KEY_LEFT, ord("h"), ord("a")):
                cx = max(0, cx - 1)
            elif k in (curses.KEY_RIGHT, ord("l"), ord("d")):
                cx = min(game.width - 1, cx + 1)
            elif k in (curses.KEY_UP, ord("k"), ord("w")):
                cy = max(0, cy - 1)
            elif k in (curses.KEY_DOWN, ord("j"), ord("s")):
                cy = min(game.height - 1, cy + 1)
            elif k in (ord(" "), ord("\n"), ord("\r"), curses.KEY_ENTER):
                msg = game.reveal(cx, cy)
                if game.won:
                    best = record_best(f"minesweeper_{difficulty}", game.elapsed_seconds(), lower_is_better=True)
                    msg = f"VICTORY in {game.elapsed_seconds()}s! Best: {best}s."
            elif k == ord("f"):
                msg = game.toggle_flag(cx, cy)

    curses.wrapper(loop)
    return 0


def play_minesweeper(difficulty: str = "beginner", no_colour: bool = False) -> int:
    w, h, m = PRESETS.get(difficulty, PRESETS["beginner"])
    colour = should_colour(no_colour=no_colour)
    game = MinesweeperGame(w, h, m)
    if sys.stdin.isatty() and sys.stdout.isatty():
        try:
            import curses  # noqa: F401
            return _play_minesweeper_curses(game, difficulty, colour)
        except Exception:
            pass
    # Plain line-based fallback (screen-reader & Windows friendly).
    msg = "Commands: r <col> <row> (reveal), f <col> <row> (flag), c <col> <row> (chord), q quit."
    while True:
        print("\n" + game.render(colour=colour))
        print(msg)
        if game.is_over:
            if game.won:
                best = record_best(f"minesweeper_{difficulty}", game.elapsed_seconds(), lower_is_better=True)
                print(f"YOU WON in {game.elapsed_seconds()}s! (Best: {best}s)")
            return 0
        try:
            raw = input("\nmines> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if raw in ("q", "quit", "exit"):
            return 0
        parts = raw.split()
        if len(parts) == 3 and all(part.isascii() and part.isdigit() for part in parts[1:]):
            x, y = int(parts[1]) - 1, int(parts[2]) - 1
            if parts[0] in ("r", "reveal"):
                msg = game.reveal(x, y)
            elif parts[0] in ("f", "flag"):
                msg = game.toggle_flag(x, y)
            elif parts[0] in ("c", "chord"):
                msg = game.chord(x, y)
            else:
                msg = "Use r/f/c <col> <row>."
        else:
            msg = "Use: r <col> <row>, f <col> <row>, c <col> <row>, or q."
