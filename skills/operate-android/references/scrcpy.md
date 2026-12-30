# scrcpy

For viewing use `scrcpy -s "$serial" --no-audio --no-control`. Omit
`--no-control` for interactive control, adding `--no-clipboard-autosync`
when clipboard sharing is unwanted. To check scanner compatibility, open
the scanner while mirroring, compare both previews and use only a designated
test code. Exit without following links or authorizing a login.

For user-approved video-only recording (no audio stream, using `--no-audio`), add `--record=NEW.mp4` in a private folder and keep the screen-mirroring window visible so the device owner always sees active capture.
Stop cleanly and check duration, streams and playback. Android 10 cannot use
[scrcpy audio forwarding](https://github.com/Genymobile/scrcpy/blob/master/doc/audio.md).
For Android 11+ omit `--no-audio` if requested, unlock before starting on 11,
and verify sound before transcribing. Respect app capture restrictions.

Automated paste uses the [3.3.4 protocol](https://github.com/Genymobile/scrcpy/blob/v3.3.4/app/src/control_msg.c)
and matching installed server at /usr/share/scrcpy/scrcpy-server or SCRCPY_SERVER_PATH.
It temporarily pushes the server jar and creates an ADB forward, sends one
printable UTF-8 string (1–4096 bytes), then closes the connection and removes
its forward and jar. This overwrites the phone clipboard. Do not use for secrets.
The ACK confirms clipboard handling only. Verify the actual field after paste.
For incompatible versions offer manual Ctrl+V in interactive scrcpy.
Never install or switch an IME without specific approval and a restoration plan.
