"""Classic Falling Blocks (Tetris-style) for the terminal (pure stdlib + curses)."""

from __future__ import annotations

import random
import time

from ..scores import record_best, should_colour

SHAPES: dict[str, list[tuple[int, int]]] = {
    "I": [(0, 1), (1, 1), (2, 1), (3, 1)],
    "O": [(1, 0), (2, 0), (1, 1), (2, 1)],
    "T": [(1, 0), (0, 1), (1, 1), (2, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}

LINE_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}


def _rotate_cw(cells: list[tuple[int, int]]) -> list[tuple[int, int]]:
    max_y = max(y for _, y in cells)
    rotated = [(max_y - y, x) for x, y in cells]
    min_x = min(x for x, _ in rotated)
    min_y = min(y for _, y in rotated)
    return [(x - min_x, y - min_y) for x, y in rotated]


class BlocksEngine:
    """Pure, deterministic 7-bag Falling Blocks engine with ghost & hold."""

    WIDTH = 10
    HEIGHT = 20

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)
        self.board: list[list[str | None]] = [
            [None] * self.WIDTH for _ in range(self.HEIGHT)
        ]
        self.bag: list[str] = []
        self.score = 0
        self.lines = 0
        self.level = 1
        self.game_over = False
        self.hold_kind: str | None = None
        self.hold_used = False
        self.next_kind = self._draw_kind()
        self.kind = ""
        self.cells: list[tuple[int, int]] = []
        self.px = 3
        self.py = 0
        self._spawn()

    def _draw_kind(self) -> str:
        if not self.bag:
            self.bag = list(SHAPES.keys())
            self.rng.shuffle(self.bag)
        return self.bag.pop()

    def _spawn(self, forced_kind: str | None = None) -> None:
        if forced_kind is None:
            self.kind = self.next_kind
            self.next_kind = self._draw_kind()
        else:
            self.kind = forced_kind
        self.cells = list(SHAPES[self.kind])
        self.px = 3
        self.py = 0
        self.hold_used = False
        if not self._fits(self.cells, self.px, self.py):
            self.game_over = True

    def _fits(self, cells: list[tuple[int, int]], ox: int, oy: int) -> bool:
        for cx, cy in cells:
            x, y = ox + cx, oy + cy
            if x < 0 or x >= self.WIDTH or y < 0 or y >= self.HEIGHT:
                return False
            if self.board[y][x] is not None:
                return False
        return True

    def move(self, dx: int, dy: int) -> bool:
        if self.game_over:
            return False
        if self._fits(self.cells, self.px + dx, self.py + dy):
            self.px += dx
            self.py += dy
            return True
        return False

    def rotate(self) -> bool:
        if self.game_over or self.kind == "O":
            return False
        rot = _rotate_cw(self.cells)
        for kick in (0, -1, 1, -2, 2):
            if self._fits(rot, self.px + kick, self.py):
                self.cells = rot
                self.px += kick
                return True
        return False

    def hold(self) -> bool:
        if self.game_over or self.hold_used:
            return False
        prev = self.hold_kind
        self.hold_kind = self.kind
        self._spawn(forced_kind=prev)
        self.hold_used = True
        return True

    def ghost_y(self) -> int:
        gy = self.py
        while self._fits(self.cells, self.px, gy + 1):
            gy += 1
        return gy

    def hard_drop(self) -> int:
        if self.game_over:
            return 0
        dist = self.ghost_y() - self.py
        self.py += dist
        self.score += dist * 2
        return self._lock()

    def tick(self) -> int:
        if self.game_over:
            return 0
        if self.move(0, 1):
            return 0
        return self._lock()

    def _lock(self) -> int:
        for cx, cy in self.cells:
            self.board[self.py + cy][self.px + cx] = self.kind
        remaining = [row for row in self.board if any(cell is None for cell in row)]
        cleared = self.HEIGHT - len(remaining)
        if cleared:
            self.board = [[None] * self.WIDTH for _ in range(cleared)] + remaining
            self.lines += cleared
            self.score += LINE_SCORES.get(cleared, cleared * 200) * self.level
            self.level = 1 + self.lines // 10
        self._spawn()
        return cleared

    def tick_delay(self) -> float:
        return max(0.08, 0.55 - (self.level - 1) * 0.045)


def play_blocks(no_colour: bool = False) -> int:
    try:
        import curses
    except ImportError:
        print("Falling Blocks requires a curses-capable terminal (Linux/Omarchy or windows-curses).")
        return 1

    colour = should_colour(no_colour=no_colour)

    def loop(std):
        curses.curs_set(0)
        std.keypad(True)
        std.nodelay(True)
        piece_colors = {}
        if colour and curses.has_colors():
            curses.start_color()
            try:
                curses.use_default_colors()
                bg = -1
            except curses.error:
                bg = curses.COLOR_BLACK
            palette = {
                "I": curses.COLOR_CYAN, "O": curses.COLOR_YELLOW,
                "T": curses.COLOR_MAGENTA, "S": curses.COLOR_GREEN,
                "Z": curses.COLOR_RED, "J": curses.COLOR_BLUE, "L": curses.COLOR_WHITE,
            }
            for idx, (k, fg) in enumerate(palette.items(), 1):
                curses.init_pair(idx, fg, bg)
                piece_colors[k] = idx

        eng = BlocksEngine()
        paused = False
        last_tick = time.monotonic()

        while True:
            key = std.getch()
            if key in (ord("q"), 27):
                break
            if key == ord("p") and not eng.game_over:
                paused = not paused
            elif key == ord("r") and eng.game_over:
                eng = BlocksEngine()
                paused = False
            elif not paused and not eng.game_over:
                if key in (curses.KEY_LEFT, ord("h"), ord("a")):
                    eng.move(-1, 0)
                elif key in (curses.KEY_RIGHT, ord("l"), ord("d")):
                    eng.move(1, 0)
                elif key in (curses.KEY_DOWN, ord("j"), ord("s")):
                    if eng.move(0, 1):
                        eng.score += 1
                elif key in (curses.KEY_UP, ord("k"), ord("w")):
                    eng.rotate()
                elif key == ord(" "):
                    eng.hard_drop()
                    last_tick = time.monotonic()
                elif key == ord("c"):
                    eng.hold()

            now = time.monotonic()
            if not paused and not eng.game_over and now - last_tick >= eng.tick_delay():
                eng.tick()
                last_tick = now
                if eng.game_over:
                    record_best("blocks", eng.score)

            std.erase()
            try:
                std.addstr(0, 0, "FALLING BLOCKS  [arrows/hjkl, Space drop, c hold, p pause, q quit]", curses.A_BOLD)
                std.addstr(1, 0, "+" + "--" * eng.WIDTH + "+")
                active = {(eng.px + cx, eng.py + cy) for cx, cy in eng.cells}
                gy = eng.ghost_y()
                ghost = {(eng.px + cx, gy + cy) for cx, cy in eng.cells}
                for y in range(eng.HEIGHT):
                    std.addstr(y + 2, 0, "|")
                    for x in range(eng.WIDTH):
                        cell = eng.board[y][x]
                        if (x, y) in active and not eng.game_over:
                            attr = (curses.color_pair(piece_colors[eng.kind]) | curses.A_BOLD) if eng.kind in piece_colors else curses.A_BOLD
                            std.addstr(y + 2, 1 + x * 2, "[]", attr)
                        elif cell is not None:
                            attr = (curses.color_pair(piece_colors[cell]) | curses.A_BOLD) if cell in piece_colors else 0
                            std.addstr(y + 2, 1 + x * 2, "[]", attr)
                        elif (x, y) in ghost and not eng.game_over:
                            std.addstr(y + 2, 1 + x * 2, "::", curses.A_DIM)
                        else:
                            std.addstr(y + 2, 1 + x * 2, " .", curses.A_DIM)
                    std.addstr(y + 2, 1 + eng.WIDTH * 2, "|")
                std.addstr(eng.HEIGHT + 2, 0, "+" + "--" * eng.WIDTH + "+")
                side_x = eng.WIDTH * 2 + 5
                std.addstr(2, side_x, f"Score: {eng.score}", curses.A_BOLD)
                std.addstr(3, side_x, f"Lines: {eng.lines}")
                std.addstr(4, side_x, f"Level: {eng.level}")
                std.addstr(6, side_x, f"Next:  {eng.next_kind}")
                std.addstr(7, side_x, f"Hold:  {eng.hold_kind or '-'}")
                if paused:
                    std.addstr(10, side_x, "PAUSED")
                elif eng.game_over:
                    best = record_best("blocks", eng.score)
                    std.addstr(10, side_x, f"GAME OVER! Best: {best}", curses.A_BOLD)
                    std.addstr(11, side_x, "Press r to restart, q quit")
            except curses.error:
                pass
            std.refresh()
            time.sleep(0.015)

    curses.wrapper(loop)
    return 0
