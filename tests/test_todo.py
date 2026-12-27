import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from todo import save_tasks


SCRIPT = Path(__file__).resolve().parents[1] / "todo.py"


class TodoTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.data_file = Path(self.directory.name) / "tasks.json"

    def run_command(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--file", str(self.data_file), *args],
            capture_output=True,
            text=True,
        )

    def test_add_list_done_and_remove(self):
        self.assertEqual(self.run_command("list").stdout.strip(), "No tasks yet.")
        self.assertEqual(self.run_command("add", "Buy milk").returncode, 0)
        self.assertEqual(self.run_command("add", "Read a book").returncode, 0)
        self.assertEqual(self.run_command("list").stdout.strip(), "1. [ ] Buy milk\n2. [ ] Read a book")
        self.assertEqual(self.run_command("done", "1").returncode, 0)
        self.assertEqual(self.run_command("list").stdout.strip(), "1. [x] Buy milk\n2. [ ] Read a book")
        self.assertEqual(self.run_command("remove", "1").returncode, 0)
        self.assertEqual(self.run_command("list").stdout.strip(), "2. [ ] Read a book")
        self.assertEqual(json.loads(self.data_file.read_text()), [
            {"id": 2, "title": "Read a book", "done": False}
        ])

    def test_invalid_task_id_does_not_change_data(self):
        self.run_command("add", "Keep this task")
        before = self.data_file.read_text()
        result = self.run_command("done", "99")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("task 99 not found", result.stderr)
        self.assertEqual(self.data_file.read_text(), before)

    def test_empty_description_is_rejected(self):
        result = self.run_command("add", "  ")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.data_file.exists())

    def test_invalid_json_is_reported(self):
        self.data_file.write_text("not json")
        result = self.run_command("list")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cannot read tasks", result.stderr)

    def test_wrong_json_structure_is_reported(self):
        for data in ('{"tasks": []}', '[{"id": 1}]'):
            with self.subTest(data=data):
                self.data_file.write_text(data)
                result = self.run_command("list")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("invalid task file format", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_missing_parent_cannot_overwrite_existing_file(self):
        self.data_file.write_text('[{"id": 1, "title": "Keep", "done": false}]')
        original = self.data_file.read_text()
        invalid_path = Path(self.directory.name) / "missing" / ".." / "tasks.json"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--file", str(invalid_path), "add", "New"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("task directory does not exist", result.stderr)
        self.assertEqual(self.data_file.read_text(), original)

    def test_save_follows_symlink_and_preserves_permissions(self):
        target = Path(self.directory.name) / "actual.json"
        target.write_text("[]")
        os.chmod(target, 0o644)
        self.data_file.symlink_to(target)
        result = self.run_command("add", "Buy milk")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.data_file.is_symlink())
        self.assertEqual(json.loads(target.read_text())[0]["title"], "Buy milk")
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o644)

    def test_failed_write_preserves_existing_tasks(self):
        original = '[{"id": 1, "title": "Keep", "done": false}]\n'
        self.data_file.write_text(original)

        def interrupted_write(tasks, output, **kwargs):
            output.write("partial data")
            raise OSError("disk full")

        with patch("todo.json.dump", side_effect=interrupted_write):
            with self.assertRaisesRegex(OSError, "disk full"):
                save_tasks(self.data_file, [])
        self.assertEqual(self.data_file.read_text(), original)
        self.assertEqual(list(Path(self.directory.name).iterdir()), [self.data_file])


if __name__ == "__main__":
    unittest.main()
