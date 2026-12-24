"""Native Chrome paths and read-only desktop probes (Python 3.10+)."""
import os
import subprocess
import sys
from pathlib import Path


def desktop_paths(platform, home, env):
    """Return profile roots (stable first), executable candidates and cache."""
    if platform == "win32":
        local = Path(env.get("LOCALAPPDATA") or home / "AppData/Local")
        roots = [local / "Google" / name / "User Data"
                 for name in ("Chrome", "Chrome Beta", "Chrome Dev", "Chrome SxS")]
        roots.append(local / "Chromium/User Data")
        bases = [Path(env[key]) for key in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)")
                 if env.get(key)]
        bins = [base / "Google/Chrome/Application/chrome.exe" for base in (*bases, local)]
        cache = local
    elif platform == "darwin":
        support = home / "Library/Application Support"
        roots = [support / "Google" / name for name in
                 ("Chrome", "Chrome Beta", "Chrome Dev", "Chrome Canary")]
        roots.append(support / "Chromium")
        bins = [base / "Google Chrome.app/Contents/MacOS/Google Chrome"
                for base in (Path("/Applications"), home / "Applications")]
        cache = home / "Library/Caches"
    elif platform.startswith("linux"):
        config = Path(env.get("CHROME_CONFIG_HOME") or env.get("XDG_CONFIG_HOME") or home / ".config")
        roots = [config / name for name in
                 ("google-chrome", "google-chrome-beta", "google-chrome-unstable", "chromium")]
        if env.get("CHROME_USER_DATA_DIR"):
            roots.insert(0, Path(env["CHROME_USER_DATA_DIR"]).expanduser())
        bins = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]
        cache = home / ".cache"
    else:
        raise SystemExit("Use native Python on Linux, macOS or Windows.")
    return tuple(dict.fromkeys(roots)), tuple(map(str, bins)), cache / "operate-chrome"


ROOTS, BINARIES, CACHE = desktop_paths(sys.platform, Path.home(), os.environ)
WINDOWS = sys.platform == "win32"
if WINDOWS and sys.stdout and not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def launch_options():
    if WINDOWS:
        return {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def pid_alive(pid):
    if type(pid) is not int or not 0 < pid <= 0x7fffffff:
        return False
    if WINDOWS:
        # os.kill(pid, 0) can terminate a Windows process.
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.restype = wintypes.HANDLE
        handle = kernel.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE only
        if not handle:
            return ctypes.get_last_error() == 5
        try:
            return kernel.WaitForSingleObject(wintypes.HANDLE(handle), 0) == 258
        finally:
            kernel.CloseHandle(wintypes.HANDLE(handle))
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def probe(*args):
    try:
        return subprocess.check_output(args, timeout=6, stderr=subprocess.DEVNULL,
                                       text=True, errors="replace")
    except (OSError, subprocess.SubprocessError):
        return None


def native_pids():
    if WINDOWS:
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        output = probe(str(shell), "-NoProfile", "-NonInteractive", "-Command",
                       "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" "
                       "| Where-Object { $_.CommandLine -and $_.CommandLine -notmatch '--type=' } "
                       "| Select-Object -ExpandProperty ProcessId")
    else:
        output = probe("/usr/bin/pgrep", "-x", "Google Chrome")
    return sorted(int(line) for line in (output or "").splitlines() if line.strip().isdigit())


def native_listener(port):
    if WINDOWS:
        command = str(Path(os.environ["SystemRoot"]) / "System32/netstat.exe")
        result = probe(command, "-ano", "-p", "tcp")
    else:
        result = probe("/usr/sbin/netstat", "-an", "-p", "tcp")
    if result is None:
        return None
    for line in result.splitlines():
        fields = line.split()
        if len(fields) < 4:
            continue
        if WINDOWS:
            if fields[1] in (f"127.0.0.1:{port}", f"0.0.0.0:{port}") and fields[2] == "0.0.0.0:0":
                return True
        elif fields[3] in (f"127.0.0.1.{port}", f"*.{port}") and "LISTEN" in fields:
            return True
    return False
