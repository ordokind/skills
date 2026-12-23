"""Offline Android control tests. No commands reach the host ADB server."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/operate-android/scripts/android_control.py"
spec = importlib.util.spec_from_file_location("android_control", SCRIPT)
control = importlib.util.module_from_spec(spec)
spec.loader.exec_module(control)

UI = b'<hierarchy><node package="demo" text="search" bounds="[2,4][10,20]" clickable="true"/></hierarchy>'
PNG = b"\x89PNG\r\n\x1a\n" + bytes(8) + (100).to_bytes(4, "big") * 2


class AndroidTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.ui = UI
        self.png = PNG
        self.inputs = []

    def adb(self, *args):
        if args == ("devices",):
            return b"List of devices attached\nusb device\n"
        self.assertEqual(args[:2], ("-s", "usb"))
        if args[2] == "exec-out":
            return self.png if args[3] == "screencap" else self.ui
        self.inputs.append(args[2:])
        return b""

    def cli(self, *args):
        result = io.StringIO()
        with patch.object(sys, "argv", ["ctl", "--json", "--serial", "usb", *args]), \
             patch.object(control, "adb", self.adb), patch.object(control.time, "sleep"), \
             patch.object(tempfile, "gettempdir", return_value=str(self.root)), redirect_stdout(result):
            control.main()
        return json.loads(result.getvalue())

    def test_select(self):
        for rows in (b"", b"A offline", b"A unauthorized", b"A device\nB device"):
            with self.assertRaises(ValueError):
                control.select(b"List\n" + rows, None)
        self.assertEqual(control.select(b"List\nA device\nB device", "B"), "B")

    def test_click_and_readback(self):
        self.assertEqual(self.cli("snapshot")["items"][0]["ref"], "e1")
        self.assertEqual(self.cli("tap", "e1")["app"], "demo")
        self.assertEqual(self.inputs, [("shell", "input", "tap", "6", "12")])

    def test_stale_and_cross_session(self):
        self.cli("snapshot")
        with self.assertRaises(ValueError):
            self.cli("--session", "other", "tap", "e1")
        self.ui = UI.replace(b"search", b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.cli("tap", "e1")
        self.assertFalse(self.inputs)

    def test_empty_and_password(self):
        for data in (b"", b"<hierarchy></hierarchy>"):
            with self.assertRaises(ValueError):
                control.parse(data)
        self.ui = UI.replace(b'clickable=', b'password="true" focused="true" class="EditText" clickable=')
        self.assertNotIn("search", str(self.cli("snapshot")))
        with self.assertRaises(ValueError):
            self.cli("text", "123")
        self.assertFalse(self.inputs)

    def test_screenshot_bound_to_frame(self):
        path = str(self.root / "frame.png")
        self.cli("screenshot", path)
        with self.assertRaises(FileExistsError):
            self.cli("screenshot", path)
        self.png += b"x"
        with self.assertRaises(ValueError):
            self.cli("point", "10", "20")
        self.assertFalse(self.inputs)
        self.cli("screenshot", path + ".new")
        self.cli("point", "10", "20")
        self.assertEqual(self.inputs[-1][-2:], ("10", "20"))

    def test_text_and_swipe(self):
        self.ui = UI.replace(b'clickable=', b'focused="true" class="EditText" clickable=')
        self.cli("snapshot")
        self.cli("text", "A 1")
        self.assertEqual(self.inputs[-1][-1], "A%s1")
        with self.assertRaises(ValueError):
            self.cli("text", "A;echo")
        self.cli("swipe", "up")
        self.assertEqual(self.inputs[-1][2:], ("swipe", "50", "75", "50", "25", "450"))

    def test_inventory_hides_identifiers(self):
        self.assertEqual(self.cli("check"), dict(total=1, online=1, unauthorized=0, offline=0))
        self.assertFalse(self.inputs)

    def test_limit_applies_to_tap(self):
        self.ui = UI.replace(b"</hierarchy>", b'<node text="hidden" bounds="[1,2][4,8]"/></hierarchy>')
        self.cli("--limit", "1", "snapshot")
        with self.assertRaisesRegex(ValueError, "Unknown ref"):
            self.cli("--limit", "1", "tap", "e2")
        self.assertFalse(self.inputs)
