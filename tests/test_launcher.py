import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, "src")

from omarchy_classic_games.launcher import GAMES, INSTALL, main, menu, status
from omarchy_classic_games.scores import load_scores, record_best


class TestLauncher(unittest.TestCase):
    def test_games_catalog_and_wrappers(self):
        keys = [g[0] for g in GAMES]
        for expected in ("hangman", "roguelike", "mud", "solitaire", "minesweeper", "snake", "blocks", "2048"):
            self.assertIn(expected, keys)
        self.assertIn("aisleriot", INSTALL)
        self.assertIn("gnome-mines", INSTALL)

    def test_demo_and_selftest(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["--demo"]), 0)
            self.assertEqual(main(["--selftest"]), 0)
        self.assertIn("demo ok", buf.getvalue())
        self.assertIn("selftest: PASS", buf.getvalue())

    def test_status_rows_and_builtins_ready(self):
        rows = status()
        self.assertEqual(len(rows), len(GAMES))
        by_key = {row[0]: row[3] for row in rows}
        for builtin_key in ("solitaire", "minesweeper", "snake", "blocks", "2048"):
            self.assertEqual(by_key[builtin_key], "builtin")

    def test_menu_handles_eof_cleanly(self):
        buf = io.StringIO()
        with mock.patch("builtins.input", side_effect=EOFError), redirect_stdout(buf):
            self.assertEqual(menu(no_colour=True), 0)

    def test_scores_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            self.assertEqual(record_best("snake", 40, path=path), 40)
            self.assertEqual(record_best("snake", 20, path=path), 40)
            self.assertEqual(record_best("snake", 90, path=path), 90)
            self.assertEqual(record_best("minesweeper_beginner", 35, lower_is_better=True, path=path), 35)
            self.assertEqual(record_best("minesweeper_beginner", 22, lower_is_better=True, path=path), 22)
            saved = load_scores(path)
            self.assertEqual(saved["snake"], 90)
            self.assertEqual(saved["minesweeper_beginner"], 22)


if __name__ == "__main__":
    unittest.main()
