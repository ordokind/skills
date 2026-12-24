# Operate local Chrome after profile selection

Run from the installed skill directory. Use this after the user has chosen a profile. Operate the visible full Chrome window. Do not switch to headless mode. If the profile is already signed in, the Agent continues; ask the human only when a step is blocked.

## Check readiness without prompting Chrome

Run the read-only status and attach-plan commands first:

```bash
python3 scripts/chrome_agent_session.py --json status
python3 scripts/chrome_agent_session.py --json attach-plan --directory "<Profile N>"
```

- `status` discovers `agent-browser` in `PATH`, `~/.local/bin`, `~/.nvm/versions/node/*/bin` (newest Node first), and `/usr/local/bin`, reports active `cdp_bridges`, reads `DevToolsActivePort`, and checks Linux procfs or native Windows/macOS netstat read-only. It never opens a TCP/WebSocket connection to Chrome.

## Primary bridge: `chrome_cdp_bridge.py` (Chrome 144+)

Chrome 144+ (`chrome://inspect/#remote-debugging`) requires human approval on **every new WebSocket handshake**. Short-timeout clients trigger repeated **Allow remote debugging?** dialogs whenever they time out and retry.

Use `chrome_cdp_bridge.py` so the user clicks **Allow** only once:

```bash
# 1. Reuse an existing bridge. If none exists, start the singleton bridge daemon (waits up to 180s for Allow, keeps WS alive with 20s pings)
python3 scripts/chrome_cdp_bridge.py --json start --directory "<Profile N>" --wait-allow 180

# 2. If state == "waiting_allow", pause and ask the user to click Allow ONCE.
#    Do NOT start another bridge or retry in a loop.

# 3. After the user clicks Allow, verify connected state (read-only local socket ping)
python3 scripts/chrome_cdp_bridge.py --json status --directory "<Profile N>"

# 4. Operate the chosen profile's tabs over the single approved WebSocket
python3 scripts/chrome_cdp_bridge.py --json targets --directory "<Profile N>" --url-contains "<specific URL>"
python3 scripts/chrome_cdp_bridge.py --json snapshot --directory "<Profile N>" --target "<targetId>"
python3 scripts/chrome_cdp_bridge.py --json click --directory "<Profile N>" --target "<targetId>" --text "Search"
python3 scripts/chrome_cdp_bridge.py --json fill --directory "<Profile N>" --target "<targetId>" --selector "input" --text "value"
python3 scripts/chrome_cdp_bridge.py --json screenshot --directory "<Profile N>" --target "<targetId>" --out "<private-output-path>"
```

Linux and macOS use a private Unix socket (0600). Windows uses an authenticated named pipe. The Windows .sock file contains a temporary authentication key. Keep the entire cache private and never print or sync it. Keep the same bridge for successive steps. See the profile guide for cache locations.

## Multi-profile tab isolation

When multiple Chrome profiles are open simultaneously, every profile's tabs share the same browser CDP endpoint:

- Route new URLs into the chosen profile with:

```bash
python3 scripts/chrome_agent_session.py --json open --directory "<Profile N>" --url "<url>"
```

- Open `chrome://version` inside the chosen profile when confirming identity, and compare the complete **Profile Path** with the selected path. Match the task tab to the same `browserContextId`.
- Operate only the chosen profile's tabs and leave other profiles' tabs untouched.

## Creating a new profile directory

`chrome_agent_session.py open` refuses to launch a directory that does not exist unless `--allow-create` is passed:

```bash
python3 scripts/chrome_agent_session.py --json open --directory "<Profile N>" --dry-run
python3 scripts/chrome_agent_session.py --json open --directory "<Profile N>" --allow-create
```

Only pass `--allow-create` after the user explicitly confirmed creating that profile.
