import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, "src")

from omarchy_classic_games.scores import default_scores_path, load_scores, record_best


class TestScores(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "scores.json"

    def test_load_preserves_valid_scores_from_partly_invalid_json_object(self):
        self.path.write_text(
            '{"snake": 90, "minesweeper_beginner": 0, "blocks": true, "2048": "120", '
            '"invalid": [], "null": null, "inf": Infinity, "minus_inf": -Infinity, '
            '"nan": NaN, "exponent": 1e999, "fraction": 1.5}',
            encoding="utf-8",
        )
        self.assertEqual(load_scores(self.path), {"snake": 90, "minesweeper_beginner": 0})

    def test_missing_or_invalid_score_file_is_empty(self):
        self.assertEqual(load_scores(self.path), {})
        for content in ("not json", "[]"):
            with self.subTest(content=content):
                self.path.write_text(content, encoding="utf-8")
                self.assertEqual(load_scores(self.path), {})

    def test_best_is_replaced_atomically_within_same_directory(self):
        record_best("snake", 40, path=self.path)
        replace = os.replace

        def check_then_replace(source, target):
            self.assertEqual(source.parent, target.parent)
            self.assertNotEqual(source, target)
            self.assertEqual(load_scores(target), {"snake": 40})
            self.assertEqual(json.loads(source.read_text(encoding="utf-8")), {"snake": 90})
            replace(source, target)

        with mock.patch("omarchy_classic_games.scores.os.replace", side_effect=check_then_replace) as swap:
            self.assertEqual(record_best("snake", 90, path=self.path), 90)
        swap.assert_called_once()
        self.assertEqual(load_scores(self.path), {"snake": 90})
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_failed_replace_preserves_old_scores_and_removes_temp_file(self):
        record_best("snake", 40, path=self.path)
        with mock.patch("omarchy_classic_games.scores.os.replace", side_effect=OSError("blocked")):
            self.assertEqual(record_best("snake", 90, path=self.path), 90)
        self.assertEqual(load_scores(self.path), {"snake": 40})
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_record_best_preserves_existing_file_permissions(self):
        record_best("snake", 40, path=self.path)
        self.path.chmod(0o664)
        self.assertEqual(record_best("snake", 90, path=self.path), 90)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o664)
        self.assertEqual(load_scores(self.path), {"snake": 90})

    def test_record_best_replaces_symlink_target_not_link(self):
        relative_target = Path("shared/saved.json")
        target = self.path.parent / relative_target
        self.path.symlink_to(relative_target)
        self.assertEqual(record_best("snake", 40, path=self.path), 40)
        self.assertEqual(record_best("snake", 90, path=self.path), 90)
        self.assertEqual(self.path.readlink(), relative_target)
        self.assertEqual(load_scores(target), {"snake": 90})
        self.assertEqual(list(target.parent.iterdir()), [target])

    def test_unresolvable_symlink_is_not_replaced(self):
        self.path.symlink_to(self.path.name)
        self.assertEqual(record_best("snake", 90, path=self.path), 90)
        self.assertEqual(self.path.readlink(), Path(self.path.name))

    def test_default_scores_respects_xdg_data_home(self):
        with mock.patch.dict(os.environ, {"XDG_DATA_HOME": str(self.path.parent)}):
            self.assertEqual(default_scores_path(), self.path.parent / "omarchy-classic-games/scores.json")
            self.assertEqual(record_best("snake", 90), 90)
            self.assertEqual(load_scores(), {"snake": 90})
        with mock.patch.dict(os.environ, {"XDG_DATA_HOME": ""}), mock.patch(
            "omarchy_classic_games.scores.Path.home", return_value=self.path.parent
        ):
            self.assertEqual(default_scores_path(), self.path.parent / ".local/share/omarchy-classic-games/scores.json")
