#!/usr/bin/env python3
"""Offline checker for Agent Skill names and descriptions. Python 3.10+."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION_RE = re.compile(r"(?:^|-)v\d+(?:-\d+)*$")
WORD_RE = re.compile(r"[a-z0-9]+")
VAGUE = {
    "assistant",
    "data",
    "documents",
    "files",
    "general",
    "helper",
    "magic",
    "memory",
    "skill",
    "smart",
    "tool",
    "tools",
    "utils",
    "vault",
}
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)


def finding(level, code, message):
    return {"level": level, "code": code, "message": message}


def parse_frontmatter(text):
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("SKILL.md is missing YAML frontmatter")
    data = {}
    key = None
    folded = []
    mode = None
    for raw in match.group(1).splitlines():
        if mode == "fold":
            if raw.startswith(" ") or raw.startswith("\t") or raw == "":
                folded.append(raw.strip())
                continue
            data[key] = " ".join(part for part in folded if part)
            mode = None
            key = None
            folded = []
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith(" ") or raw.startswith("\t"):
            continue
        if ":" not in raw:
            continue
        name, value = raw.split(":", 1)
        name = name.strip()
        value = value.strip()
        if value in {">", "|", ">-", "|-"}:
            key = name
            mode = "fold"
            folded = []
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        data[name] = value
    if mode == "fold" and key:
        data[key] = " ".join(part for part in folded if part)
    return data


def check_name(name, directory=None, brand=None):
    items = []
    if not isinstance(name, str) or not name:
        items.append(finding("error", "name_missing", "name is required"))
        return items
    if not 1 <= len(name) <= 64:
        items.append(finding("error", "name_length", "name must be 1 to 64 characters"))
    if not NAME_RE.fullmatch(name):
        items.append(
            finding(
                "error",
                "name_charset",
                "name must be lowercase kebab-case without leading, trailing, or consecutive hyphens",
            )
        )
    if directory is not None and name != directory:
        items.append(finding("error", "name_directory", "name must match the skill directory"))
    words = WORD_RE.findall(name)
    if len(name) > 30:
        items.append(finding("warning", "name_long", "prefer 30 characters or fewer"))
    if words and not 2 <= len(words) <= 4:
        items.append(finding("warning", "name_word_count", "prefer 2 to 4 words"))
    if VERSION_RE.search(name):
        items.append(finding("warning", "name_version", "keep the version out of the skill ID"))
    if len(words) == 1 and words[0] in VAGUE:
        items.append(finding("warning", "name_vague", "single vague words are hard to discover"))
    if brand:
        prefix = brand.strip().lower().strip("-")
        if prefix and (name == prefix or name.startswith(prefix + "-")):
            items.append(
                finding(
                    "warning",
                    "name_brand_prefix",
                    "omit the brand prefix unless the skill only operates that product",
                )
            )
    return items


def check_description(description):
    items = []
    if not isinstance(description, str) or not description.strip():
        items.append(finding("error", "description_missing", "description is required"))
        return items
    text = description.strip()
    if len(text) > 1024:
        items.append(finding("error", "description_length", "description must be at most 1024 characters"))
    lowered = text.lower()
    when_markers = ("use when", "use for", "when ", "适用于", "用于", "指导", "当")
    if not any(marker in lowered or marker in text for marker in when_markers):
        items.append(finding("warning", "description_when", "say when the skill should be used"))
    if not re.search(r"[\u4e00-\u9fff]", text):
        items.append(
            finding(
                "warning",
                "description_keywords",
                "add short Chinese keywords when Chinese tasks should find the skill",
            )
        )
    return items


def inspect_path(path):
    target = Path(path)
    if not target.exists():
        raise ValueError("path does not exist")
    if target.is_file():
        if target.name != "SKILL.md":
            raise ValueError("file input must be SKILL.md")
        skill_md = target
        directory = target.parent.name
    else:
        skill_md = target / "SKILL.md"
        directory = target.name
        if not skill_md.is_file():
            raise ValueError("skill directory must contain SKILL.md")
    data = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    return data.get("name"), data.get("description"), directory


def report(name, description, directory, brand, strict):
    findings = check_name(name, directory=directory, brand=brand)
    findings.extend(check_description(description))
    errors = [item for item in findings if item["level"] == "error"]
    warnings = [item for item in findings if item["level"] == "warning"]
    failed = bool(errors) or (strict and bool(warnings))
    return {
        "name": name,
        "directory": directory,
        "description_chars": len(description.strip()) if isinstance(description, str) else 0,
        "ok": not failed,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", help="skill directory or SKILL.md")
    parser.add_argument("--name", help="skill ID to check without reading a directory")
    parser.add_argument("--description", help="description to check with --name")
    parser.add_argument("--brand", help="optional brand prefix to warn about")
    parser.add_argument("--strict", action="store_true", help="treat recommendation warnings as failures")
    parser.add_argument("--json", action="store_true", help="write one JSON object to stdout")
    args = parser.parse_args(argv)

    try:
        if args.path and (args.name or args.description):
            raise ValueError("use either a path or --name/--description")
        if args.path:
            name, description, directory = inspect_path(args.path)
        elif args.name:
            name, description, directory = args.name, args.description or "", None
        else:
            raise ValueError("provide a skill path or --name")
        result = report(name, description, directory, args.brand, args.strict)
    except (OSError, UnicodeError, ValueError) as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "ok" if result["ok"] else "failed"
        print(f"{status}: {result['name']}")
        for item in result["errors"] + result["warnings"]:
            print(f"{item['level']}: {item['code']}: {item['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
