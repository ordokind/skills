# Chrome profiles on Linux

This note supports `operate-chrome`. Listing output includes the signed-in email so the user can choose a profile before the Agent operates headed Chrome.

## What a profile is

Each Chrome profile is an isolated browser sandbox. A `Profile X` directory stores its own:

- signed-in cookies and sessions
- bookmarks, history, and saved passwords
- extensions and extension data
- theme and settings

A login in one profile does not sign in the others.

## Directory names

On Linux the default Google Chrome user data directory is `~/.config/google-chrome/`.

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

1. List profiles, including emails.
2. The user chooses an existing profile or asks to create a new one.
3. The Agent operates the headed full Chrome window for that profile.
4. If the profile is already signed in, continue. Ask the human only when a login or host-blocked step cannot be completed by the Agent.

Do not treat `last_used` as consent. Do not keep a permanent default profile unless the user states one for that task. Do not copy listed emails into Git or handoff notes.
