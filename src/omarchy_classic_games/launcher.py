"""Classic games suite & launcher for Omarchy. Stdlib only, offline.

Includes five built-in playable terminal classics — Klondike Solitaire,
Minesweeper, Snake, Falling Blocks, and 2048 — plus instant discovery and
launching for the Omarchy suite siblings (Hangman, ASCII Roguelike, Away
Team MUD) and optional GUI wrappers for Aisleriot and GNOME Mines.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import shutil
import subprocess
import sys

from . import __version__
from .games import (
    BlocksEngine,
    Game2048,
    KlondikeGame,
    MinesweeperGame,
    SnakeEngine,
    play_2048,
    play_blocks,
    play_minesweeper,
    play_snake,
    play_solitaire,
)
from .scores import load_scores, should_colour

# (key, display name, external command / repo hint, built-in kind, short blurb)
GAMES: list[tuple[str, str, str, str, str]] = [
    ("hangman", "Hangman", "omarchy-hangman", "external", "ASCII gallows, 9 categories, hints & 2P mode"),
    ("roguelike", "ASCII Roguelike", "omarchy-rogue", "external", "Line-of-sight dungeon hack, permadeath & MUD mode"),
    ("mud", "Away Team MUD", "away-team-mud", "external", "14-room sci-fi starship & planet text adventure"),
    ("solitaire", "Solitaire (Klondike)", "aisleriot", "builtin", "Built-in terminal Klondike (or --gui Aisleriot)"),
    ("minesweeper", "Minesweeper", "gnome-mines", "builtin", "Built-in terminal minefield (or --gui GNOME Mines)"),
    ("snake", "Snake", "builtin:snake", "builtin", "Classic arcade terminal Snake with speed scaling"),
    ("blocks", "Falling Blocks", "builtin:blocks", "builtin", "7-bag tetrominoes, ghost piece, hold & levels"),
    ("2048", "2048", "builtin:2048", "builtin", "Sliding-tile puzzle with undo & best score"),
]

INSTALL: dict[str, str] = {
    "aisleriot": "sudo pacman -Syu aisleriot",
    "gnome-mines": "sudo pacman -Syu gnome-mines",
    "omarchy-hangman": "https://github.com/sumoward/omarchy-hangman",
    "omarchy-rogue": "https://github.com/sumoward/omarchy-ascii-roguelike",
    "away-team-mud": "https://github.com/sumoward/omarchy-away-team-mud",
}

_SIBLING_SPECS: dict[str, tuple[str, list[str], str, str]] = {
    "omarchy-hangman": ("omarchy-hangman", ["-m", "omarchy_hangman"], ".", "omarchy_hangman/__main__.py"),
    "omarchy-rogue": ("omarchy-ascii-roguelike", ["omarchy_rogue.py"], ".", "omarchy_rogue.py"),
    "away-team-mud": ("omarchy-away-team-mud", ["-m", "away_team_mud"], "src", "away_team_mud/__main__.py"),
}

_PLUGIN_IDS: dict[str, str] = {
    "omarchy-hangman": "io.github.sumoward.hangman",
    "omarchy-rogue": "io.github.sumoward.ascii-roguelike",
    "away-team-mud": "io.github.sumoward.away-team-mud",
}


def find(cmd: str) -> str | None:
    """Fast, bounded lookup for an installed command or sibling checkout."""
    if cmd.startswith("builtin:"):
        return cmd
    found = shutil.which(cmd)
    if found:
        return found

    local_bin = pathlib.Path.home() / ".local" / "bin" / cmd
    if local_bin.is_file() and os.access(local_bin, os.X_OK):
        return str(local_bin)

    # Check installed Omarchy plugin launcher script directly (no filesystem crawl).
    plugin_id = _PLUGIN_IDS.get(cmd)
    if plugin_id:
        plugin_script = (
            pathlib.Path.home() / ".config" / "omarchy" / "plugins" / plugin_id / "scripts" / "launch.sh"
        )
        if plugin_script.is_file() and os.access(plugin_script, os.X_OK):
            return str(plugin_script)

    # Check immediate sibling repo checkout alongside omarchy-classic-games.
    spec = _SIBLING_SPECS.get(cmd)
    if spec:
        repo_name, _args, source_dir, entry_point = spec
        repo_root = pathlib.Path(__file__).resolve().parents[2]
        sibling = repo_root.parent / repo_name
        if (sibling / source_dir / entry_point).is_file():
            return f"sibling:{sibling}"

    return None


def status() -> list[tuple[str, str, str, str | None]]:
    """Return (key, display_name, cmd, resolved_target_or_None) for every game."""
    rows = []
    for key, name, cmd, kind, _blurb in GAMES:
        resolved = "builtin" if kind == "builtin" else find(cmd)
        rows.append((key, name, cmd, resolved))
    return rows


def _run_process(argv: list[str], *, name: str, **kwargs) -> int:
    try:
        return subprocess.call(argv, **kwargs)
    except OSError as exc:
        print(f"Could not launch {name}: {exc}", file=sys.stderr)
        return 1


def _launch_sibling(cmd: str, sibling_dir: pathlib.Path, name: str) -> int:
    _repo_name, args, source_dir, _entry_point = _SIBLING_SPECS[cmd]
    env = os.environ.copy()
    extra = str(sibling_dir / source_dir)
    env["PYTHONPATH"] = extra + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return _run_process([sys.executable, *args], name=name, cwd=str(sibling_dir), env=env)


def launch(key: str, gui: bool = False, no_colour: bool = False) -> int:
    entry = next((g for g in GAMES if g[0] == key), None)
    if entry is None:
        print(f"Unknown game: {key}")
        return 2
    gkey, name, cmd, kind, _blurb = entry

    # Optional external GUI wrapper for Solitaire (Aisleriot) / Minesweeper (GNOME Mines).
    if gui and cmd in ("aisleriot", "gnome-mines"):
        if cmd == "aisleriot":
            gui_path = shutil.which("sol") or shutil.which("/usr/games/sol") or shutil.which(cmd)
        else:
            gui_path = shutil.which(cmd)
        if not gui_path:
            print(f"{name} GUI ({cmd}) is not installed yet.")
            print("Install it on Omarchy (capital S in -Syu):\n  " + INSTALL[cmd])
            print(f"Tip: run 'omarchy-classic-games {gkey}' without --gui to play the built-in terminal version!")
            return 1
        print(f"Launching {pathlib.Path(gui_path).name}...")
        return _run_process([gui_path], name=name)

    # Built-in terminal classics — always ready!
    if kind == "builtin":
        if gkey == "solitaire":
            return play_solitaire(no_colour=no_colour)
        if gkey == "minesweeper":
            return play_minesweeper(no_colour=no_colour)
        if gkey == "snake":
            return play_snake(no_colour=no_colour)
        if gkey == "blocks":
            return play_blocks(no_colour=no_colour)
        if gkey == "2048":
            return play_2048(no_colour=no_colour)

    # External Omarchy sibling games.
    target = find(cmd)
    if not target:
        print(f"{name} is not installed yet.")
        if cmd in INSTALL:
            print(f"Install from: {INSTALL[cmd]}")
        return 1
    print(f"Launching {name}...")
    if target.startswith("sibling:"):
        return _launch_sibling(cmd, pathlib.Path(target.removeprefix("sibling:")), name)
    return _run_process([target], name=name)


def _format_scores() -> str:
    scores = load_scores()
    lines = ["Omarchy Classic Games — Local High Scores", "=" * 41]
    if not scores:
        lines.append("No scores recorded yet. Play a built-in game to set a record!")
        return "\n".join(lines)
    for key, val in sorted(scores.items()):
        unit = "s (best time)" if key.startswith("minesweeper_") else "pts"
        lines.append(f"  {key:<24} {val} {unit}")
    return "\n".join(lines)


def selftest() -> int:
    """Verify all built-in game engines work cleanly headlessly."""
    # Solitaire
    sol = KlondikeGame(seed=42)
    sol.draw()
    assert len(sol.waste) == 1
    assert sol.undo() and len(sol.waste) == 0
    assert "KLONDIKE" in sol.render(colour=False)

    # Minesweeper
    ms = MinesweeperGame(9, 9, 10, seed=42)
    ms.reveal(4, 4)
    assert ms.placed and not ms.lost and len(ms.revealed) >= 1
    ms.toggle_flag(0, 0)
    assert "MINESWEEPER" in ms.render(colour=False)

    # Snake
    sn = SnakeEngine(20, 12, seed=42)
    assert sn.step()
    sn.set_direction("up")
    assert sn.step()

    # Falling Blocks
    bl = BlocksEngine(seed=42)
    bl.move(-1, 0)
    bl.rotate()
    bl.hold()
    bl.hard_drop()
    assert bl.score > 0

    # 2048
    g2 = Game2048(seed=42)
    moved = any(g2.move(d) for d in ("left", "up", "right", "down"))
    assert moved and "2048" in g2.render(colour=False)

    print("selftest: PASS (5 built-in engines verified)")
    return 0


def menu(no_colour: bool = False) -> int:
    colour = should_colour(no_colour=no_colour)
    cyan = "\033[1;36m" if colour else ""
    green = "\033[1;32m" if colour else ""
    yellow = "\033[1;33m" if colour else ""
    reset = "\033[0m" if colour else ""

    while True:
        print(f"\n{cyan}Omarchy Classic Games v{__version__}{reset}")
        print("=" * 64)
        rows = status()
        for idx, ((key, name, _cmd, resolved), (_, _, _, kind, blurb)) in enumerate(zip(rows, GAMES), 1):
            if kind == "builtin":
                badge = f"{green}[built-in]{reset}"
            elif resolved:
                badge = f"{green}[ready]{reset}   "
            else:
                badge = f"{yellow}[install]{reset} "
            print(f"  {idx}. {name:<22} {badge}  {blurb}")
        print(f"  s. High Scores   q. Quit")
        try:
            choice = input("\nSelect a game (1-8, name, s, q)> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0
        if choice in ("q", "quit", "exit", ""):
            print("Goodbye!")
            return 0
        if choice in ("s", "scores"):
            print("\n" + _format_scores())
            continue
        if choice.isascii() and choice.isdigit() and 1 <= int(choice) <= len(GAMES):
            launch(GAMES[int(choice) - 1][0], no_colour=no_colour)
        else:
            launch(choice, no_colour=no_colour)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="omarchy-classic-games",
        description="Classic terminal games suite for Omarchy: built-in "
                    "Solitaire, Minesweeper, Snake, Falling Blocks, 2048, plus "
                    "Hangman, ASCII Roguelike, and Away Team MUD.",
    )
    ap.add_argument("game", nargs="?", choices=[g[0] for g in GAMES],
                    help="launch a specific game directly")
    ap.add_argument("--list", action="store_true",
                    help="list games and ready status")
    ap.add_argument("--scores", action="store_true",
                    help="show local high scores and exit")
    ap.add_argument("--gui", action="store_true",
                    help="prefer GUI wrapper (Aisleriot / GNOME Mines) for solitaire/minesweeper")
    ap.add_argument("--no-colour", "--no-color", action="store_true",
                    dest="no_colour",
                    help="disable ANSI colour (NO_COLOR is also honoured)")
    ap.add_argument("--demo", action="store_true",
                    help="headless demo / status check")
    ap.add_argument("--selftest", action="store_true",
                    help="verify all built-in game engines headlessly")
    ap.add_argument("--version", action="version",
                    version=f"%(prog)s {__version__}")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.scores:
        print(_format_scores())
        return 0
    if a.demo:
        for key, name, _cmd, path in status():
            print(f"{key}: {name} -> {path or 'not installed'}")
        print("demo ok")
        return 0
    if a.list:
        for key, name, _cmd, path in status():
            tag = "built-in" if path == "builtin" else ("ready" if path else "missing")
            print(f"{key}\t{name}\t{tag}")
        return 0
    if a.game:
        return launch(a.game, gui=a.gui, no_colour=a.no_colour)
    return menu(no_colour=a.no_colour)


if __name__ == "__main__":
    raise SystemExit(main())
