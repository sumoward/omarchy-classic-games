import json
import os
import pty
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestLaunchScript(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.repo = root / "suite with 'quotes' and $ signs; [brackets]"
        self.script = self.repo / "scripts/launch.sh"
        self.script.parent.mkdir(parents=True)
        source = Path(__file__).resolve().parents[1] / "scripts/launch.sh"
        shutil.copy2(source, self.script)
        self.bin = root / "bin"
        self.bin.mkdir()
        for tool in ("bash", "dirname"):
            (self.bin / tool).symlink_to(shutil.which(tool))
        self.terminal_log = root / "terminal.json"
        self.python_log = root / "python.json"
        self.python = self._executable(root / "python 'custom' $bin; [v]", """
import json, os, sys
with open(os.environ["PYTHON_LOG"], "w") as stream:
    json.dump([os.environ["PYTHONPATH"], sys.argv[1:]], stream)
""")
        self.env = {
            **os.environ,
            "PATH": str(self.bin),
            "PYTHONPATH": str(root / "existing"),
            "PYTHON_BIN": str(self.python),
            "TERMINAL": "",
            "TERMINAL_LOG": str(self.terminal_log),
            "PYTHON_LOG": str(self.python_log),
        }
        self.args = ["value with space", "apostrophe's", "$value; [literal]"]

    def _executable(self, path, body):
        path.write_text(f"#!{sys.executable}\n{body}", encoding="utf-8")
        path.chmod(0o755)
        return path

    def _fake_terminal(self, name):
        return self._executable(self.bin / name, """
import json, os, sys
args = sys.argv[1:]
with open(os.environ["TERMINAL_LOG"], "w") as stream:
    json.dump(args, stream)
command = args[2:] if args[0] == "start" else args[1:]
os.execvp(command[0], command)
""")

    def _python_invocation(self):
        return json.loads(self.python_log.read_text(encoding="utf-8"))

    def test_no_tty_dispatch_preserves_paths_and_arguments(self):
        for terminal, prefix in (("wezterm", ["start", "--"]), ("alacritty", ["-e"]), ("gnome-terminal", ["--"])):
            with self.subTest(terminal=terminal):
                env = {**self.env, "TERMINAL": str(self._fake_terminal(terminal))}
                result = subprocess.run(
                    [self.script, *self.args], input="\n", capture_output=True, text=True, env=env, timeout=5
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                terminal_args = json.loads(self.terminal_log.read_text(encoding="utf-8"))
                self.assertEqual(terminal_args[:len(prefix)], prefix)
                self.assertEqual(terminal_args[len(prefix) + 3:], ["--", str(self.repo), str(self.python), *self.args])
                self.assertEqual(
                    self._python_invocation(),
                    [str(self.repo / "src"), ["-m", "omarchy_classic_games.launcher", *self.args]],
                )

    def test_tty_runs_python_directly(self):
        self._fake_terminal("alacritty")
        master, slave = pty.openpty()
        try:
            result = subprocess.run(
                [self.script, *self.args], stdin=slave, stdout=slave, stderr=subprocess.PIPE, env=self.env, timeout=5
            )
        finally:
            os.close(master)
            os.close(slave)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.terminal_log.exists())
        self.assertEqual(
            self._python_invocation(),
            [f"{self.repo / 'src'}:{self.env['PYTHONPATH']}", ["-m", "omarchy_classic_games.launcher", *self.args]],
        )

    def test_foot_requires_explicit_or_default_wayland_display(self):
        foot = self._executable(self.bin / "foot", "raise SystemExit(42)")
        self._fake_terminal("konsole")
        runtime_dir = self.bin.parent
        env = {**self.env, "XDG_RUNTIME_DIR": str(runtime_dir)}
        env.pop("WAYLAND_DISPLAY", None)
        for settings, expected in (
            ({}, 0),
            ({"TERMINAL": str(foot), "WAYLAND_DISPLAY": ""}, 0),
            ({"WAYLAND_DISPLAY": "wayland-1"}, 42),
        ):
            with self.subTest(settings=settings):
                result = subprocess.run(
                    [self.script], input="", capture_output=True, text=True, env={**env, **settings}, timeout=5
                )
                self.assertEqual(result.returncode, expected, result.stderr)
        self.assertEqual(self._python_invocation()[1], ["-m", "omarchy_classic_games.launcher"])

        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as display:
            display.bind(str(runtime_dir / "wayland-0"))
            display.listen()
            for settings, expected in (({}, 42), ({"WAYLAND_DISPLAY": ""}, 0)):
                with self.subTest(default_socket=True, settings=settings):
                    result = subprocess.run(
                        [self.script], input="", capture_output=True, text=True, env={**env, **settings}, timeout=5
                    )
                    self.assertEqual(result.returncode, expected, result.stderr)

    def test_headless_option_does_not_require_a_terminal(self):
        result = subprocess.run(
            [self.script, "--list"], input="", capture_output=True, text=True, env=self.env, timeout=5
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.terminal_log.exists())
        self.assertEqual(self._python_invocation()[1], ["-m", "omarchy_classic_games.launcher", "--list"])

    def test_no_terminal_reports_error(self):
        result = subprocess.run(
            [self.script], input="", capture_output=True, text=True, env=self.env, timeout=5
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("no terminal emulator found", result.stderr)
        self.assertFalse(self.python_log.exists())
