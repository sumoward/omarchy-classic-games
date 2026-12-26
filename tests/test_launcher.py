import io
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, "src")

from omarchy_classic_games.launcher import GAMES, INSTALL, find, launch, main, menu, status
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

    def test_find_requires_executable_local_and_plugin_launchers(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            local = home / ".local/bin/omarchy-hangman"
            plugin = home / ".config/omarchy/plugins/io.github.sumoward.hangman/scripts/launch.sh"
            for path in (local, plugin):
                path.parent.mkdir(parents=True)
                path.touch()
                path.chmod(0o644)
            with mock.patch("pathlib.Path.home", return_value=home), mock.patch(
                "omarchy_classic_games.launcher.shutil.which", return_value=None
            ), mock.patch("omarchy_classic_games.launcher.__file__", str(home / "suite/src/package/launcher.py")):
                self.assertIsNone(find("omarchy-hangman"))
                plugin.chmod(0o755)
                self.assertEqual(find("omarchy-hangman"), str(plugin))
                local.chmod(0o755)
                self.assertEqual(find("omarchy-hangman"), str(local))

    def test_find_requires_sibling_source_entry_points(self):
        entries = {
            "omarchy-hangman": ("omarchy-hangman", "omarchy_hangman/__main__.py"),
            "omarchy-rogue": ("omarchy-ascii-roguelike", "omarchy_rogue.py"),
            "away-team-mud": ("omarchy-away-team-mud", "src/away_team_mud/__main__.py"),
        }
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with mock.patch("pathlib.Path.home", return_value=base), mock.patch(
                "omarchy_classic_games.launcher.shutil.which", return_value=None
            ), mock.patch("omarchy_classic_games.launcher.__file__", str(base / "suite/src/package/launcher.py")):
                for command, (repo, entry) in entries.items():
                    with self.subTest(command=command):
                        path = base / repo / entry
                        path.parent.mkdir(parents=True)
                        self.assertIsNone(find(command))
                        path.touch()
                        self.assertEqual(find(command), f"sibling:{base / repo}")

    def test_launch_handles_process_errors_and_menu_continue(self):
        output = io.StringIO()
        target = "/fake/bin/omarchy-hangman"
        with mock.patch("omarchy_classic_games.launcher.find", return_value=target), mock.patch(
            "omarchy_classic_games.launcher.subprocess.call", side_effect=PermissionError("permission denied")
        ) as run, mock.patch("builtins.input", side_effect=["hangman", "q"]), redirect_stdout(output), redirect_stderr(output):
            self.assertEqual(menu(no_colour=True), 0)
        run.assert_called_once_with([target])
        self.assertIn("Could not launch Hangman: permission denied", output.getvalue())
        self.assertIn("Goodbye!", output.getvalue())

    def test_launch_passes_arguments_for_gui_and_sibling(self):
        with redirect_stdout(io.StringIO()), mock.patch(
            "omarchy_classic_games.launcher.shutil.which", side_effect={"aisleriot": "/fake/bin/aisleriot"}.get
        ), mock.patch("omarchy_classic_games.launcher.subprocess.call", return_value=7) as run:
            self.assertEqual(launch("solitaire", gui=True), 7)
            run.assert_called_once_with(["/fake/bin/aisleriot"])
        with redirect_stdout(io.StringIO()), mock.patch(
            "omarchy_classic_games.launcher.find", return_value="sibling:/fake/MUD folder"
        ), mock.patch("omarchy_classic_games.launcher.subprocess.call", return_value=0) as run:
            self.assertEqual(launch("mud"), 0)
            args, kwargs = run.call_args
            self.assertEqual(args, ([sys.executable, "-m", "away_team_mud"],))
            self.assertEqual(kwargs["cwd"], "/fake/MUD folder")
            self.assertEqual(Path(kwargs["env"]["PYTHONPATH"].split(":")[0]), Path("/fake/MUD folder/src"))

    def test_aisleriot_prefers_sol_and_checks_usr_games(self):
        for candidates, expected in (
            ({"sol": "/fake/bin/sol", "/usr/games/sol": "/usr/games/sol", "aisleriot": "/fake/bin/aisleriot"},
             "/fake/bin/sol"),
            ({"/usr/games/sol": "/usr/games/sol", "aisleriot": "/fake/bin/aisleriot"}, "/usr/games/sol"),
        ):
            with self.subTest(expected=expected), redirect_stdout(io.StringIO()), mock.patch(
                "omarchy_classic_games.launcher.shutil.which", side_effect=candidates.get
            ), mock.patch("omarchy_classic_games.launcher.subprocess.call", return_value=0) as run:
                self.assertEqual(launch("solitaire", gui=True), 0)
                run.assert_called_once_with([expected])

    def test_missing_aisleriot_uses_package_install_hint(self):
        output = io.StringIO()
        with redirect_stdout(output), mock.patch(
            "omarchy_classic_games.launcher.shutil.which", return_value=None
        ), mock.patch("omarchy_classic_games.launcher.subprocess.call") as run:
            self.assertEqual(launch("solitaire", gui=True), 1)
        run.assert_not_called()
        self.assertIn("sudo pacman -Syu aisleriot", output.getvalue())

    def test_menu_descriptions_use_default_foreground(self):
        output = io.StringIO()
        with mock.patch("builtins.input", return_value="q"), mock.patch(
            "omarchy_classic_games.launcher.should_colour", return_value=True
        ), redirect_stdout(output):
            self.assertEqual(menu(), 0)
        for _, _, _, _, blurb in GAMES:
            self.assertRegex(output.getvalue(), re.escape("]\033[0m") + r" +" + re.escape(blurb) + "\n")

    def test_menu_handles_eof_cleanly(self):
        buf = io.StringIO()
        with mock.patch("builtins.input", side_effect=EOFError), redirect_stdout(buf):
            self.assertEqual(menu(no_colour=True), 0)

    def test_menu_rejects_non_ascii_numbers(self):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=["²", "q"]), redirect_stdout(output):
            self.assertEqual(menu(no_colour=True), 0)
        self.assertIn("Unknown game: ²", output.getvalue())
        self.assertIn("Goodbye!", output.getvalue())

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
