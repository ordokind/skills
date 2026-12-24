"""Authenticated Windows bridge transport. Never deserialize pickle payloads."""
from __future__ import annotations

import json
import os
import threading
from multiprocessing import AuthenticationError
from multiprocessing.connection import Client, Listener


def address(key):
    import hashlib
    return r"\\.\pipe\operate-chrome-" + hashlib.sha256(key).hexdigest()


def request(path, payload, timeout):
    key = path.read_bytes()
    if len(key) != 32:
        raise OSError("Invalid local pipe credentials")
    try:
        with Client(address(key), family="AF_PIPE", authkey=key) as conn:
            conn.send_bytes(json.dumps(payload).encode())
            if not conn.poll(timeout):
                raise TimeoutError("Bridge response timed out")
            return json.loads(conn.recv_bytes())
    except (AuthenticationError, EOFError, ValueError) as exc:
        raise OSError("Unable to verify local bridge response") from exc


def serve(conn, handle):
    with conn:
        try:
            if not conn.poll(35):
                return
            req = json.loads(conn.recv_bytes(16 * 1024 * 1024))
            try:
                response = handle(req)
            except Exception as exc:
                response = {"ok": False, "error": str(exc)}
            conn.send_bytes(json.dumps(response).encode())
        except (EOFError, OSError, ValueError):
            return


def start_listener(path, stop, handle):
    # Only publish the random key after the pipe has been bound. Keep it
    # outside status JSON in the current user's private LocalAppData.
    key = os.urandom(32)
    listener = Listener(address(key), family="AF_PIPE", authkey=key)
    try:
        temp = path.with_suffix(".new")
        temp.write_bytes(key)
        os.replace(temp, path)
    except OSError:
        listener.close()
        raise

    def accept():
        with listener:
            while not stop.is_set():
                try:
                    conn = listener.accept()
                except (AuthenticationError, EOFError, OSError):
                    continue
                threading.Thread(target=serve, args=(conn, handle), daemon=True).start()

    # Windows pipe accept blocks. Daemon shutdown must not wait for another client.
    threading.Thread(target=accept, daemon=True).start()
    return key
