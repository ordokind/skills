#!/usr/bin/env python3
"""Persistent single-WebSocket CDP bridge for Chrome 144+ remote debugging.

Chrome 144+ prompts the user to click "Allow remote debugging?" on every new
WebSocket handshake to chrome://inspect/#remote-debugging. This daemon opens
exactly ONE WebSocket with a long handshake timeout (default 180s), keeps it
alive with periodic pings, and serves CLI commands over private local IPC so the user approves only once per browser session.

Uses Python 3 standard library only (no third-party packages).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import queue
import re
import socket
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import chrome_platform as desktop

DEFAULT_USER_DATA_DIR = desktop.ROOTS[0]
PREFERRED_CACHE_DIR = desktop.CACHE
LEGACY_CACHE_DIR = Path.home() / ".cache" / "chrome-profile-lookup"
PROFILE_DIR_RE = re.compile(r"^(?:Default|Profile [1-9]\d*)$")
SESSION_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

SPECIAL_KEYS: dict[str, dict[str, Any]] = {
    "Enter": {"key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13, "text": "\r"},
    "Tab": {"key": "Tab", "code": "Tab", "windowsVirtualKeyCode": 9},
    "Escape": {"key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27},
    "Backspace": {"key": "Backspace", "code": "Backspace", "windowsVirtualKeyCode": 8},
    "Delete": {"key": "Delete", "code": "Delete", "windowsVirtualKeyCode": 46},
    "ArrowUp": {"key": "ArrowUp", "code": "ArrowUp", "windowsVirtualKeyCode": 38},
    "ArrowDown": {"key": "ArrowDown", "code": "ArrowDown", "windowsVirtualKeyCode": 40},
    "ArrowLeft": {"key": "ArrowLeft", "code": "ArrowLeft", "windowsVirtualKeyCode": 37},
    "ArrowRight": {"key": "ArrowRight", "code": "ArrowRight", "windowsVirtualKeyCode": 39},
    "Space": {"key": " ", "code": "Space", "windowsVirtualKeyCode": 32, "text": " "},
}


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return
    for key, value in payload.items():
        print(f"{key}: {value}")


def validate_directory(directory: str) -> str:
    if not PROFILE_DIR_RE.fullmatch(directory):
        raise SystemExit(
            f"Invalid --directory {directory!r}. "
            "Use 'Default' or 'Profile N' (for example 'Profile 1')."
        )
    return directory


def default_session_id(directory: str) -> str:
    if directory == "Default":
        return "chrome-default"
    return "chrome-" + directory.lower().replace(" ", "-")


def validate_session(session: str) -> str:
    if not SESSION_ID_RE.fullmatch(session):
        raise SystemExit(
            f"Invalid --session {session!r}. Use only ASCII letters, digits, '-' or '_'."
        )
    return session


def cache_dirs() -> list[Path]:
    dirs = [PREFERRED_CACHE_DIR]
    if not desktop.WINDOWS and LEGACY_CACHE_DIR != PREFERRED_CACHE_DIR:
        dirs.append(LEGACY_CACHE_DIR)
    return dirs


def ensure_cache_dir(path: Path | None = None) -> Path:
    target = path or PREFERRED_CACHE_DIR
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    if desktop.WINDOWS:
        return target
    try:
        os.chmod(target, 0o700)
    except OSError:
        pass
    return target


def runtime_paths(session: str) -> tuple[Path, Path]:
    for cache_dir in cache_dirs():
        sock_path = cache_dir / f"{session}.sock"
        state_path = cache_dir / f"{session}.state.json"
        if sock_path.exists() or state_path.exists():
            return sock_path, state_path
    return (
        PREFERRED_CACHE_DIR / f"{session}.sock",
        PREFERRED_CACHE_DIR / f"{session}.state.json",
    )


def write_state(state_path: Path, data: dict[str, Any]) -> None:
    tmp_path = state_path.with_suffix(".state.tmp")
    raw = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd = os.open(str(tmp_path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw.encode("utf-8"))
    finally:
        os.close(fd)
    os.replace(tmp_path, state_path)


def read_state(state_path: Path) -> dict[str, Any] | None:
    if not state_path.is_file():
        return None
    try:
        return json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


pid_alive = desktop.pid_alive


def read_devtools_endpoint(user_data_dir: Path) -> tuple[int, str, str]:
    port_file = user_data_dir / "DevToolsActivePort"
    if not port_file.is_file():
        raise RuntimeError(
            f"DevToolsActivePort not found under {user_data_dir}. "
            "Enable remote debugging in chrome://inspect/#remote-debugging."
        )
    lines = port_file.read_text(encoding="utf-8", errors="replace").splitlines()
    if len(lines) < 2 or not lines[0].strip().isdigit() or not lines[1].strip().startswith("/"):
        raise RuntimeError(
            f"Invalid DevToolsActivePort format in {port_file}. "
            "Toggle remote debugging off and on in chrome://inspect/#remote-debugging."
        )
    port = int(lines[0].strip())
    ws_path = lines[1].strip()
    ws_url = f"ws://127.0.0.1:{port}{ws_path}"
    return port, ws_path, ws_url


def send_request(sock_path: Path, payload: dict[str, Any], timeout: float = 30.0) -> dict[str, Any]:
    if desktop.WINDOWS:
        import chrome_pipe
        return chrome_pipe.request(sock_path, payload, timeout)
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    client.settimeout(timeout)
    try:
        client.connect(str(sock_path))
        data = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
        client.sendall(data)
        chunks: list[bytes] = []
        while True:
            chunk = client.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
            if b"\n" in chunk:
                break
        line = b"".join(chunks).split(b"\n", 1)[0]
        if not line:
            return {"ok": False, "error": "Empty response from bridge daemon"}
        return json.loads(line.decode("utf-8"))
    finally:
        client.close()


class WsClient:
    """Minimal RFC-6455 client over plain loopback TCP for CDP."""

    def __init__(self, host: str, port: int, ws_path: str) -> None:
        self.host = host
        self.port = port
        self.ws_path = ws_path
        self.sock: socket.socket | None = None
        self._buf = bytearray()
        self._write_lock = threading.Lock()
        self.closed = False

    def connect(self, handshake_timeout: float) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(handshake_timeout)
        sock.connect((self.host, self.port))
        key_bytes = os.urandom(16)
        ws_key = base64.b64encode(key_bytes).decode("ascii")
        expected_accept = base64.b64encode(
            hashlib.sha1((ws_key + WS_GUID).encode("ascii")).digest()
        ).decode("ascii")
        req = (
            f"GET {self.ws_path} HTTP/1.1\r\n"
            f"Host: {self.host}:{self.port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {ws_key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n"
            f"\r\n"
        )
        sock.sendall(req.encode("ascii"))
        header_bytes = bytearray()
        while b"\r\n\r\n" not in header_bytes:
            chunk = sock.recv(4096)
            if not chunk:
                sock.close()
                raise RuntimeError("Chrome closed the connection before completing WebSocket handshake")
            header_bytes.extend(chunk)
            if len(header_bytes) > 65536:
                sock.close()
                raise RuntimeError("WebSocket handshake header too large")
        head, rest = bytes(header_bytes).split(b"\r\n\r\n", 1)
        lines = head.decode("latin-1", errors="replace").split("\r\n")
        status_line = lines[0] if lines else ""
        if " 101 " not in status_line and not status_line.endswith(" 101"):
            sock.close()
            raise RuntimeError(f"WebSocket upgrade rejected by Chrome: {status_line}")
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        accept = headers.get("sec-websocket-accept", "")
        if accept != expected_accept:
            sock.close()
            raise RuntimeError("WebSocket Sec-WebSocket-Accept mismatch")
        sock.settimeout(1.0)
        self.sock = sock
        self._buf.extend(rest)

    def _read_exact(self, n: int) -> bytes:
        assert self.sock is not None
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("WebSocket closed by Chrome")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_frame(self, opcode: int, payload: bytes) -> None:
        if self.closed or self.sock is None:
            raise ConnectionError("WebSocket is closed")
        first_byte = 0x80 | (opcode & 0x0F)
        length = len(payload)
        mask_key = os.urandom(4)
        header = bytearray([first_byte])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask_key)
        masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
        with self._write_lock:
            self.sock.sendall(bytes(header) + masked)

    def send_text(self, text: str) -> None:
        self.send_frame(0x1, text.encode("utf-8"))

    def send_ping(self) -> None:
        self.send_frame(0x9, b"ping")

    def send_pong(self, payload: bytes) -> None:
        self.send_frame(0xA, payload[:125])

    def recv_message(self) -> tuple[str, str] | None:
        """Return ('text', str) or ('close', reason) or None on read timeout."""
        frag_opcode: int | None = None
        frag_buf = bytearray()
        while True:
            try:
                head2 = self._read_exact(2)
            except socket.timeout:
                if frag_opcode is None:
                    return None
                continue
            b0, b1 = head2[0], head2[1]
            fin = bool(b0 & 0x80)
            opcode = b0 & 0x0F
            masked = bool(b1 & 0x80)
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask_key = self._read_exact(4) if masked else b""
            payload = self._read_exact(length) if length else b""
            if masked:
                payload = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
            if opcode == 0x8:
                return ("close", payload.decode("utf-8", "replace"))
            if opcode == 0x9:
                try:
                    self.send_pong(payload)
                except OSError:
                    return ("close", "pong failed")
                continue
            if opcode == 0xA:
                continue
            if opcode in (0x1, 0x2):
                if fin:
                    return ("text", payload.decode("utf-8", "replace"))
                frag_opcode = opcode
                frag_buf = bytearray(payload)
            elif opcode == 0x0 and frag_opcode is not None:
                frag_buf.extend(payload)
                if fin:
                    text = frag_buf.decode("utf-8", "replace")
                    frag_opcode = None
                    frag_buf.clear()
                    return ("text", text)

    def close(self) -> None:
        if self.closed:
            return
        self.closed = True
        sock = self.sock
        self.sock = None
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass


SNAPSHOT_JS = r"""(() => {
  const MAX_ELEMENTS = 250;
  const MAX_TEXT = 4000;
  const elements = [];
  const iframes = [];
  const texts = [];

  function visible(el, rect) {
    if (!rect || rect.width <= 0 || rect.height <= 0) return false;
    const win = el.ownerDocument.defaultView;
    const style = win.getComputedStyle(el);
    if (!style) return false;
    if (style.display === "none" || style.visibility === "hidden" || Number(style.opacity) === 0) return false;
    return true;
  }

  function isInteractive(el) {
    const tag = el.tagName.toLowerCase();
    if (["a", "button", "input", "select", "textarea", "summary", "option"].includes(tag)) return true;
    const role = (el.getAttribute("role") || "").toLowerCase();
    if (["button", "link", "tab", "menuitem", "option", "checkbox", "radio", "switch", "textbox", "combobox", "searchbox"].includes(role)) return true;
    if (el.isContentEditable) return true;
    const tabIdx = el.getAttribute("tabindex");
    if (tabIdx !== null && tabIdx !== "-1") return true;
    if (typeof el.onclick === "function") return true;
    return false;
  }

  function walkDoc(doc, offsetX, offsetY, framePath) {
    try {
      const bodyText = (doc.body && doc.body.innerText || "").replace(/\s+/g, " ").trim();
      if (bodyText && texts.join(" ").length < MAX_TEXT) {
        texts.push(framePath ? `[${framePath}] ${bodyText}` : bodyText);
      }
      const nodes = doc.querySelectorAll("a,button,input,select,textarea,summary,[role],[tabindex],[contenteditable='true'],div,span,li");
      for (const el of nodes) {
        if (elements.length >= MAX_ELEMENTS) break;
        const tag = el.tagName.toLowerCase();
        if (["div", "span", "li"].includes(tag) && !isInteractive(el)) continue;
        if (!isInteractive(el)) continue;
        const rect = el.getBoundingClientRect();
        if (!visible(el, rect)) continue;
        const rawText = (el.innerText || el.value || el.getAttribute("aria-label") || el.getAttribute("title") || "").replace(/\s+/g, " ").trim();
        const item = {
          index: elements.length,
          frame: framePath || "main",
          tag,
          role: el.getAttribute("role") || "",
          type: el.getAttribute("type") || "",
          text: rawText.slice(0, 140),
          placeholder: el.getAttribute("placeholder") || "",
          value: (tag === "input" || tag === "textarea" || tag === "select") ? String(el.value || "").slice(0, 140) : "",
          aria_label: el.getAttribute("aria-label") || "",
          name: el.getAttribute("name") || "",
          id: el.id || "",
          disabled: Boolean(el.disabled || el.getAttribute("aria-disabled") === "true"),
          rect: {
            x: Math.round(offsetX + rect.left),
            y: Math.round(offsetY + rect.top),
            w: Math.round(rect.width),
            h: Math.round(rect.height)
          }
        };
        if (tag === "input" && el.type === "password") {
          item.text = "";
          item.value = item.value ? "[REDACTED]" : "";
        }
        elements.push(item);
      }
      const frameEls = doc.querySelectorAll("iframe,frame");
      frameEls.forEach((fr, idx) => {
        const frect = fr.getBoundingClientRect();
        const label = framePath ? `${framePath}.${idx}` : `frame${idx}`;
        const fInfo = {
          frame: label,
          id: fr.id || "",
          name: fr.name || "",
          src: (fr.getAttribute("src") || "").slice(0, 240),
          accessible: false,
          rect: {
            x: Math.round(offsetX + frect.left),
            y: Math.round(offsetY + frect.top),
            w: Math.round(frect.width),
            h: Math.round(frect.height)
          }
        };
        try {
          const childDoc = fr.contentDocument;
          if (childDoc && childDoc.body) {
            fInfo.accessible = true;
            fInfo.url = (childDoc.location && childDoc.location.href || "").slice(0, 240);
            iframes.push(fInfo);
            const win = fr.ownerDocument.defaultView;
            const cs = win.getComputedStyle(fr);
            const bx = parseFloat(cs.borderLeftWidth || "0") + parseFloat(cs.paddingLeft || "0");
            const by = parseFloat(cs.borderTopWidth || "0") + parseFloat(cs.paddingTop || "0");
            walkDoc(childDoc, offsetX + frect.left + bx, offsetY + frect.top + by, label);
          } else {
            iframes.push(fInfo);
          }
        } catch (err) {
          fInfo.error = "cross-origin";
          iframes.push(fInfo);
        }
      });
    } catch (err) {
      texts.push(`[walk_error:${framePath || "main"}] ${String(err)}`);
    }
  }

  walkDoc(document, 0, 0, "");
  return {
    url: location.href,
    title: document.title,
    text_preview: texts.join(" | ").slice(0, MAX_TEXT),
    iframes,
    element_count: elements.length,
    elements
  };
})()"""


def make_locate_js(selector: str | None, text: str | None, index: int) -> str:
    sel_json = json.dumps(selector, ensure_ascii=False)
    txt_json = json.dumps(text, ensure_ascii=False)
    idx_json = json.dumps(index)
    return f"""(() => {{
  const selector = {sel_json};
  const wantedText = {txt_json};
  const targetIndex = {idx_json};
  const matches = [];

  function isVisible(el) {{
    const rect = el.getBoundingClientRect();
    if (!rect || rect.width <= 0 || rect.height <= 0) return false;
    const win = el.ownerDocument.defaultView;
    const style = win.getComputedStyle(el);
    return style && style.display !== "none" && style.visibility !== "hidden" && Number(style.opacity) !== 0;
  }}

  function collect(doc, offsetX, offsetY, framePath) {{
    if (selector) {{
      let list = [];
      try {{ list = Array.from(doc.querySelectorAll(selector)); }} catch (e) {{}}
      for (const el of list) {{
        if (!isVisible(el)) continue;
        const r = el.getBoundingClientRect();
        matches.push({{ el, rect: r, offsetX, offsetY, frame: framePath || "main" }});
      }}
    }} else if (wantedText !== null) {{
      const needle = String(wantedText).trim();
      const candidates = doc.querySelectorAll("a,button,input,select,textarea,label,summary,[role],[tabindex],li,span,div");
      for (const el of candidates) {{
        if (!isVisible(el)) continue;
        const own = ((el.innerText || el.value || el.getAttribute("aria-label") || el.getAttribute("title") || el.getAttribute("placeholder") || "")).replace(/\\s+/g, " ").trim();
        if (!own) continue;
        if (own === needle || own.includes(needle)) {{
          const r = el.getBoundingClientRect();
          matches.push({{ el, rect: r, offsetX, offsetY, frame: framePath || "main", exact: own === needle, len: own.length }});
        }}
      }}
    }}
    const frames = doc.querySelectorAll("iframe,frame");
    frames.forEach((fr, idx) => {{
      try {{
        const childDoc = fr.contentDocument;
        if (childDoc && childDoc.body) {{
          const frect = fr.getBoundingClientRect();
          const win = fr.ownerDocument.defaultView;
          const cs = win.getComputedStyle(fr);
          const bx = parseFloat(cs.borderLeftWidth || "0") + parseFloat(cs.paddingLeft || "0");
          const by = parseFloat(cs.borderTopWidth || "0") + parseFloat(cs.paddingTop || "0");
          collect(childDoc, offsetX + frect.left + bx, offsetY + frect.top + by, framePath ? `${{framePath}}.${{idx}}` : `frame${{idx}}`);
        }}
      }} catch (e) {{}}
    }});
  }}

  collect(document, 0, 0, "");
  if (!selector && wantedText !== null) {{
    matches.sort((a, b) => (Number(b.exact) - Number(a.exact)) || (a.len - b.len));
  }}
  if (!matches.length) return {{ found: false, count: 0 }};
  const pick = matches[targetIndex] || matches[0];
  try {{ pick.el.scrollIntoView({{ block: "center", inline: "center" }}); }} catch (e) {{}}
  const r2 = pick.el.getBoundingClientRect();
  return {{
    found: true,
    count: matches.length,
    frame: pick.frame,
    tag: pick.el.tagName.toLowerCase(),
    text: pick.el.type === "password" ? "" : ((pick.el.innerText || pick.el.value || "")).replace(/\\s+/g, " ").trim().slice(0, 120),
    x: Math.round(pick.offsetX + r2.left + r2.width / 2),
    y: Math.round(pick.offsetY + r2.top + r2.height / 2),
    w: Math.round(r2.width),
    h: Math.round(r2.height)
  }};
}})()"""


def make_clear_focus_js(selector: str | None, index: int) -> str:
    sel_json = json.dumps(selector, ensure_ascii=False)
    idx_json = json.dumps(index)
    return f"""(() => {{
  const selector = {sel_json};
  const targetIndex = {idx_json};
  const matches = [];
  function collect(doc) {{
    if (selector) {{
      try {{
        for (const el of doc.querySelectorAll(selector)) {{
          const r = el.getBoundingClientRect();
          if (r.width > 0 && r.height > 0) matches.push(el);
        }}
      }} catch (e) {{}}
    }}
    for (const fr of doc.querySelectorAll("iframe,frame")) {{
      try {{
        if (fr.contentDocument && fr.contentDocument.body) collect(fr.contentDocument);
      }} catch (e) {{}}
    }}
  }}
  collect(document);
  if (!matches.length) return {{ found: false }};
  const el = matches[targetIndex] || matches[0];
  try {{ el.scrollIntoView({{ block: "center", inline: "center" }}); }} catch (e) {{}}
  el.focus();
  if ("value" in el) {{
    const proto = el.tagName.toLowerCase() === "textarea"
      ? el.ownerDocument.defaultView.HTMLTextAreaElement.prototype
      : el.ownerDocument.defaultView.HTMLInputElement.prototype;
    const setter = Object.getOwnPropertyDescriptor(proto, "value");
    if (setter && setter.set) setter.set.call(el, "");
    else el.value = "";
    el.dispatchEvent(new Event("input", {{ bubbles: true }}));
    el.dispatchEvent(new Event("change", {{ bubbles: true }}));
  }}
  return {{ found: true, tag: el.tagName.toLowerCase() }};
}})()"""


class BridgeDaemon:
    def __init__(
        self,
        directory: str,
        session: str,
        user_data_dir: Path,
        wait_allow: float,
    ) -> None:
        self.directory = directory
        self.session = session
        self.user_data_dir = user_data_dir
        self.wait_allow = wait_allow
        self.sock_path, self.state_path = runtime_paths(session)
        ensure_cache_dir(self.sock_path.parent)
        self.ws: WsClient | None = None
        self.stop_event = threading.Event()
        self._id_lock = threading.Lock()
        self._next_id = 0
        self._pending_lock = threading.Lock()
        self._pending: dict[int, queue.Queue[dict[str, Any]]] = {}
        self._sessions_lock = threading.Lock()
        self._target_sessions: dict[str, str] = {}
        self._state_lock = threading.Lock()
        self.state: dict[str, Any] = {
            "pid": os.getpid(),
            "state": "starting",
            "directory": directory,
            "session": session,
            "user_data_dir": str(user_data_dir),
            "ws_url": None,
            "socket_path": str(self.sock_path),
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "connected_at": None,
            "last_error": None,
        }
        self._save_state()

    def _save_state(self) -> None:
        with self._state_lock:
            write_state(self.state_path, dict(self.state))

    def _set_state(self, **updates: Any) -> None:
        with self._state_lock:
            self.state.update(updates)
            write_state(self.state_path, dict(self.state))

    def _reader_loop(self) -> None:
        assert self.ws is not None
        try:
            while not self.stop_event.is_set():
                msg = self.ws.recv_message()
                if msg is None:
                    continue
                kind, data = msg
                if kind == "close":
                    self._set_state(state="disconnected", last_error=f"Chrome closed WebSocket: {data or 'normal'}")
                    break
                try:
                    parsed = json.loads(data)
                except json.JSONDecodeError:
                    continue
                if "id" in parsed:
                    req_id = parsed["id"]
                    with self._pending_lock:
                        q = self._pending.pop(req_id, None)
                    if q is not None:
                        q.put(parsed)
                elif parsed.get("method") == "Target.detachedFromTarget":
                    sid = (parsed.get("params") or {}).get("sessionId")
                    if sid:
                        with self._sessions_lock:
                            for tid, cached in list(self._target_sessions.items()):
                                if cached == sid:
                                    del self._target_sessions[tid]
        except Exception as exc:
            if not self.stop_event.is_set():
                self._set_state(state="disconnected", last_error=f"Reader error: {exc}")
        finally:
            self.stop_event.set()
            with self._pending_lock:
                for q in self._pending.values():
                    q.put({"error": {"message": "WebSocket disconnected"}})
                self._pending.clear()

    def _keepalive_loop(self) -> None:
        assert self.ws is not None
        while not self.stop_event.wait(20.0):
            try:
                self.ws.send_ping()
            except Exception as exc:
                if not self.stop_event.is_set():
                    self._set_state(state="disconnected", last_error=f"Keepalive failed: {exc}")
                self.stop_event.set()
                break

    def cdp_call(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        target_id: str | None = None,
        timeout: float = 30.0,
    ) -> Any:
        if self.state.get("state") != "connected" or self.ws is None:
            raise RuntimeError(
                f"Bridge is not connected (state={self.state.get('state')}, last_error={self.state.get('last_error')})"
            )
        session_id: str | None = None
        if target_id:
            session_id = self._ensure_target_session(target_id, timeout=timeout)
        try:
            return self._send_cdp(method, params or {}, session_id=session_id, timeout=timeout)
        except RuntimeError as exc:
            msg = str(exc)
            if target_id and ("Session with given id not found" in msg or "-32001" in msg):
                with self._sessions_lock:
                    self._target_sessions.pop(target_id, None)
                session_id = self._ensure_target_session(target_id, timeout=timeout)
                return self._send_cdp(method, params or {}, session_id=session_id, timeout=timeout)
            raise

    def _ensure_target_session(self, target_id: str, timeout: float = 15.0) -> str:
        with self._sessions_lock:
            existing = self._target_sessions.get(target_id)
        if existing:
            return existing
        res = self._send_cdp(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
            session_id=None,
            timeout=timeout,
        )
        sid = res.get("sessionId")
        if not sid:
            raise RuntimeError(f"Failed to attach to target {target_id}: {res}")
        with self._sessions_lock:
            self._target_sessions[target_id] = sid
        return sid

    def _send_cdp(
        self,
        method: str,
        params: dict[str, Any],
        session_id: str | None,
        timeout: float,
    ) -> Any:
        assert self.ws is not None
        with self._id_lock:
            self._next_id += 1
            req_id = self._next_id
        q: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=1)
        with self._pending_lock:
            self._pending[req_id] = q
        payload: dict[str, Any] = {"id": req_id, "method": method, "params": params}
        if session_id:
            payload["sessionId"] = session_id
        try:
            self.ws.send_text(json.dumps(payload, ensure_ascii=False))
        except Exception:
            with self._pending_lock:
                self._pending.pop(req_id, None)
            raise
        try:
            reply = q.get(timeout=timeout)
        except queue.Empty as exc:
            with self._pending_lock:
                self._pending.pop(req_id, None)
            raise RuntimeError(f"CDP timeout ({timeout}s) waiting for {method}") from exc
        if "error" in reply:
            raise RuntimeError(f"CDP error for {method}: {reply['error']}")
        return reply.get("result") or {}

    def _eval(self, target_id: str, js: str, await_promise: bool = False, timeout: float = 30.0) -> Any:
        res = self.cdp_call(
            "Runtime.evaluate",
            {
                "expression": js,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
            target_id=target_id,
            timeout=timeout,
        )
        if "exceptionDetails" in res:
            details = res["exceptionDetails"]
            desc = (details.get("exception") or {}).get("description") or details.get("text") or str(details)
            raise RuntimeError(f"JS exception: {desc}")
        obj = res.get("result") or {}
        return obj.get("value")

    def _dispatch_mouse_click(self, target_id: str, x: float, y: float) -> None:
        self.cdp_call(
            "Input.dispatchMouseEvent",
            {"type": "mouseMoved", "x": x, "y": y},
            target_id=target_id,
        )
        self.cdp_call(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1},
            target_id=target_id,
        )
        self.cdp_call(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1},
            target_id=target_id,
        )

    def _dispatch_key(self, target_id: str, key: str) -> None:
        info = SPECIAL_KEYS.get(key)
        if info:
            down: dict[str, Any] = {"type": "keyDown", "key": info["key"], "code": info["code"], "windowsVirtualKeyCode": info["windowsVirtualKeyCode"]}
            if "text" in info:
                down["text"] = info["text"]
            up: dict[str, Any] = {"type": "keyUp", "key": info["key"], "code": info["code"], "windowsVirtualKeyCode": info["windowsVirtualKeyCode"]}
        else:
            down = {"type": "keyDown", "key": key, "text": key}
            up = {"type": "keyUp", "key": key}
        self.cdp_call("Input.dispatchKeyEvent", down, target_id=target_id)
        self.cdp_call("Input.dispatchKeyEvent", up, target_id=target_id)

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any]:
        op = req.get("op")
        if op == "ping":
            with self._state_lock:
                st = dict(self.state)
            with self._sessions_lock:
                st["attached_targets"] = sorted(self._target_sessions.keys())
            return {"ok": True, **st}
        if op == "stop":
            self.stop_event.set()
            if self.ws:
                self.ws.close()
            self._set_state(state="stopped")
            return {"ok": True, "state": "stopped"}
        if op == "cdp":
            res = self.cdp_call(
                req["method"],
                req.get("params") or {},
                target_id=req.get("target_id"),
                timeout=float(req.get("timeout", 30.0)),
            )
            return {"ok": True, "result": res}
        if op == "targets":
            res = self.cdp_call("Target.getTargets", {})
            raw_targets = res.get("targetInfos") or []
            include_iframes = bool(req.get("include_iframes"))
            url_filter = (req.get("url_contains") or "").casefold()
            allowed_types = {"page", "iframe"} if include_iframes else {"page"}
            items = []
            for t in raw_targets:
                if t.get("type") not in allowed_types:
                    continue
                url = t.get("url") or ""
                if url_filter and url_filter not in url.casefold():
                    continue
                items.append(
                    {
                        "targetId": t.get("targetId"),
                        "type": t.get("type"),
                        "title": t.get("title") or "",
                        "url": url,
                        "browserContextId": t.get("browserContextId"),
                        "attached": bool(t.get("attached")),
                    }
                )
            return {"ok": True, "count": len(items), "targets": items}
        if op == "snapshot":
            target_id = req["target_id"]
            data = self._eval(target_id, SNAPSHOT_JS, await_promise=False)
            return {"ok": True, "snapshot": data}
        if op == "eval":
            target_id = req["target_id"]
            val = self._eval(target_id, req["js"], await_promise=bool(req.get("await_promise")))
            return {"ok": True, "value": val}
        if op == "click":
            target_id = req["target_id"]
            if req.get("x") is not None and req.get("y") is not None:
                x, y = float(req["x"]), float(req["y"])
                self._dispatch_mouse_click(target_id, x, y)
                return {"ok": True, "clicked": {"x": x, "y": y}}
            located = self._eval(
                target_id,
                make_locate_js(req.get("selector"), req.get("text"), int(req.get("index", 0))),
            )
            if not located or not located.get("found"):
                return {"ok": False, "error": f"Element not found (selector={req.get('selector')!r}, text={req.get('text')!r})"}
            x, y = float(located["x"]), float(located["y"])
            self._dispatch_mouse_click(target_id, x, y)
            return {"ok": True, "clicked": located}
        if op == "fill":
            target_id = req["target_id"]
            selector = req.get("selector")
            clear = bool(req.get("clear", True))
            if selector:
                if clear:
                    cleared = self._eval(target_id, make_clear_focus_js(selector, int(req.get("index", 0))))
                    if not cleared or not cleared.get("found"):
                        return {"ok": False, "error": f"Element not found for fill: {selector!r}"}
                else:
                    located = self._eval(target_id, make_locate_js(selector, None, int(req.get("index", 0))))
                    if not located or not located.get("found"):
                        return {"ok": False, "error": f"Element not found for fill: {selector!r}"}
                    self._dispatch_mouse_click(target_id, float(located["x"]), float(located["y"]))
            elif req.get("x") is not None and req.get("y") is not None:
                self._dispatch_mouse_click(target_id, float(req["x"]), float(req["y"]))
                if clear:
                    self.cdp_call(
                        "Input.dispatchKeyEvent",
                        {"type": "keyDown", "key": "a", "code": "KeyA", "modifiers": 2, "windowsVirtualKeyCode": 65},
                        target_id=target_id,
                    )
                    self.cdp_call(
                        "Input.dispatchKeyEvent",
                        {"type": "keyUp", "key": "a", "code": "KeyA", "modifiers": 2, "windowsVirtualKeyCode": 65},
                        target_id=target_id,
                    )
                    self._dispatch_key(target_id, "Backspace")
            else:
                return {"ok": False, "error": "Provide either --selector or --x/--y"}
            self.cdp_call("Input.insertText", {"text": req["text"]}, target_id=target_id)
            return {"ok": True, "filled": len(req["text"])}
        if op == "press":
            self._dispatch_key(req["target_id"], req["key"])
            return {"ok": True, "pressed": req["key"]}
        if op == "screenshot":
            target_id = req["target_id"]
            out_path = Path(req["out"]).expanduser().resolve()
            out_path.parent.mkdir(parents=True, exist_ok=True)
            res = self.cdp_call("Page.captureScreenshot", {"format": "png"}, target_id=target_id, timeout=30.0)
            b64 = res.get("data") or ""
            raw = base64.b64decode(b64)
            out_path.write_bytes(raw)
            return {"ok": True, "path": str(out_path), "bytes": len(raw)}
        return {"ok": False, "error": f"Unknown op: {op!r}"}

    def _unix_server_loop(self) -> None:
        if self.sock_path.exists():
            try:
                self.sock_path.unlink()
            except OSError:
                pass
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(str(self.sock_path))
        try:
            os.chmod(self.sock_path, 0o600)
        except OSError:
            pass
        server.listen(16)
        server.settimeout(0.5)
        try:
            while not self.stop_event.is_set():
                try:
                    conn, _ = server.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break
                t = threading.Thread(target=self._serve_client, args=(conn,), daemon=True)
                t.start()
        finally:
            try:
                server.close()
            except OSError:
                pass
            if self.sock_path.exists():
                try:
                    self.sock_path.unlink()
                except OSError:
                    pass

    def _serve_client(self, conn: socket.socket) -> None:
        conn.settimeout(35.0)
        try:
            chunks: list[bytes] = []
            while True:
                chunk = conn.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
                if b"\n" in chunk:
                    break
            line = b"".join(chunks).split(b"\n", 1)[0]
            if not line:
                return
            req = json.loads(line.decode("utf-8"))
            try:
                resp = self.handle_request(req)
            except Exception as exc:
                resp = {"ok": False, "error": str(exc)}
            conn.sendall((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
        except Exception:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def run(self) -> int:
        server_thread = None
        pipe_key = None
        try:
            if desktop.WINDOWS:
                import chrome_pipe
                pipe_key = chrome_pipe.start_listener(self.sock_path, self.stop_event, self.handle_request)
            else:
                server_thread = threading.Thread(target=self._unix_server_loop, daemon=True)
                server_thread.start()
            port, ws_path, ws_url = read_devtools_endpoint(self.user_data_dir)
            self._set_state(state="waiting_allow", ws_url=ws_url, last_error=None)
            ws = WsClient("127.0.0.1", port, ws_path)
            ws.connect(self.wait_allow)
            if self.stop_event.is_set():
                ws.close()
                return 0
            self.ws = ws
            self._set_state(
                state="connected",
                connected_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                last_error=None,
            )
            reader = threading.Thread(target=self._reader_loop, daemon=True)
            keepalive = threading.Thread(target=self._keepalive_loop, daemon=True)
            reader.start()
            keepalive.start()
            while not self.stop_event.wait(0.5):
                pass
            return 0
        except Exception as exc:
            self._set_state(state="error", last_error=str(exc))
            return 1
        finally:
            self.stop_event.set()
            if self.ws is not None:
                self.ws.close()
            if server_thread:
                server_thread.join(timeout=2.0)
            if pipe_key:
                try:
                    if self.sock_path.read_bytes() == pipe_key:
                        self.sock_path.unlink()
                except OSError:
                    pass


def _session_from_args(args: argparse.Namespace) -> tuple[str, str]:
    directory = validate_directory(args.directory)
    session = validate_session(args.session or default_session_id(directory))
    sock, state = runtime_paths(session)
    current = read_state(state)
    if (sock.exists() and not desktop.WINDOWS) or (current and pid_alive(current.get("pid"))):
        if (not current or current.get("directory") != directory or
                Path(current["user_data_dir"]).resolve() != Path(args.user_data_dir).expanduser().resolve()):
            raise SystemExit("Bridge belongs to another profile or data directory, or its state is missing.")
    return directory, session


def _live_status(session: str) -> dict[str, Any]:
    sock_path, state_path = runtime_paths(session)
    st = read_state(state_path)
    if not st:
        return {"ok": True, "session": session, "state": "not_running", "pid": None, "socket_path": str(sock_path)}
    alive = pid_alive(st.get("pid"))
    if alive and sock_path.exists():
        try:
            ping = send_request(sock_path, {"op": "ping"}, timeout=2.0)
            if ping.get("ok"):
                return ping
        except OSError:
            pass
    if not alive and st.get("state") in {"starting", "waiting_allow", "connected"}:
        st["state"] = "stale"
    return {"ok": True, **st, "alive": alive}


def cmd_start(args: argparse.Namespace) -> int:
    directory, session = _session_from_args(args)
    user_data_dir = Path(args.user_data_dir).expanduser()
    cur = _live_status(session)
    if cur.get("state") in {"connected", "waiting_allow", "starting"} and pid_alive(cur.get("pid")):
        cur["reused"] = True
        emit(cur, args.json)
        return 0
    cmd = [
        sys.executable,
        str(Path(__file__).resolve()),
        "_daemon",
        "--directory",
        directory,
        "--session",
        session,
        "--user-data-dir",
        str(user_data_dir),
        "--wait-allow",
        str(args.wait_allow),
    ]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **desktop.launch_options(),
        env=os.environ.copy(),
    )
    deadline = time.monotonic() + float(args.wait_ready)
    status = _live_status(session)
    while time.monotonic() < deadline:
        cur_status = _live_status(session)
        if cur_status.get("pid") == proc.pid:
            status = cur_status
            if status.get("state") in {"connected", "error", "disconnected"}:
                break
        elif proc.poll() is not None:
            status = cur_status
            break
        time.sleep(0.25)
    status["reused"] = False
    emit(status, args.json)
    return 1 if status.get("state") == "error" else 0


def cmd_status(args: argparse.Namespace) -> int:
    _, session = _session_from_args(args)
    status = _live_status(session)
    emit(status, args.json)
    return 0


def cmd_wait_connected(args: argparse.Namespace) -> int:
    _, session = _session_from_args(args)
    deadline = time.monotonic() + float(args.timeout)
    while True:
        status = _live_status(session)
        state = status.get("state")
        if state == "connected":
            emit(status, args.json)
            return 0
        if state in {"error", "disconnected", "stopped", "not_running", "stale"}:
            emit(status, args.json)
            return 1
        if time.monotonic() >= deadline:
            status["wait_timeout"] = True
            emit(status, args.json)
            return 1
        time.sleep(0.5)


def cmd_stop(args: argparse.Namespace) -> int:
    _, session = _session_from_args(args)
    sock_path, state_path = runtime_paths(session)
    res: dict[str, Any] = {"ok": True, "session": session, "state": "not_running"}
    if sock_path.exists():
        try:
            res = send_request(sock_path, {"op": "stop"}, timeout=3.0)
        except OSError as exc:
            res = {"ok": True, "session": session, "state": "stopped", "note": str(exc)}
    for path in (sock_path, state_path):
        if path.exists():
            try:
                path.unlink()
            except OSError:
                pass
    emit(res, args.json)
    return 0


def _call_bridge(args: argparse.Namespace, req: dict[str, Any], timeout: float = 35.0) -> int:
    _, session = _session_from_args(args)
    sock_path, _ = runtime_paths(session)
    if not sock_path.exists():
        eprint(
            f"Bridge session {session!r} is not running. "
            f"Start it with: chrome_cdp_bridge.py start --directory '{args.directory}' --wait-allow 180"
        )
        return 2
    try:
        res = send_request(sock_path, req, timeout=timeout)
    except OSError as exc:
        eprint(f"Failed to contact bridge socket {sock_path}: {exc}")
        return 2
    emit(res, args.json)
    return 0 if res.get("ok") else 1


def cmd_targets(args: argparse.Namespace) -> int:
    return _call_bridge(
        args,
        {
            "op": "targets",
            "url_contains": args.url_contains,
            "include_iframes": bool(args.include_iframes),
        },
    )


def cmd_snapshot(args: argparse.Namespace) -> int:
    return _call_bridge(args, {"op": "snapshot", "target_id": args.target})


def cmd_eval(args: argparse.Namespace) -> int:
    return _call_bridge(
        args,
        {
            "op": "eval",
            "target_id": args.target,
            "js": args.js,
            "await_promise": bool(args.await_promise),
        },
    )


def cmd_click(args: argparse.Namespace) -> int:
    has_xy = args.x is not None and args.y is not None
    if not has_xy and not args.selector and args.text is None:
        eprint("Provide --x and --y, or --selector, or --text.")
        return 2
    return _call_bridge(
        args,
        {
            "op": "click",
            "target_id": args.target,
            "x": args.x,
            "y": args.y,
            "selector": args.selector,
            "text": args.text,
            "index": args.index,
        },
    )


def cmd_fill(args: argparse.Namespace) -> int:
    if not args.selector and (args.x is None or args.y is None):
        eprint("Provide --selector or both --x and --y.")
        return 2
    return _call_bridge(
        args,
        {
            "op": "fill",
            "target_id": args.target,
            "selector": args.selector,
            "x": args.x,
            "y": args.y,
            "text": args.text,
            "index": args.index,
            "clear": not args.no_clear,
        },
    )


def cmd_press(args: argparse.Namespace) -> int:
    return _call_bridge(args, {"op": "press", "target_id": args.target, "key": args.key})


def cmd_screenshot(args: argparse.Namespace) -> int:
    return _call_bridge(args, {"op": "screenshot", "target_id": args.target, "out": args.out})


def cmd_cdp(args: argparse.Namespace) -> int:
    try:
        params = json.loads(args.params) if args.params else {}
    except json.JSONDecodeError as exc:
        eprint(f"Invalid JSON for --params: {exc}")
        return 2
    return _call_bridge(
        args,
        {"op": "cdp", "method": args.method, "params": params, "target_id": args.target},
    )


def cmd_daemon(args: argparse.Namespace) -> int:
    directory, session = _session_from_args(args)
    daemon = BridgeDaemon(
        directory=directory,
        session=session,
        user_data_dir=Path(args.user_data_dir).expanduser(),
        wait_allow=float(args.wait_allow),
    )
    return daemon.run()


def add_common_flags(p: argparse.ArgumentParser) -> None:
    p.add_argument("--directory", default="Default", help="Profile directory ('Default' or 'Profile N').")
    p.add_argument("--session", help="Optional bridge session id (defaults to chrome-profile-<N>).")
    p.add_argument("--user-data-dir", default=str(DEFAULT_USER_DATA_DIR), help="Chrome user data directory.")
    p.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Write JSON to stdout.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Persistent single-WebSocket CDP bridge for headed Chrome 144+."
    )
    parser.add_argument("--json", action="store_true", help="Write JSON to stdout.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start", help="Start or reuse the persistent bridge daemon.")
    add_common_flags(p_start)
    p_start.add_argument("--wait-allow", type=float, default=180.0, help="Handshake timeout in seconds while waiting for Allow (default: 180).")
    p_start.add_argument("--wait-ready", type=float, default=3.0, help="Seconds to wait for immediate connect before returning waiting_allow.")
    p_start.set_defaults(func=cmd_start)

    p_status = sub.add_parser("status", help="Read-only bridge status (never connects to Chrome).")
    add_common_flags(p_status)
    p_status.set_defaults(func=cmd_status)

    p_wait = sub.add_parser("wait-connected", help="Wait for an existing bridge daemon to finish connecting.")
    add_common_flags(p_wait)
    p_wait.add_argument("--timeout", type=float, default=120.0, help="Maximum seconds to wait.")
    p_wait.set_defaults(func=cmd_wait_connected)

    p_stop = sub.add_parser("stop", help="Stop the bridge daemon and remove runtime files.")
    add_common_flags(p_stop)
    p_stop.set_defaults(func=cmd_stop)

    p_targets = sub.add_parser("targets", help="List open page (and optional iframe) CDP targets.")
    add_common_flags(p_targets)
    p_targets.add_argument("--url-contains", help="Case-insensitive URL substring filter.")
    p_targets.add_argument("--include-iframes", action="store_true", help="Include iframe targets.")
    p_targets.set_defaults(func=cmd_targets)

    p_snap = sub.add_parser("snapshot", help="Inspect interactive elements (including accessible same-origin iframes).")
    add_common_flags(p_snap)
    p_snap.add_argument("--target", required=True, help="Target ID from targets.")
    p_snap.set_defaults(func=cmd_snapshot)

    p_eval = sub.add_parser("eval", help="Evaluate JavaScript in the target.")
    add_common_flags(p_eval)
    p_eval.add_argument("--target", required=True, help="Target ID from targets.")
    p_eval.add_argument("--js", required=True, help="JavaScript expression.")
    p_eval.add_argument("--await-promise", action="store_true", help="Await returned promise.")
    p_eval.set_defaults(func=cmd_eval)

    p_click = sub.add_parser("click", help="Click via coordinates, CSS selector, or visible text.")
    add_common_flags(p_click)
    p_click.add_argument("--target", required=True, help="Target ID from targets.")
    p_click.add_argument("--x", type=float, help="Viewport X coordinate.")
    p_click.add_argument("--y", type=float, help="Viewport Y coordinate.")
    p_click.add_argument("--selector", help="CSS selector (searches main doc and accessible iframes).")
    p_click.add_argument("--text", help="Visible text match.")
    p_click.add_argument("--index", type=int, default=0, help="Match index (default: 0).")
    p_click.set_defaults(func=cmd_click)

    p_fill = sub.add_parser("fill", help="Focus an input (optional clear) and insert text via CDP.")
    add_common_flags(p_fill)
    p_fill.add_argument("--target", required=True, help="Target ID from targets.")
    p_fill.add_argument("--selector", help="CSS selector.")
    p_fill.add_argument("--x", type=float, help="Viewport X coordinate.")
    p_fill.add_argument("--y", type=float, help="Viewport Y coordinate.")
    p_fill.add_argument("--text", required=True, help="Text to insert.")
    p_fill.add_argument("--index", type=int, default=0, help="Match index (default: 0).")
    p_fill.add_argument("--no-clear", action="store_true", help="Do not clear existing value before inserting.")
    p_fill.set_defaults(func=cmd_fill)

    p_press = sub.add_parser("press", help="Send a key press via CDP.")
    add_common_flags(p_press)
    p_press.add_argument("--target", required=True, help="Target ID from targets.")
    p_press.add_argument("--key", required=True, help="Key name (Enter, Tab, Escape, Backspace, etc.).")
    p_press.set_defaults(func=cmd_press)

    p_shot = sub.add_parser("screenshot", help="Save a PNG screenshot of the target.")
    add_common_flags(p_shot)
    p_shot.add_argument("--target", required=True, help="Target ID from targets.")
    p_shot.add_argument("--out", required=True, help="Output PNG path.")
    p_shot.set_defaults(func=cmd_screenshot)

    p_cdp = sub.add_parser("cdp", help="Send a raw CDP command.")
    add_common_flags(p_cdp)
    p_cdp.add_argument("--method", required=True, help="CDP method name.")
    p_cdp.add_argument("--params", help="JSON object of CDP parameters.")
    p_cdp.add_argument("--target", help="Optional target ID (auto-attaches flatten session).")
    p_cdp.set_defaults(func=cmd_cdp)

    p_daemon = sub.add_parser("_daemon", help=argparse.SUPPRESS)
    add_common_flags(p_daemon)
    p_daemon.add_argument("--wait-allow", type=float, default=180.0)
    p_daemon.set_defaults(func=cmd_daemon)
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
