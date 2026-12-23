"""Small, single-device Android controller. All state is local to the session."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET


def adb(*args):
    result = subprocess.run(["adb", *args], capture_output=True, timeout=25)
    if result.returncode:
        raise ValueError("ADB failed; check adb devices -l and USB authorization")
    return result.stdout


def select(output, serial):
    rows = [line.split() for line in output.decode().splitlines()[1:] if line.strip()]
    matches = [r for r in rows if len(r) >= 2 and (not serial or r[0] == serial)]
    if len(matches) != 1 or matches[0][1] != "device":
        raise ValueError("Need one authorized online device; check adb devices -l and use --serial")
    return matches[0][0]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(raw):
    end = b"</hierarchy>"
    if end not in raw:
        raise ValueError("No UI hierarchy; use screenshot")
    xml = raw[:raw.index(end) + len(end)]
    root = ET.fromstring(xml)
    items = []
    for node in root.iter("node"):
        a = node.get
        bounds = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", a("bounds", ""))
        if not bounds or a("enabled") == "false" or a("visible-to-user") == "false":
            continue
        x, y, right, bottom = map(int, bounds.groups())
        if x >= right or y >= bottom:
            continue
        roles = [k for k in ("clickable", "scrollable", "checked", "focused") if a(k) == "true"]
        if a("class", "").endswith("EditText"):
            roles.append("input")
        label = a("text") or a("content-desc")
        if not label and not roles:
            continue
        if not label:
            label = next((n.get("text") for n in node.iter("node")
                          if n.get("text") and n.get("password") != "true"), None)
        if a("password") == "true":
            label = "[protected]"
        label = label or a("resource-id") or a("class") or ""
        items.append(dict(ref=f"e{len(items)+1}", label=" ".join(label.splitlines())[:120],
                          roles=roles, center=((x+right)//2, (y+bottom)//2)))
    if not items:
        raise ValueError("Empty UI; use screenshot")
    return digest(xml), root.find(".//node").get("package", ""), items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", default=os.getenv("ANDROID_SERIAL"))
    parser.add_argument("--session", default="default", help="Use a distinct name per agent")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("check", "snapshot", "back", "home"):
        sub.add_parser(name)
    sub.add_parser("tap").add_argument("ref")
    sub.add_parser("swipe").add_argument("direction", choices=["up", "down", "left", "right"])
    sub.add_parser("screenshot").add_argument("file", type=Path)
    sub.add_parser("point").add_argument("xy", nargs=2, type=int)
    sub.add_parser("text").add_argument("value")
    sub.add_parser("paste", help="Read UTF-8 from stdin; replaces device clipboard")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    listing = adb("devices")
    if args.action == "check":
        rows = [line.split() for line in listing.decode().splitlines()[1:] if line.strip()]
        states = [r[1] for r in rows if len(r) >= 2 and (not args.serial or r[0] == args.serial)]
        print(json.dumps(dict(total=len(states), online=states.count("device"),
                              unauthorized=states.count("unauthorized"), offline=states.count("offline"))))
        return
    serial = select(listing, args.serial)
    key = digest(json.dumps([serial, args.session]).encode())
    state = Path(tempfile.gettempdir()) / f"android-control-{os.getuid()}-{key}"
    action = args.action
    if action == "paste":
        if sys.stdin.isatty():
            parser.error("Pipe printable UTF-8 via stdin")
        payload = sys.stdin.buffer.read(4097)

    def device(*cmd):
        return adb("-s", serial, *cmd)

    def remember(token):
        with tempfile.NamedTemporaryFile(dir=state.parent, delete=False) as f:
            f.write(token.encode())
        os.replace(f.name, state)

    def consume():
        if not state.is_file() or state.is_symlink() or time.time()-state.stat().st_mtime > 180:
            raise ValueError("Missing or expired reference; refresh snapshot or screenshot")
        token = state.read_text()
        state.unlink()
        return token

    def snapshot():
        return parse(device("exec-out", "uiautomator", "dump", "/dev/tty"))

    def display(result):
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        elif "items" in result:
            print("App:", result["app"], "Total:", result["total"])
            for item in result["items"]:
                print(item["ref"], json.dumps(item["label"], ensure_ascii=False), *item["roles"])
        else:
            print(result["file"])

    if action in ("screenshot", "point", "swipe"):
        png = device("exec-out", "screencap", "-p")
        if not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) < 24:
            raise ValueError("No PNG; check display restrictions")
        w, h = (int.from_bytes(png[i:i+4], "big") for i in (16, 20))
        if action == "screenshot":
            with args.file.open("xb") as f:
                f.write(png)
            remember("png" + digest(png))
            display(dict(file=str(args.file), width=w, height=h))
            return
        if action == "point":
            x, y = args.xy
            if consume() != "png" + digest(png) or not (0 <= x < w and 0 <= y < h):
                raise ValueError("Frame changed or out of bounds; refresh screenshot")
            cmd = ["tap", x, y]
        else:
            dx, dy = {"up": (0, 1), "down": (0, -1), "left": (1, 0),
                      "right": (-1, 0)}[args.direction]
            cmd = ["swipe", w//2+dx*w//4, h//2+dy*h//4,
                   w//2-dx*w//4, h//2-dy*h//4, 450]
    elif action in ("tap", "text", "paste"):
        token = consume()
        current, _, items = snapshot()
        if token != current:
            raise ValueError("Page changed; refresh snapshot")
        if action == "tap":
            target = next((i for i in items[:args.limit] if i["ref"] == args.ref), None)
            if not target:
                raise ValueError("Unknown ref; refresh snapshot")
            cmd = ["tap", *target["center"]]
        else:
            if not any("focused" in i["roles"] and "input" in i["roles"]
                       and i["label"] != "[protected]" for i in items):
                raise ValueError("Focus an ordinary editable field first")
            if action == "text":
                if not re.fullmatch("[a-zA-Z0-9 ]{1,512}", args.value):
                    raise ValueError("Use letters, digits and spaces, or paste via stdin")
                cmd = ["text", args.value.replace(" ", "%s")]
            else:
                from clipboard import paste
                paste(serial, payload)
                cmd = None
    elif action != "snapshot":
        cmd = ["keyevent", action.upper()]

    state.unlink(missing_ok=True)
    if action != "snapshot":
        if cmd:
            device("shell", "input", *map(str, cmd))
        time.sleep(.5)
    try:
        token, app, items = snapshot()
    except (ValueError, ET.ParseError, subprocess.TimeoutExpired):
        if action != "snapshot":
            print("Input dispatched; inspect screenshot before retrying", file=sys.stderr)
        raise
    remember(token)
    display(dict(app=app, total=len(items), items=items[:args.limit]))


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ValueError, OSError, ET.ParseError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc) if isinstance(exc, ValueError) else
                 f"{type(exc).__name__}: check device and paths; inspect before retrying")
