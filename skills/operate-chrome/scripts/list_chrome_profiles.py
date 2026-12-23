#!/usr/bin/env python3
"""List local Chrome/Chromium profiles, including signed-in emails, without cookies."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DEFAULT_USER_DATA_DIRS = (
    Path.home() / ".config" / "google-chrome",
    Path.home() / ".config" / "google-chrome-beta",
    Path.home() / ".config" / "google-chrome-unstable",
    Path.home() / ".config" / "chromium",
)

SAFE_FIELDS = (
    "directory",
    "name",
    "gaia_name",
    "email",
    "path",
    "exists",
    "last_used",
    "last_active",
    "signed_in",
    "is_using_default_name",
)


def eprint(*args: object) -> None:
    print(*args, file=sys.stderr)


def discover_user_data_dirs(explicit: str | None) -> list[Path]:
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_dir():
            raise SystemExit(
                f"user-data-dir not found: {path}. "
                "Pass an existing Chrome user data directory, "
                "for example --user-data-dir ~/.config/google-chrome"
            )
        return [path]
    found = [path for path in DEFAULT_USER_DATA_DIRS if path.is_dir()]
    if not found:
        raise SystemExit(
            "No Chrome/Chromium user data directory found. "
            "Tried: " + ", ".join(str(p) for p in DEFAULT_USER_DATA_DIRS)
        )
    return found


def load_local_state(user_data_dir: Path) -> dict[str, Any]:
    local_state = user_data_dir / "Local State"
    if not local_state.is_file():
        raise SystemExit(
            f"Local State missing under {user_data_dir}. "
            "Open Chrome once for this user data directory, then retry."
        )
    try:
        return json.loads(local_state.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Local State is not valid JSON: {local_state}: {exc}") from exc


def profile_dirs_on_disk(user_data_dir: Path) -> set[str]:
    names: set[str] = set()
    for entry in user_data_dir.iterdir():
        if not entry.is_dir():
            continue
        if entry.name == "Default" or entry.name.startswith("Profile "):
            names.add(entry.name)
    return names


def next_profile_directory(existing: set[str]) -> str:
    # Chrome does not reuse deleted profile numbers.
    numbers = []
    for name in existing:
        if name.startswith("Profile "):
            suffix = name.split(" ", 1)[1]
            if suffix.isdigit():
                numbers.append(int(suffix))
    if not existing:
        return "Default"
    next_index = (max(numbers) + 1) if numbers else 1
    return f"Profile {next_index}"


def collect_profiles(user_data_dir: Path) -> dict[str, Any]:
    state = load_local_state(user_data_dir)
    profile_state = state.get("profile") or {}
    info_cache = profile_state.get("info_cache") or {}
    last_used = profile_state.get("last_used") or ""
    last_active = list(profile_state.get("last_active_profiles") or [])
    on_disk = profile_dirs_on_disk(user_data_dir)
    directories = sorted(set(info_cache) | on_disk, key=_profile_sort_key)

    profiles = []
    for directory in directories:
        meta = info_cache.get(directory) or {}
        path = user_data_dir / directory
        email = (meta.get("user_name") or "").strip()
        gaia_name = (meta.get("gaia_name") or "").strip()
        profiles.append(
            {
                "directory": directory,
                "name": meta.get("name") or "",
                "gaia_name": gaia_name,
                "email": email,
                "path": str(path),
                "exists": path.is_dir(),
                "last_used": directory == last_used,
                "last_active": directory in last_active,
                "signed_in": bool(email or meta.get("gaia_id")),
                "is_using_default_name": bool(meta.get("is_using_default_name")),
            }
        )

    return {
        "user_data_dir": str(user_data_dir),
        "last_used": last_used,
        "last_active_profiles": last_active,
        "profile_count": len(profiles),
        "next_profile_directory": next_profile_directory(on_disk | set(info_cache)),
        "profiles": profiles,
    }


def _profile_sort_key(directory: str) -> tuple[int, int | str]:
    if directory == "Default":
        return (0, 0)
    if directory.startswith("Profile "):
        suffix = directory.split(" ", 1)[1]
        if suffix.isdigit():
            return (1, int(suffix))
    return (2, directory)


def filter_profiles(
    profiles: list[dict[str, Any]],
    query: str | None = None,
    directory: str | None = None,
    active_only: bool = False,
    signed_in_only: bool = False,
) -> list[dict[str, Any]]:
    matched = profiles
    if directory is not None:
        matched = [item for item in matched if item["directory"] == directory]
    if active_only:
        matched = [item for item in matched if item.get("last_active")]
    if signed_in_only:
        matched = [item for item in matched if item.get("signed_in")]
    if not query:
        return matched
    needle = query.casefold()
    result = []
    for item in matched:
        haystacks = (
            item["directory"],
            item["name"],
            item.get("gaia_name", ""),
            item["email"],
            item["path"],
        )
        if any(needle in str(value).casefold() for value in haystacks):
            result.append(item)
    return result


def select_fields(item: dict[str, Any], fields: list[str] | None) -> dict[str, Any]:
    if not fields:
        return item
    unknown = [field for field in fields if field not in SAFE_FIELDS]
    if unknown:
        raise SystemExit(
            "Unknown --fields value(s): "
            + ", ".join(unknown)
            + ". Allowed: "
            + ", ".join(SAFE_FIELDS)
        )
    return {field: item[field] for field in fields}


def emit_text(payload: dict[str, Any], explicit_fields: list[str] | None = None) -> None:
    print(f"user_data_dir: {payload['user_data_dir']}")
    print(f"last_used: {payload['last_used'] or '-'}")
    print(f"next_profile_directory: {payload['next_profile_directory']}")
    print(f"profile_count: {payload['profile_count']}")
    default_hidden = {"is_using_default_name", "gaia_name"}
    for item in payload["profiles"]:
        if explicit_fields:
            print("\t".join(str(item.get(field, "-")) for field in explicit_fields))
            continue
        flags = []
        if item.get("last_used"):
            flags.append("last_used")
        if item.get("last_active"):
            flags.append("last_active")
        if item.get("signed_in"):
            flags.append("signed_in")
        if "exists" in item and not item["exists"]:
            flags.append("missing_dir")
        display_name = item.get("name") or "-"
        gaia_name = (item.get("gaia_name") or "").strip()
        if gaia_name and (
            display_name == "Your Chrome" or item.get("is_using_default_name")
        ):
            display_name = f"{display_name} ({gaia_name})"
        columns = [
            item.get("directory", "-"),
            display_name,
            item.get("email") or "-",
            ",".join(flags) if flags else "-",
            item.get("path", "-"),
        ]
        extra = [
            f"{key}={item[key]}"
            for key in item
            if key
            not in {
                "directory",
                "name",
                "email",
                "path",
                "last_used",
                "last_active",
                "signed_in",
                "exists",
                *default_hidden,
            }
        ]
        print("\t".join(str(value) for value in columns + extra))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "List local Chrome profiles for Agent use. "
            "Prints signed-in emails for profile selection. "
            "Does not print cookies or passwords."
        )
    )
    parser.add_argument(
        "--user-data-dir",
        help="Chrome user data directory. Defaults to the first existing standard location.",
    )
    parser.add_argument(
        "--query",
        help="Filter by profile directory, display name, GAIA name, email, or path substring.",
    )
    parser.add_argument(
        "--directory",
        help="Exact case-sensitive profile directory match (for example 'Profile 1' or 'Default').",
    )
    parser.add_argument(
        "--active-only",
        action="store_true",
        help="Only return profiles present in last_active_profiles.",
    )
    parser.add_argument(
        "--signed-in-only",
        action="store_true",
        help="Only return profiles marked as signed_in.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=50,
        help="Maximum number of profiles to return (default: 50).",
    )
    parser.add_argument(
        "--fields",
        help="Comma-separated profile fields to include in --json output.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Write machine-readable JSON to stdout.",
    )
    parser.add_argument(
        "--all-user-data-dirs",
        action="store_true",
        help="Scan every standard Chrome/Chromium user data directory that exists.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.limit < 1:
        eprint("--limit must be >= 1. Example: --limit 20")
        return 2

    fields = None
    if args.fields:
        fields = [part.strip() for part in args.fields.split(",") if part.strip()]

    if args.all_user_data_dirs and args.user_data_dir:
        eprint("Use either --user-data-dir or --all-user-data-dirs, not both.")
        return 2

    try:
        if args.all_user_data_dirs:
            user_data_dirs = discover_user_data_dirs(None)
        else:
            user_data_dirs = discover_user_data_dirs(args.user_data_dir)
            if not args.user_data_dir:
                user_data_dirs = user_data_dirs[:1]
    except SystemExit as exc:
        eprint(str(exc))
        return 2

    reports = []
    for user_data_dir in user_data_dirs:
        try:
            report = collect_profiles(user_data_dir)
        except SystemExit as exc:
            eprint(str(exc))
            return 2
        matched = filter_profiles(
            report["profiles"],
            query=args.query,
            directory=args.directory,
            active_only=args.active_only,
            signed_in_only=args.signed_in_only,
        )
        try:
            report["profiles"] = [
                select_fields(item, fields) for item in matched[: args.limit]
            ]
        except SystemExit as exc:
            eprint(str(exc))
            return 2
        report["profile_count"] = len(matched)
        report["returned_count"] = len(report["profiles"])
        reports.append(report)

    payload: dict[str, Any]
    if len(reports) == 1:
        payload = reports[0]
    else:
        payload = {"user_data_dirs": reports}

    if args.json:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        if len(reports) == 1:
            emit_text(reports[0], explicit_fields=fields)
        else:
            for index, report in enumerate(reports):
                if index:
                    print()
                emit_text(report, explicit_fields=fields)
    return 0


if __name__ == "__main__":
    sys.exit(main())
