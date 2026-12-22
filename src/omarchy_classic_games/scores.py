"""Shared offline high-score store and ANSI colour policy."""

from __future__ import annotations

import json
import os
import sys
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
            return {str(k): int(v) for k, v in data.items()}
    except (OSError, ValueError, TypeError):
        pass
    return {}


def record_best(game_key: str, value: int, lower_is_better: bool = False, path: Path | None = None) -> int:
    """Update and persist the best score (or fastest time) for *game_key*."""
    scores = load_scores(path)
    prev = scores.get(game_key)
    improved = (
        prev is None
        or (value < prev if lower_is_better else value > prev)
    )
    if improved:
        scores[game_key] = int(value)
        target = path or default_scores_path()
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        except OSError:
            pass
        return int(value)
    return int(prev)
