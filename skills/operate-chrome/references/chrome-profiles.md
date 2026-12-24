# Chrome profiles on Linux, Windows and macOS

This note supports `operate-chrome`. Use a dedicated profile when a project needs its own browser sessions.

## What a profile is

Each Chrome profile is an isolated browser sandbox. A `Profile X` directory stores its own:

- signed-in cookies and sessions
- bookmarks, history, and saved passwords
- extensions and extension data
- theme and settings

A login in one profile does not sign in the others.

## Directory names

| Desktop | Stable Chrome user data | Bridge cache |
| --- | --- | --- |
| Linux | `~/.config/google-chrome` | `~/.cache/operate-chrome` |
| Windows | `%LOCALAPPDATA%\Google\Chrome\User Data` | `%LOCALAPPDATA%\operate-chrome` |
| macOS | `~/Library/Application Support/Google/Chrome` | `~/Library/Caches/operate-chrome` |

Linux respects `CHROME_USER_DATA_DIR`, then `CHROME_CONFIG_HOME` or `XDG_CONFIG_HOME`. For a custom root, use `--user-data-dir "<root>"` consistently. Place it before the subcommand in `chrome_agent_session.py` and after the subcommand in `chrome_cdp_bridge.py`. Keep bindings local to one OS account. Never copy the cache to another computer.

- The first profile directory is usually `Default`.
- Later profiles are `Profile 1`, `Profile 2`, and so on.
- Gaps in numbering usually mean older profiles were deleted. Chrome does not reuse deleted numbers.

`Local State` maps directory names to display names and signed-in emails. The listing script prints those lookup fields and does not print cookies or passwords.

## Account switch vs site account switch

- Chrome avatar menu → Add / switch profile: creates or opens a separate profile window and a `Profile X` directory.
- In-page account switch, for example Gmail "Add another account": stays in the current profile. No new profile directory is created.

## Shared files outside profile directories

These belong to the whole user data directory, not to one profile:

- `System Profile/`: Chrome system UI such as the profile picker
- `SingletonLock`, `SingletonCookie`, `SingletonSocket`: process locks so one Chrome main process owns the directory
- `Safe Browsing/`, `WidevineCdm/`, `ShaderCache/`, and similar caches: shared components

## How to confirm the current window

In the Chrome window, open `chrome://version` and read **Profile Path**. The last component is the profile directory, for example `<Profile N>`.

## Choosing a profile for the Agent

List available profiles with `python3 scripts/list_chrome_profiles.py --json --fields directory,name,path,exists`. For a new computer, ask the user to choose an existing dedicated profile or create one with the avatar menu → Add. A matching profile number, name or `last_used` never grants permission. Keep other projects independent.

## Give a profile a project name

When requested, open Settings → You and Google → Customize profile in the chosen window. Edit **Name**, for example `Demo · Agent`. Click the heading to commit, then recheck the listing and the full Profile Path at `chrome://version/`. If a direct settings link shows a blank pane, use the visible menu. Never rename the directory, edit Chrome files or change the Google account. Refresh a standing record only after verifying the new label and unchanged path.

## Optional local record

For an explicit standing choice, use a private, unsynced file for each project and machine. Run from the installed skill directory. Set the project ID independently of the file. Use the exact **Profile Path** from the selected window. The first command prints the proposed record. Review it before saving to a fresh file.

```bash
PROJECT=demo
RECORD="$HOME/.local/state/operate-chrome/$PROJECT.json"
PROFILE="<exact Profile Path>"
python3 scripts/profile_binding.py --project "$PROJECT" --prepare "$PROFILE"
(umask 077 && mkdir -p "$(dirname "$RECORD")" && set -C && python3 scripts/profile_binding.py --project "$PROJECT" --prepare "$PROFILE" > "$RECORD")
python3 scripts/profile_binding.py --project "$PROJECT" --check "$RECORD"
```

Both modes read local metadata only. For a different Chrome root, supply the same explicit `--user-data-dir` on all commands. Do not source a record as shell code. Keep paths and labels out of Git. The no-clobber example protects existing records. Review changes before replacing a stale record.

Exit 2 means the choice is unverified. On a new machine, missing record, project mismatch, moved or recreated folder, or changed label, pause and ask the user to select or create a profile. The device and inode pair can change on remount or match on another machine. It is only a local change detector. A copied record is never authority.

After a match, compare the complete live Profile Path again and match the task tab's `browserContextId` to that verified version tab before reading page content. Pause if ownership is unclear. For PIN, Passkey, CAPTCHA or authorization, let the user take over in that window.
