"""One-shot scrcpy 3.3.4 control channel. Never read the host clipboard."""
from contextlib import ExitStack
import os
import secrets
import socket
import struct
import subprocess
import time


def paste(serial, data):
    if not 0 < len(data) <= 4096 or not data.decode("utf-8").isprintable():
        raise ValueError("Provide 1-4096 bytes of printable UTF-8 without newline")
    version = subprocess.check_output(["scrcpy", "--version"], timeout=5).split()
    if version[:2] != [b"scrcpy", b"3.3.4"]:
        raise ValueError("Automated paste requires scrcpy 3.3.4; use manual paste")
    adb = ["adb", "-s", serial]

    def run(*args):
        return subprocess.check_output(adb + list(args), timeout=12).decode().strip()

    scid = f"{secrets.randbits(31):08x}"
    jar = f"/data/local/tmp/android-control-{scid}.jar"
    server = os.environ.get("SCRCPY_SERVER_PATH", "/usr/share/scrcpy/scrcpy-server")
    with ExitStack() as cleanup:
        run("push", server, jar)
        cleanup.callback(run, "shell", "rm", "-f", jar)
        port = run("forward", "tcp:0", "localabstract:scrcpy_" + scid)
        cleanup.callback(run, "forward", "--remove", "tcp:" + port)
        process = cleanup.enter_context(subprocess.Popen(
            adb + ["shell", "CLASSPATH=" + jar, "app_process", "/",
                   "com.genymobile.scrcpy.Server", "3.3.4", "scid=" + scid,
                   "tunnel_forward=true", "video=false", "audio=false",
                   "send_device_meta=false", "clipboard_autosync=false",
                   "cleanup=false", "power_on=false"],
            stdout=subprocess.DEVNULL))
        cleanup.callback(process.terminate)
        for _ in range(60):
            if process.poll() is not None:
                break
            time.sleep(.1)
            with socket.create_connection(("127.0.0.1", int(port)), timeout=4) as sock:
                if sock.recv(1) != b"\0":
                    continue
                # SET_CLIPBOARD, sequence, paste, byte count. Require ACK_CLIPBOARD.
                sock.sendall(struct.pack(">BQBI", 9, 1, 1, len(data)) + data)
                if sock.recv(9, socket.MSG_WAITALL) == struct.pack(">BQ", 1, 1):
                    return
                break
        raise ValueError("No clipboard acknowledgement; inspect the field before retrying")
