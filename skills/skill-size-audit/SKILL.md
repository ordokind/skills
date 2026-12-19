---
name: skill-size-audit
description: Measure installed Agent Skills offline, flag large assets and duplicate folders, and compare before and after snapshots for runtime downloads. 中文关键词 技能体积检查、延迟下载、资源同步、缓存增长。
license: MIT
metadata:
  version: "3.0.0"
  copyright: "Copyright (c) 2026 深圳市智序信息技术有限公司 / Shenzhen OrdoKind Information Technology Co., Ltd."
---

# Audit skill size

Requires Python 3.10+ on Linux, macOS, or WSL. Use the bundled auditor from this skill's installed directory. Audit a real directory chosen by the user. For symlinked skills, use the approved source folder. Ask for the scan root when scope is unclear.

```bash
python3 -I "$skill_dir/scripts/audit.py" "$scan_root" --max-mib 50 --top 5
```

Report counts, logical bytes, allocated bytes, CSV bytes and findings using the opaque IDs in the JSON. The auditor only reads filesystem metadata. Use exit status 0 for a complete scan without findings, 1 for findings, and 2 for invalid input or an incomplete scan. Keep local reports local unless the user requests sharing.

## Runtime resources

A fresh install measures the files present at that moment. A script-name hint for sync, fetch, download, or bootstrap means growth is possible. An absent hint leaves runtime behavior unknown. Treat the skill's documentation or the user's description as supporting context, without executing or fetching anything from the audited skill.

For a measured comparison, save the JSON at a new user-approved local path outside the scanned tree, then repeat the audit with that baseline after the user runs their normal workflow. A complete report with exit 1 is a valid baseline.

```bash
python3 -I "$skill_dir/scripts/audit.py" "$scan_root" > "$baseline_file"
python3 -I "$skill_dir/scripts/audit.py" "$scan_root" --baseline "$baseline_file" --growth-mib 5
```

Report the before and after sizes and the per-skill byte and file deltas. Describe the difference as observed growth for that run. Measure external cache directories separately with a disk-usage tool. They are outside this skill scan. If no earlier baseline exists, record today's result and explain that the original install size cannot be reconstructed from it.
