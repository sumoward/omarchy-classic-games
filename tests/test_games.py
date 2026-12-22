import sys
import unittest

sys.path.insert(0, "src")

from omarchy_classic_games.games.blocks import BlocksEngine
from omarchy_classic_games.games.game2048 import Game2048
from omarchy_classic_games.games.minesweeper import MinesweeperGame
from omarchy_classic_games.games.snake import SnakeEngine
from omarchy_classic_games.games.solitaire import Card, KlondikeGame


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


class TestMinesweeper(unittest.TestCase):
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
