import io
import os
import pty
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, "src")

from omarchy_classic_games.games._terminal import run_arcade


class TestArcadeTerminal(unittest.TestCase):
    env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")}
    games = ("snake", "blocks")

    def test_redirected_stdin_reports_missing_terminal(self):
        for game in self.games:
            with self.subTest(game=game):
                result = subprocess.run(
                    [sys.executable, "-m", "omarchy_classic_games.launcher", game],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    env={**self.env, "TERM": "xterm"},
                    timeout=5,
                )
                self.assert_terminal_error(result)

    def _run_pty(self, game, term):
        master, slave = pty.openpty()
        try:
            os.write(master, b"q\n")
            return subprocess.run(
                [sys.executable, "-m", "omarchy_classic_games.launcher", game],
                stdin=slave,
                stdout=slave,
                stderr=subprocess.PIPE,
                text=True,
                env={**self.env, "TERM": term},
                timeout=5,
            )
        finally:
            os.close(master)
            os.close(slave)

    def test_dumb_pty_reports_missing_terminal(self):
        for game in self.games:
            with self.subTest(game=game):
                self.assert_terminal_error(self._run_pty(game, "dumb"))

    def test_interactive_pty_can_quit(self):
        for game in self.games:
            with self.subTest(game=game):
                result = self._run_pty(game, "xterm")
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_native_windows_console_can_run_without_term(self):
        import curses

        for platform, environ, result in (("nt", {}, 0), ("posix", {}, 1), ("nt", {"TERM": "dumb"}, 1)):
            with self.subTest(platform=platform, environ=environ):
                with mock.patch(
                    "omarchy_classic_games.games._terminal.os", SimpleNamespace(name=platform, environ=environ)
                ), mock.patch("sys.stdin.isatty", return_value=True), mock.patch(
                    "sys.stdout.isatty", return_value=True
                ), mock.patch.object(curses, "wrapper") as wrapper, redirect_stderr(io.StringIO()):
                    self.assertEqual(run_arcade("Arcade", mock.Mock()), result)
                self.assertEqual(wrapper.call_count, 1 if result == 0 else 0)

    def test_only_cursor_visibility_is_optional(self):
        import curses

        callback = mock.Mock()
        screen = mock.Mock()
        error = curses.error("terminal capability unavailable")
        with mock.patch.dict(os.environ, {"TERM": "xterm"}), mock.patch("sys.stdin.isatty", return_value=True), mock.patch(
            "sys.stdout.isatty", return_value=True
        ), mock.patch.object(curses, "curs_set", side_effect=error), mock.patch.object(
            curses, "wrapper", side_effect=lambda func: func(screen)
        ) as wrapper, redirect_stderr(io.StringIO()) as stderr:
            self.assertEqual(run_arcade("Arcade", callback), 0)
            callback.assert_called_once_with(screen, curses)
            wrapper.side_effect = error
            self.assertEqual(run_arcade("Arcade", callback), 1)
            self.assertIn("requires an interactive terminal with curses support", stderr.getvalue())

    def assert_terminal_error(self, result):
        self.assertEqual(result.returncode, 1)
        self.assertIn("requires an interactive terminal with curses support", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
