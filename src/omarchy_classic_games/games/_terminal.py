from __future__ import annotations

import os
import sys


def run_arcade(name: str, loop) -> int:
    message = f"{name} requires an interactive terminal with curses support."
    term = os.environ.get("TERM")
    if not sys.stdin.isatty() or not sys.stdout.isatty() or term == "dumb" or (not term and os.name != "nt"):
        print(message, file=sys.stderr)
        return 1

    try:
        import curses
    except ImportError:
        print(message, file=sys.stderr)
        return 1

    def play(screen):
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        loop(screen, curses)

    try:
        curses.wrapper(play)
    except curses.error:
        print(message, file=sys.stderr)
        return 1
    return 0
