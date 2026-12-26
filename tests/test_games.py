import io
import re
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, "src")

from omarchy_classic_games.games.blocks import BlocksEngine
from omarchy_classic_games.games.game2048 import Game2048
from omarchy_classic_games.games.minesweeper import MinesweeperGame, play_minesweeper
from omarchy_classic_games.games.snake import SnakeEngine
from omarchy_classic_games.games.solitaire import Card, KlondikeGame, play_solitaire


class TestSolitaire(unittest.TestCase):
    def test_deal_draw_and_undo(self):
        g = KlondikeGame(seed=42)
        self.assertEqual(sum(len(col) for col in g.tableau), 28)
        self.assertEqual(len(g.stock), 24)
        g.draw()
        self.assertEqual(len(g.waste), 1)
        self.assertTrue(g.undo())
        self.assertEqual(len(g.waste), 0)

    def test_foundation_and_tableau_rules(self):
        g = KlondikeGame(seed=1)
        g.waste = [Card(1, "S", True)]
        ok, _ = g.move_waste_to_foundation()
        self.assertTrue(ok)
        self.assertEqual(len(g.foundations["S"]), 1)
        g.tableau[0] = [Card(7, "S", True)]
        g.tableau[1] = [Card(6, "H", True)]
        ok, _ = g.move_tableau_to_tableau(1, 0)
        self.assertTrue(ok)
        self.assertEqual(len(g.tableau[0]), 2)

    def test_hint_and_render(self):
        g = KlondikeGame(seed=7)
        self.assertTrue(g.hint())
        self.assertNotIn("\033[", g.render(colour=False))
        self.assertIn("\033[", g.render(colour=True))

    def test_coloured_tableau_aligns_like_plain_text(self):
        g = KlondikeGame(seed=7)
        coloured = re.sub(r"\033\[[0-9;]*m", "", g.render(colour=True))
        self.assertEqual(coloured, g.render(colour=False))

    def test_solitaire_card_backs_use_default_foreground(self):
        card = Card(1, "S", False)
        self.assertEqual(card.label(colour=True), "[##]")

    def test_solitaire_help_describes_q_as_quit(self):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=["?", "q"]), redirect_stdout(output):
            self.assertEqual(play_solitaire(seed=7, no_colour=True), 0)
        self.assertRegex(output.getvalue(), r"(?m)^  q\s+Quit$")

    def test_solitaire_rejects_non_ascii_move_numbers(self):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=["w ²", "² f", "1 ²", "1 2 ²", "q"]), redirect_stdout(output):
            self.assertEqual(play_solitaire(seed=7, no_colour=True), 0)
        self.assertIn("Use 'w <1-7>' or 'w f'.", output.getvalue())
        self.assertIn("Unknown command.", output.getvalue())
        self.assertIn("Use '<src> <dest>' or '<src> f'.", output.getvalue())
        self.assertIn("Count must be a number.", output.getvalue())


class TestMinesweeper(unittest.TestCase):
    def test_line_mode_rejects_non_ascii_coordinates(self):
        output = io.StringIO()
        with mock.patch("sys.stdin.isatty", return_value=False), mock.patch(
            "builtins.input", side_effect=["r ² 1", "r 1 ²", "r 0 1", "q"]
        ), redirect_stdout(output):
            self.assertEqual(play_minesweeper(no_colour=True), 0)
        self.assertEqual(output.getvalue().count("Use: r <col> <row>"), 2)
        self.assertIn("Invalid cell.", output.getvalue())

    def test_first_click_is_always_safe(self):
        for seed in range(10):
            ms = MinesweeperGame(9, 9, 10, seed=seed)
            ms.reveal(4, 4)
            self.assertFalse(ms.lost)
            self.assertIn((4, 4), ms.revealed)
            self.assertNotIn((4, 4), ms.mines)

    def test_flag_and_win_detection(self):
        ms = MinesweeperGame(4, 4, 2, seed=1)
        ms.mines = {(0, 0), (3, 3)}
        ms.placed = True
        ms.toggle_flag(0, 0)
        self.assertIn((0, 0), ms.flagged)
        for y in range(4):
            for x in range(4):
                if (x, y) not in ms.mines:
                    ms.reveal(x, y)
        self.assertTrue(ms.won)


class TestSnake(unittest.TestCase):
    def test_rapid_turns_cannot_reverse_into_neck(self):
        sn = SnakeEngine(10, 10, seed=42)
        hx, hy = sn.body[0]
        sn.set_direction("up")
        sn.set_direction("left")
        self.assertTrue(sn.step())
        self.assertEqual(sn.body[0], (hx, hy - 1))
        sn.set_direction("left")
        self.assertTrue(sn.step())
        self.assertEqual(sn.body[0], (hx - 1, hy - 1))

    def test_movement_eating_and_wall_collision(self):
        sn = SnakeEngine(10, 10, wrap=False, seed=42)
        hx, hy = sn.body[0]
        sn.food = (hx + 1, hy)
        self.assertTrue(sn.step())
        self.assertEqual(sn.score, 10)
        self.assertEqual(len(sn.body), 4)
        # Reversing directly into neck is ignored.
        sn.set_direction("left")
        self.assertEqual(sn.direction, "right")
        # Hitting a wall kills snake in non-wrap mode.
        while sn.step():
            pass
        self.assertTrue(sn.dead)


class TestBlocks(unittest.TestCase):
    def test_move_rotate_hold_and_line_clear(self):
        bl = BlocksEngine(seed=42)
        self.assertTrue(bl.hold())
        self.assertFalse(bl.hold())  # once per piece
        bl.rotate()
        bl.hard_drop()
        self.assertGreater(bl.score, 0)
        # Fill bottom row except 1 cell and clear it with an I-piece.
        bl.board[-1] = ["I"] * bl.WIDTH
        bl._lock()
        self.assertGreaterEqual(bl.lines, 1)


class Test2048(unittest.TestCase):
    def test_undo_winning_move_restores_win_status_and_random_state(self):
        g = Game2048(seed=42)
        g.grid = [[1024, 1024, 0, 0]] + [[0] * 4 for _ in range(3)]
        self.assertTrue(g.move("left"))
        self.assertTrue(g.won)
        winning_grid = [row[:] for row in g.grid]
        self.assertTrue(g.undo())
        self.assertFalse(g.won)
        self.assertEqual(g.grid[0], [1024, 1024, 0, 0])
        self.assertFalse(g.undo())
        self.assertTrue(g.move("left"))
        self.assertTrue(g.won)
        self.assertEqual(g.grid, winning_grid)

    def test_merge_and_undo(self):
        g = Game2048(size=4, seed=42)
        g.grid = [
            [2, 2, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
        self.assertTrue(g.move("left"))
        self.assertEqual(g.grid[0][0], 4)
        self.assertEqual(g.score, 4)
        self.assertTrue(g.undo())
        self.assertEqual(g.score, 0)
        self.assertEqual(g.grid[0][:2], [2, 2])


if __name__ == "__main__":
    unittest.main()
