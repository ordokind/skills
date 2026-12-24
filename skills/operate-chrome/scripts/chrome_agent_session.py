#!/usr/bin/env python3
"""Inspect local Chrome state, plan persistent attach sessions, and open a chosen profile."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import chrome_platform as desktop

DEFAULT_USER_DATA_DIR = desktop.ROOTS[0]
PREFERRED_BRIDGE_CACHE_DIR = desktop.CACHE
LEGACY_BRIDGE_CACHE_DIR = Path.home() / ".cache" / "chrome-profile-lookup"
CHROME_BINARY_NAMES = desktop.BINARIES
AGENT_BROWSER_BINARY_NAMES = ("agent-browser",)
PROFILE_DIR_RE = re.compile(r"^(?:Default|Profile [1-9]\d*)$")
SESSION_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def _semver_key(path: Path) -> tuple[int, int, int, str]:
    # Expects .../node/vX.Y.Z/bin
    version_name = path.parent.name
    match = SEMVER_RE.match(version_name)
    if match:
        return (int(match.group(1)), int(match.group(2)), int(match.group(3)), version_name)
    return (0, 0, 0, version_name)


def _fallback_bin_dirs() -> list[Path]:
    home = Path.home()
    dirs: list[Path] = [home / ".local" / "bin"]
    nvm_node_dir = home / ".nvm" / "versions" / "node"
    if nvm_node_dir.is_dir():
        candidates = [entry / "bin" for entry in nvm_node_dir.iterdir() if (entry / "bin").is_dir()]
        candidates.sort(key=_semver_key, reverse=True)
        dirs.extend(candidates)
    dirs.extend((Path("/usr/local/bin"), Path("/opt/homebrew/bin")))
    return dirs


def find_binary(names: tuple[str, ...]) -> str | None:
    for name in names:
        if Path(name).is_absolute():
            if Path(name).is_file():
                return name
            continue
        found = shutil.which(name)
        if found:
            return found
    if desktop.WINDOWS:
        return None
    for directory in _fallback_bin_dirs():
        for name in names:
            candidate = directory / name
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
    return None


def detect_chrome() -> str | None:
    override = os.environ.get("OPERATE_CHROME_BIN")
    if not override:
        return find_binary(CHROME_BINARY_NAMES)
    path = Path(override).expanduser()
    if (not path.is_absolute() or not path.is_file() or not os.access(path, os.X_OK)
            or (desktop.WINDOWS and path.suffix.lower() != ".exe")):
        raise SystemExit("OPERATE_CHROME_BIN must be an absolute path to the Chrome executable.")
    return str(path)


def chrome_bin() -> str:
    found = detect_chrome()
    if found:
        return found
    raise SystemExit(
        "Chrome executable not found. Install Google Chrome, then retry. "
        f"Checked: {CHROME_BINARY_NAMES}"
    )


def chrome_main_pids() -> list[int]:
    if not sys.platform.startswith("linux"):
        return desktop.native_pids()
    pids: list[int] = []
    proc = Path("/proc")
    if not proc.is_dir():
        return pids
    for entry in proc.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            raw = (entry / "cmdline").read_bytes()
        except OSError:
            continue
        if not raw:
            continue
        argv0 = raw.split(b"\x00", 1)[0].decode("utf-8", "replace")
        name = Path(argv0).name
        if name not in {
            "chrome",
            "google-chrome",
            "google-chrome-stable",
            "chromium",
            "chromium-browser",
        }:
            continue
        cmd = raw.replace(b"\x00", b" ").decode("utf-8", "replace")
        if "--type=" in cmd or "crashpad" in cmd:
            continue
        pids.append(int(entry.name))
    return sorted(pids)


def is_loopback_port_listening(port: int) -> bool | None:
    """Check /proc/net/tcp{,6} read-only without opening a socket to Chrome."""
    if not sys.platform.startswith("linux"):
        return desktop.native_listener(port)
    hex_port = f"{port:04X}"
    tcp_targets = {f"0100007F:{hex_port}", f"00000000:{hex_port}"}
    tcp6_targets = {
        f"00000000000000000000000001000000:{hex_port}",
        f"00000000000000000000000000000000:{hex_port}",
        f"0000000000000000FFFF00000100007F:{hex_port}",
    }
    for proc_file, targets in (
        (Path("/proc/net/tcp"), tcp_targets),
        (Path("/proc/net/tcp6"), tcp6_targets),
    ):
        if not proc_file.is_file():
            continue
        try:
            lines = proc_file.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines[1:]:
            parts = line.split()
            if len(parts) < 4:
                continue
            local_addr, state = parts[1].upper(), parts[3].upper()
            if state == "0A" and local_addr in targets:
                return True
    return False


def debugging_ready(user_data_dir: Path) -> dict[str, Any]:
    port_file = user_data_dir / "DevToolsActivePort"
    port: int | None = None
    ws_path: str | None = None
    ws_url: str | None = None
    listening = False
    if port_file.is_file():
        lines = port_file.read_text(encoding="utf-8", errors="replace").splitlines()
        if lines and lines[0].strip().isdigit():
            port = int(lines[0].strip())
            listening = is_loopback_port_listening(port)
        if len(lines) >= 2 and lines[1].strip().startswith("/"):
            ws_path = lines[1].strip()
        if port is not None and ws_path:
            ws_url = f"ws://127.0.0.1:{port}{ws_path}"
    return {
        "devtools_active_port_file": port_file.is_file(),
        "debugging_port": port,
        "ws_path": ws_path,
        "ws_url": ws_url,
        "debugging_port_listening": listening,
    }


def list_agent_browser_sessions(agent_browser_bin: str | None) -> list[str]:
    if not agent_browser_bin:
        return []
    try:
        proc = subprocess.run(
            [agent_browser_bin, "session", "list"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    if proc.returncode != 0:
        return []
    sessions: list[str] = []
    for raw_line in proc.stdout.splitlines():
        line = raw_line.strip()
        if not line or line.lower().startswith("no active sessions"):
            continue
        if line.lower().startswith("active sessions"):
            continue
        token = line.lstrip("*-•").strip().split()[0]
        if token and token != "session":
            sessions.append(token)
    return sessions


def resolve_profile(user_data_dir: Path, directory: str) -> Path:
    if not PROFILE_DIR_RE.fullmatch(directory):
        raise SystemExit(
            f"Invalid --directory {directory!r}. "
            "Use 'Default' or 'Profile N' (for example 'Profile 1')."
        )
    return user_data_dir / directory


def default_session_id(directory: str) -> str:
    if directory == "Default":
        return "chrome-default"
    return "chrome-" + directory.lower().replace(" ", "-")


def build_open_command(
    user_data_dir: Path,
    directory: str,
    url: str | None = None,
    executable: str | None = None,
) -> list[str]:
    command = [executable or chrome_bin()]
    if user_data_dir.resolve() != DEFAULT_USER_DATA_DIR.resolve():
        command.append(f"--user-data-dir={user_data_dir}")
    command.append(f"--profile-directory={directory}")
    if url:
        if url.lstrip().startswith("-"):
            raise SystemExit("Chrome flags are not URLs.")
        command.append(url)
    return command


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return
    for key, value in payload.items():
        print(f"{key}: {value}")


_pid_alive = desktop.pid_alive


def bridge_cache_dirs() -> list[Path]:
    dirs = [PREFERRED_BRIDGE_CACHE_DIR]
    if not desktop.WINDOWS and LEGACY_BRIDGE_CACHE_DIR != PREFERRED_BRIDGE_CACHE_DIR:
        dirs.append(LEGACY_BRIDGE_CACHE_DIR)
    return dirs


def list_cdp_bridges() -> list[dict[str, Any]]:
    bridges: list[dict[str, Any]] = []
    seen: set[str] = set()
    for cache_dir in bridge_cache_dirs():
        if not cache_dir.is_dir():
            continue
        for state_file in sorted(cache_dir.glob("*.state.json")):
            try:
                data = json.loads(state_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            session = str(data.get("session") or state_file.name)
            if session in seen:
                continue
            seen.add(session)
            alive = _pid_alive(data.get("pid"))
            state = data.get("state")
            if not alive and state in {"starting", "waiting_allow", "connected"}:
                state = "stale"
            bridges.append(
                {
                    "session": data.get("session"),
                    "directory": data.get("directory"),
                    "state": state,
                    "pid": data.get("pid"),
                    "alive": alive,
                    "connected_at": data.get("connected_at"),
                    "last_error": data.get("last_error"),
                }
            )
    return bridges


def cmd_status(args: argparse.Namespace) -> int:
    user_data_dir = Path(args.user_data_dir).expanduser()
    ab_bin = find_binary(AGENT_BROWSER_BINARY_NAMES)
    pids = chrome_main_pids()
    payload = {
        "platform": sys.platform,
        "chrome_bin": detect_chrome(),
        "user_data_dir": str(user_data_dir),
        "user_data_dir_exists": user_data_dir.is_dir(),
        "chrome_running": bool(pids),
        "chrome_main_pids": pids,
        "agent_browser": ab_bin,
        "cdp_bridges": list_cdp_bridges(),
        **debugging_ready(user_data_dir),
        "headed_required": True,
        "headless_allowed": False,
        "display": os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"),
        "attach_hint": (
            "Use headed Chrome only. Enable chrome://inspect/#remote-debugging, "
            "then run chrome_cdp_bridge.py start --directory '<Profile N>' --wait-allow 180 "
            "so ONE WebSocket stays open permanently (avoids repeated Chrome Allow popups)."
        ),
    }
    emit(payload, args.json)
    return 0


def cmd_open(args: argparse.Namespace) -> int:
    user_data_dir = Path(args.user_data_dir).expanduser()
    profile_path = resolve_profile(user_data_dir, args.directory)
    profile_exists = profile_path.is_dir()
    command = build_open_command(user_data_dir, args.directory, args.url)
    if any("headless" in part.lower() for part in command):
        eprint("Headless Chrome is not allowed. Launch a headed full browser window.")
        return 2
    payload: dict[str, Any] = {
        "action": "open_profile",
        "dry_run": bool(args.dry_run),
        "user_data_dir": str(user_data_dir),
        "directory": args.directory,
        "profile_path": str(profile_path),
        "profile_exists": profile_exists,
        "chrome_running": bool(chrome_main_pids()),
        "headed": True,
        "headless_allowed": False,
        "command": command,
    }
    if not profile_exists:
        payload["would_create"] = True
        payload["requires_allow_create"] = not bool(args.allow_create)
    if args.dry_run:
        emit(payload, args.json)
        return 0
    if not user_data_dir.is_dir():
        eprint(
            f"user-data-dir not found: {user_data_dir}. "
            "Open Chrome once or pass an existing --user-data-dir."
        )
        return 2
    if not profile_exists and not args.allow_create:
        eprint(
            f"Profile directory '{args.directory}' does not exist under {user_data_dir}. "
            "Confirm with the user before creating a new profile, then rerun with --allow-create."
        )
        return 2
    subprocess.Popen(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **desktop.launch_options(),
        env=os.environ.copy(),
    )
    payload["started"] = True
    emit(payload, args.json)
    return 0


def cmd_attach_plan(args: argparse.Namespace) -> int:
    user_data_dir = Path(args.user_data_dir).expanduser()
    profile_path = resolve_profile(user_data_dir, args.directory)
    session = args.session or default_session_id(args.directory)
    if not SESSION_ID_RE.fullmatch(session):
        raise SystemExit(
            f"Invalid --session {session!r}. Use only ASCII letters, digits, '-' or '_'."
        )
    ab_bin = find_binary(AGENT_BROWSER_BINARY_NAMES)
    ab_cmd = ab_bin or "agent-browser"
    debug = debugging_ready(user_data_dir)
    active_sessions = list_agent_browser_sessions(ab_bin)

    script_path = str(Path(__file__).resolve())
    open_profile_command = [
        sys.executable,
        script_path,
        "open",
        "--directory",
        args.directory,
    ]
    if user_data_dir.resolve() != DEFAULT_USER_DATA_DIR.resolve():
        open_profile_command[2:2] = ["--user-data-dir", str(user_data_dir)]
    if args.url:
        open_profile_command.extend(["--url", args.url])

    bridge_script = str(Path(__file__).resolve().parent / "chrome_cdp_bridge.py")
    attach_command = [
        sys.executable,
        bridge_script,
        "--json",
        "start",
        "--directory",
        args.directory,
        "--session",
        session,
        "--wait-allow",
        "180",
    ]
    if user_data_dir.resolve() != DEFAULT_USER_DATA_DIR.resolve():
        attach_command.extend(["--user-data-dir", str(user_data_dir)])

    fallback_agent_browser_command = [ab_cmd, "--session", session]
    if debug["ws_url"]:
        fallback_agent_browser_command.extend(["--cdp", debug["ws_url"]])
    else:
        fallback_agent_browser_command.append("--auto-connect")
    fallback_agent_browser_command.extend(["--headed", "tab", "list"])

    verify_command = [
        sys.executable,
        script_path,
        "open",
        "--directory",
        args.directory,
        "--url",
        "chrome://version",
    ]
    if user_data_dir.resolve() != DEFAULT_USER_DATA_DIR.resolve():
        verify_command[2:2] = ["--user-data-dir", str(user_data_dir)]

    bridges = list_cdp_bridges()
    bridge_active = any(
        b.get("session") == session and b.get("alive") and b.get("state") in {"connected", "waiting_allow", "starting"}
        for b in bridges
    )

    payload = {
        "action": "attach_plan",
        "user_data_dir": str(user_data_dir),
        "directory": args.directory,
        "profile_path": str(profile_path),
        "profile_exists": profile_path.is_dir(),
        "session": session,
        "primary_bridge": "chrome_cdp_bridge.py",
        "bridge_already_active": bridge_active,
        "cdp_bridges": bridges,
        "agent_browser": ab_bin,
        "debugging_port_listening": debug["debugging_port_listening"],
        "debugging_port": debug["debugging_port"],
        "ws_url": debug["ws_url"],
        "session_already_active": session in active_sessions,
        "active_agent_browser_sessions": active_sessions,
        "headed_required": True,
        "headless_allowed": False,
        "open_profile_command": open_profile_command,
        "attach_command": attach_command,
        "fallback_agent_browser_command": fallback_agent_browser_command,
        "verify_command": verify_command,
        "notes": [
            "Prefer chrome_cdp_bridge.py on Chrome 144+: it holds ONE WebSocket with a 180s Allow handshake timeout and 20s ping keepalive, avoiding repeated 'Allow remote debugging?' popups.",
            "Do NOT start a second WebSocket or retry blindly while bridge state is 'waiting_allow'; reuse the existing bridge daemon via targets/snapshot/click/fill/eval/screenshot.",
            "When multiple Chrome profiles are open, all tabs share one CDP endpoint. Route new URLs into the chosen profile via open_profile_command, confirm chrome://version Profile Path, and only operate tabs belonging to that profile.",
        ],
    }
    emit(payload, args.json)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check local Chrome Agent readiness, plan persistent attach sessions, and open a chosen profile."
    )
    parser.add_argument(
        "--user-data-dir",
        default=str(DEFAULT_USER_DATA_DIR),
        help="Chrome user data directory.",
    )
    parser.add_argument("--json", action="store_true", help="Write JSON to stdout.")
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status", help="Show Chrome process, agent-browser, and debugging status.")
    status.set_defaults(func=cmd_status)

    open_cmd = sub.add_parser("open", help="Open the chosen Chrome profile window.")
    open_cmd.add_argument(
        "--directory",
        required=True,
        help="Profile directory name, for example 'Profile 1' or 'Default'.",
    )
    open_cmd.add_argument("--url", help="Optional URL to open in that profile.")
    open_cmd.add_argument(
        "--allow-create",
        action="store_true",
        help="Allow creating a new profile directory if it does not exist yet (requires user confirmation).",
    )
    open_cmd.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the launch command without opening Chrome.",
    )
    open_cmd.set_defaults(func=cmd_open)

    plan_cmd = sub.add_parser(
        "attach-plan",
        help="Print a read-only persistent attach plan for the chosen profile (never opens a socket).",
    )
    plan_cmd.add_argument(
        "--directory",
        required=True,
        help="Profile directory name, for example 'Profile 1' or 'Default'.",
    )
    plan_cmd.add_argument(
        "--session",
        help="Optional agent-browser session name (defaults to chrome-profile-<N> or chrome-default).",
    )
    plan_cmd.add_argument("--url", help="Optional URL to include in open_profile_command.")
    plan_cmd.set_defaults(func=cmd_attach_plan)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except SystemExit as exc:
        if exc.code in (0, None):
            return 0
        if isinstance(exc.code, str):
            eprint(exc.code)
            return 2
        return int(exc.code)


if __name__ == "__main__":
    sys.exit(main())
