#!/usr/bin/env python3
"""Prepare or check an opt-in, machine-local Chrome profile record. Read only."""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from chrome_platform import ROOTS
from list_chrome_profiles import load_local_state


def describe(root: Path, directory: str) -> dict:
    if not re.fullmatch(r"Default|Profile [0-9]+", directory):
        raise ValueError("invalid directory")
    path = root / directory
    if path.is_symlink() or not path.is_dir():
        raise ValueError("profile directory missing or redirected")
    entry = load_local_state(root)["profile"]["info_cache"][directory]
    name = entry["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("missing display name")
    # Detect common directory replacements even when the same number is reused.
    stat = path.stat()
    return dict(directory=directory, profile_path=str(path), display_name=name,
                directory_id=f"{stat.st_dev}:{stat.st_ino}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--user-data-dir", type=Path,
                        default=ROOTS[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", type=Path, help="Check a trusted local record.")
    mode.add_argument("--prepare", type=Path, metavar="PROFILE_PATH",
                      help="Exact Profile Path verified in chrome://version/ after selection.")
    args = parser.parse_args()
    root = args.user_data_dir.expanduser().absolute()
    try:
        if not args.project.strip():
            raise ValueError
        if args.prepare:
            info = describe(root, args.prepare.name)
            if str(args.prepare) != info["profile_path"]:
                raise ValueError
            result = dict(project=args.project, verified_on=date.today().isoformat(), **info)
        else:
            saved = json.loads(args.check.read_text(encoding="utf-8"))
            if saved["project"] != args.project:
                raise ValueError
            info = describe(root, saved["directory"])
            if any(saved[k] != v for k, v in info.items()):
                raise ValueError
            result = dict(status="local_match", directory=info["directory"],
                          profile_path=info["profile_path"])
    except (KeyError, TypeError, ValueError, OSError, SystemExit, AttributeError):
        print("Profile unverified. Confirm or create a dedicated profile and recheck "
              "Profile Path in chrome://version/.", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
