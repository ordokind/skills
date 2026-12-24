"""Offline profile selection checks using a synthetic Chrome data directory."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/operate-chrome/scripts/profile_binding.py"


class ProfileBinding(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "Profile 1"
        self.path.mkdir()
        self.record = self.root / "local.json"
        self.state = self.root / "Local State"
        self.original = json.dumps({"profile": {"last_used": "Default", "info_cache": {
            "Profile 1": {"name": "Demo · Agent", "user_name": "hidden"},
            "Default": {"name": "Other"}}}})
        self.state.write_text(self.original)
        prepared = self.call("--prepare", self.path)
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        self.assertNotIn("hidden", prepared.stdout)
        self.record.write_text(prepared.stdout, encoding="utf-8")

    def call(self, *args, project="demo"):
        return subprocess.run([sys.executable, "-B", SCRIPT, "--project", project,
                               "--user-data-dir", self.root, *args],
                              capture_output=True, text=True, encoding="utf-8", check=False)

    def reject(self, *args, **kwargs):
        result = self.call(*args, **kwargs)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Profile unverified", result.stderr)

    def test_match_ignores_last_used_and_keeps_state(self):
        result = self.call("--check", self.record)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["directory"], self.path.name)
        self.assertEqual(self.state.read_text(), self.original)
        self.assertNotIn("hidden", result.stdout)

    def test_missing_or_unreadable_record(self):
        self.reject("--check", self.root / "absent")
        self.record.write_text("{")
        self.reject("--check", self.record)

    def test_wrong_project_path_or_directory(self):
        self.reject("--check", self.record, project="another")
        self.reject("--prepare", self.root / "other" / self.path.name)
        for field in ["profile_path", "directory", "directory_id", "display_name"]:
            old = json.loads(self.record.read_text(encoding="utf-8"))
            self.record.write_text(json.dumps({**old, field: "../Default"}))
            self.reject("--check", self.record)
            self.record.write_text(json.dumps(old))

    def test_renamed_or_unregistered(self):
        self.state.write_text(self.original.replace("Demo", "Changed"))
        self.reject("--check", self.record)
        self.state.write_text("{}")
        self.reject("--check", self.record)

    def test_missing_redirected_or_replaced_directory(self):
        old = self.path.rename(self.root / "old")
        self.reject("--check", self.record)
        try:
            self.path.symlink_to(old, target_is_directory=True)
        except OSError as exc:
            if getattr(exc, "winerror", None) != 1314:
                raise
        else:
            self.reject("--check", self.record)
            self.path.unlink()
        self.path.mkdir()
        self.reject("--check", self.record)
