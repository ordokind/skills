---
name: skill-size-audit
description: Audit the size of local Agent Skills before installing, syncing, or publishing them. Find oversized skills, CSV-heavy assets, largest files, and duplicate skill folder names. 中文关键词 技能体积检查、CSV 大文件、技能目录重名。
license: MIT
metadata:
  version: "2.0.1"
  copyright: "Copyright (c) 2026 深圳市智序信息技术有限公司 / Shenzhen OrdoKind Information Technology Co., Ltd."
---

# Audit skill size

Requires Node.js 20+ and npm. The first run needs access to the public npm registry or a prepopulated npm cache.

1. Use the local directory the user selected. If no directory was given and the user wants to audit their installed skills, use `$HOME/.agents/skills`. Use the real source directory for symlinked skills. Ask for the root if the intended scope is ambiguous.
2. Set `scan_root` to that directory, then run the pinned public CLI. Keep the directory quoted. The defaults are 50 MiB per skill and the five largest files. Change the limits only when the user provides a budget or output limit.

   ```bash
   npm exec --yes --ignore-scripts --registry=https://registry.npmjs.org/ --package=@ordokind/cli@0.1.0 -- ordokind skills audit "$scan_root" --json --max-mib 50 --top 5
   ```

3. Interpret the exit code and JSON together. Exit `0` means clean. Exit `1` means findings were detected. Exit `2` means the input was invalid or the scan incomplete. If npm fails or no JSON report is produced, report the execution failure.
4. Report the skill count, oversized or duplicate folders, total CSV bytes where relevant, and the largest files. Use paths relative to the root and omit sensitive filenames from shared reports. A skill is a directory containing a regular `SKILL.md`. Each asset counts toward its nearest enclosing skill, and duplicate names are compared by folder name ignoring case.

The scan reads filesystem metadata, skips `.git`, `.private`, and symlinks, and makes no changes to the scanned tree. It measures logical file size and does not assess script safety or delete files.
