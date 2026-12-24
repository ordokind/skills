"""Run locally on each desktop with Python 3.10+. No real Chrome data needed."""
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from multiprocessing.connection import Client, Listener
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/operate-chrome/scripts"))
import chrome_platform as desktop
import chrome_agent_session as session
import chrome_cdp_bridge as bridge
import chrome_pipe


class Desktop(unittest.TestCase):
    def test_profile_roots(self):
        home = Path("Test User")
        env = {"LOCALAPPDATA": "Local Data", "ProgramFiles": "Program Files"}
        roots, bins, cache = desktop.desktop_paths("win32", home, env)
        self.assertEqual(roots[0], Path("Local Data/Google/Chrome/User Data"))
        self.assertEqual(cache, Path("Local Data/operate-chrome"))
        self.assertEqual(Path(bins[0]), Path("Program Files/Google/Chrome/Application/chrome.exe"))
        roots, bins, cache = desktop.desktop_paths("darwin", home, {})
        self.assertEqual(roots[0], home / "Library/Application Support/Google/Chrome")
        self.assertEqual(Path(bins[1]), home / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        self.assertEqual(cache, home / "Library/Caches/operate-chrome")
        roots, _, _ = desktop.desktop_paths("linux", home, {"XDG_CONFIG_HOME": "Custom"})
        self.assertEqual(roots[0], Path("Custom/google-chrome"))

    def test_custom_binary(self):
        with patch.dict(os.environ, OPERATE_CHROME_BIN=sys.executable):
            self.assertEqual(session.detect_chrome(), sys.executable)
        with patch.dict(os.environ, OPERATE_CHROME_BIN="relative.exe"):
            with self.assertRaises(SystemExit):
                session.detect_chrome()

    def test_open_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "临时 Chrome"
            (root / "Profile 8").mkdir(parents=True)
            args = session.build_parser().parse_args([
                "--user-data-dir", str(root), "open", "--directory", "Profile 8", "--dry-run"])
            with patch.object(session, "chrome_main_pids", return_value=[]), \
                    patch.object(session, "chrome_bin", return_value="Chrome"), \
                    patch.object(session, "emit") as emit, patch.object(session.subprocess, "Popen") as popen:
                self.assertEqual(session.cmd_open(args), 0)
                popen.assert_not_called()
                self.assertTrue(emit.call_args.args[0]["profile_exists"])

    def test_native_probes(self):
        with patch.dict(os.environ, SystemRoot="Windows"), patch.object(desktop, "probe") as probe:
            for windows, row in [(True, "TCP 127.0.0.1:9222 0.0.0.0:0 LISTENING 123"),
                                 (False, "tcp4 0 0 127.0.0.1.9222 *.* LISTEN")]:
                with patch.object(desktop, "WINDOWS", windows):
                    probe.return_value = row
                    self.assertTrue(desktop.native_listener(9222))
                    self.assertFalse(desktop.native_listener(922))
                    probe.return_value = None
                    self.assertIsNone(desktop.native_listener(9222))
                    probe.return_value = "123\n456\n"
                    self.assertEqual(desktop.native_pids(), [123, 456])

    def test_native_pid(self):
        self.assertTrue(desktop.pid_alive(os.getpid()))
        self.assertFalse(desktop.pid_alive(-1))
        self.assertFalse(desktop.pid_alive(None))

    def test_argv(self):
        root = Path("测试 测试/User Data")
        url = "https://example.org/?a=1&b=2"
        cmd = session.build_open_command(root, "Profile 3", url, "Chrome App")
        self.assertEqual(cmd, ["Chrome App", f"--user-data-dir={root}", "--profile-directory=Profile 3", url])
        with self.assertRaises(SystemExit):
            session.build_open_command(root, "Default", "--headless", "Chrome App")

    def test_authenticated_transport(self):
        # Exercise the Windows protocol on every OS. Only the OS pipe endpoint
        # is substituted on POSIX, using real stdlib authentication.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sock"
            stop = threading.Event()
            if not desktop.WINDOWS:
                def listen(address, family, authkey):
                    self.server = Listener(("127.0.0.1", 0), family="AF_INET", authkey=authkey)
                    return self.server

                def connect(address, family, authkey):
                    return Client(self.server.address, family="AF_INET", authkey=authkey)

                for name, func in (("Listener", listen), ("Client", connect)):
                    mock = patch.object(chrome_pipe, name, func)
                    mock.start()
                    self.addCleanup(mock.stop)
            def handle(data):
                if data.get("stop"):
                    stop.set()
                return data
            key = chrome_pipe.start_listener(path, stop, handle)
            self.assertEqual(path.read_bytes(), key)
            if not desktop.WINDOWS:
                path.write_bytes(os.urandom(32))
                with self.assertRaises(OSError):
                    chrome_pipe.request(path, {}, 2)
                path.write_bytes(key)
            for message in [{"text": "你好"}, {"stop": True}]:
                self.assertEqual(chrome_pipe.request(path, message, 2), message)
            self.assertTrue(stop.is_set())

    def test_daemon_ipc(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(bridge, "PREFERRED_CACHE_DIR", Path(tmp)):
            daemon = bridge.BridgeDaemon("Default", "test-desktop", Path(tmp), 1)
            self.assertEqual(json.loads(daemon.state_path.read_text())["pid"], os.getpid())
            if desktop.WINDOWS:
                chrome_pipe.start_listener(daemon.sock_path, daemon.stop_event, daemon.handle_request)
            else:
                thread = threading.Thread(target=daemon._unix_server_loop, daemon=True)
                thread.start()
                for _ in range(100):
                    if daemon.sock_path.exists():
                        break
                    time.sleep(.01)
            try:
                self.assertTrue(bridge.send_request(daemon.sock_path, {"op": "ping"})["ok"])
                self.assertTrue(bridge.send_request(daemon.sock_path, {"op": "stop"})["ok"])
            finally:
                daemon.stop_event.set()
                if not desktop.WINDOWS:
                    thread.join(2)
