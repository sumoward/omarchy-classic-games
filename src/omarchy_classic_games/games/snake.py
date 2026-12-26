"""Classic Terminal Snake (pure Python stdlib + curses)."""

from __future__ import annotations

import random
import time

from ..scores import record_best, should_colour
from ._terminal import run_arcade

DIRS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}


class SnakeEngine:
    """Pure, deterministic Snake engine."""

    def __init__(self, width: int = 34, height: int = 18, wrap: bool = False, seed: int | None = None) -> None:
        self.width = width
        self.height = height
        self.wrap = wrap
        self.rng = random.Random(seed)
        mid_x, mid_y = width // 2, height // 2
        self.body: list[tuple[int, int]] = [(mid_x, mid_y), (mid_x - 1, mid_y), (mid_x - 2, mid_y)]
        self.direction = "right"
        self._last_direction = self.direction
        self.score = 0
        self.dead = False
        self.food = self._spawn_food()

    def _spawn_food(self) -> tuple[int, int] | None:
        occupied = set(self.body)
        free = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in occupied
        ]
        return self.rng.choice(free) if free else None

    def set_direction(self, next_dir: str) -> None:
        if next_dir in DIRS and next_dir != OPPOSITE[self._last_direction]:
            self.direction = next_dir

    def step(self) -> bool:
        """Advance one tick. Returns True if alive."""
        if self.dead:
            return False
        dx, dy = DIRS[self.direction]
        hx, hy = self.body[0]
        nx, ny = hx + dx, hy + dy
        if self.wrap:
            nx %= self.width
            ny %= self.height
        elif not (0 <= nx < self.width and 0 <= ny < self.height):
            self.dead = True
            return False
        ate = (nx, ny) == self.food
        tail_check = self.body if ate else self.body[:-1]
        if (nx, ny) in tail_check:
            self.dead = True
            return False
        self.body.insert(0, (nx, ny))
        self._last_direction = self.direction
        if ate:
            self.score += 10
            self.food = self._spawn_food()
            if self.food is None:
                self.dead = True
        else:
            self.body.pop()
        return not self.dead

    def tick_delay(self) -> float:
        return max(0.055, 0.14 - (self.score // 50) * 0.01)


def play_snake(wrap: bool = False, no_colour: bool = False) -> int:
    colour = should_colour(no_colour=no_colour)

    def loop(std, curses):
        std.keypad(True)
        std.nodelay(True)
        if colour and curses.has_colors():
            curses.start_color()
            try:
                curses.use_default_colors()
                bg = -1
            except curses.error:
                bg = curses.COLOR_BLACK
            curses.init_pair(1, curses.COLOR_GREEN, bg)
            curses.init_pair(2, curses.COLOR_RED, bg)
            curses.init_pair(3, curses.COLOR_CYAN, bg)

        engine = SnakeEngine(wrap=wrap)
        paused = False
        last_tick = time.monotonic()

        key_dirs = {
            curses.KEY_UP: "up", ord("k"): "up", ord("w"): "up",
            curses.KEY_DOWN: "down", ord("j"): "down", ord("s"): "down",
            curses.KEY_LEFT: "left", ord("h"): "left", ord("a"): "left",
            curses.KEY_RIGHT: "right", ord("l"): "right", ord("d"): "right",
        }

        while True:
            key = std.getch()
            if key in (ord("q"), 27):
                if engine.score > 0 and not engine.dead:
                    record_best("snake", engine.score)
                break
            if key == ord("p") and not engine.dead:
                paused = not paused
            elif key == ord("r") and engine.dead:
                engine = SnakeEngine(wrap=wrap)
                paused = False
            elif key in key_dirs and not paused:
                engine.set_direction(key_dirs[key])

            now = time.monotonic()
            if not paused and not engine.dead and now - last_tick >= engine.tick_delay():
                engine.step()
                last_tick = now
                if engine.dead:
                    record_best("snake", engine.score)

            std.erase()
            h, w = std.getmaxyx()
            mode = "wrap" if wrap else "walls"
            header = f"SNAKE ({mode})  Score: {engine.score}  Length: {len(engine.body)}  [p pause, q quit]"
            try:
                std.addstr(0, 0, header[:w - 1], curses.A_BOLD)
                border_attr = curses.color_pair(3) if colour and curses.has_colors() else 0
                std.addstr(1, 0, "+" + "-" * engine.width + "+", border_attr)
                for y in range(engine.height):
                    if y + 2 >= h - 1:
                        break
                    std.addstr(y + 2, 0, "|", border_attr)
                    std.addstr(y + 2, engine.width + 1, "|", border_attr)
                std.addstr(engine.height + 2, 0, "+" + "-" * engine.width + "+", border_attr)
                if engine.food:
                    fx, fy = engine.food
                    f_attr = (curses.color_pair(2) | curses.A_BOLD) if colour and curses.has_colors() else curses.A_BOLD
                    std.addstr(fy + 2, fx + 1, "*", f_attr)
                s_attr = (curses.color_pair(1) | curses.A_BOLD) if colour and curses.has_colors() else curses.A_BOLD
                for idx, (bx, by) in enumerate(engine.body):
                    std.addstr(by + 2, bx + 1, "@" if idx == 0 else "o", s_attr)
                if paused:
                    std.addstr(engine.height + 3, 0, "PAUSED — press p to resume.")
                elif engine.dead:
                    best = record_best("snake", engine.score)
                    std.addstr(engine.height + 3, 0, f"GAME OVER! Score: {engine.score} (Best: {best}). Press r to restart or q to quit.", curses.A_BOLD)
            except curses.error:
                pass
            std.refresh()
            time.sleep(0.015)

    return run_arcade("Snake", loop)
