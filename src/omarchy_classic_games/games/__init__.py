"""Built-in classic terminal games for Omarchy Classic Games."""

from .blocks import BlocksEngine, play_blocks
from .game2048 import Game2048, play_2048
from .minesweeper import MinesweeperGame, play_minesweeper
from .snake import SnakeEngine, play_snake
from .solitaire import KlondikeGame, play_solitaire

__all__ = [
    "KlondikeGame", "play_solitaire",
    "MinesweeperGame", "play_minesweeper",
    "SnakeEngine", "play_snake",
    "BlocksEngine", "play_blocks",
    "Game2048", "play_2048",
]
