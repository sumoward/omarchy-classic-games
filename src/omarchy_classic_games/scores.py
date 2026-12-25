"""Shared offline high-score store and ANSI colour policy."""

from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
from contextlib import suppress
from pathlib import Path


def should_colour(
    stream=None, no_colour: bool = False, force_colour: bool = False
) -> bool:
    if no_colour:
        return False
    if force_colour:
        return True
    if "NO_COLOR" in os.environ:
        return False
    if os.environ.get("TERM", "") == "dumb":
        return False
    stream = sys.stdout if stream is None else stream
    isatty = getattr(stream, "isatty", None)
    return bool(isatty and isatty())


def default_scores_path() -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "omarchy-classic-games" / "scores.json"


def load_scores(path: Path | None = None) -> dict[str, int]:
    target = path or default_scores_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {key: value for key, value in data.items() if type(value) is int}
    except (OSError, ValueError):
        pass
    return {}


def record_best(game_key: str, value: int, lower_is_better: bool = False, path: Path | None = None) -> int:
    """Update and persist the best score (or fastest time) for *game_key*."""
    target = path or default_scores_path()
    try:
        if target.is_symlink():
            target = target.resolve()
            if target.is_symlink():
                return int(value)
    except (OSError, RuntimeError):
        return int(value)
    scores = load_scores(target)
    prev = scores.get(game_key)
    improved = (
        prev is None
        or (value < prev if lower_is_better else value > prev)
    )
    if improved:
        scores[game_key] = int(value)
        temp_path = None
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                mode = stat.S_IMODE(target.stat().st_mode)
            except FileNotFoundError:
                mode = None
            with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, encoding="utf-8", delete=False) as stream:
                temp_path = Path(stream.name)
                json.dump(scores, stream, indent=2, sort_keys=True)
                stream.write("\n")
            if mode is not None:
                os.chmod(temp_path, mode)
            os.replace(temp_path, target)
            temp_path = None
        except OSError:
            pass
        finally:
            if temp_path is not None:
                with suppress(OSError):
                    temp_path.unlink()
        return int(value)
    return int(prev)
