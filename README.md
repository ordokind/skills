# OrdoKind Skills

Public Agent Skills by OrdoKind. Each skill carries its own license and installation requirements.

智序公开技能仓。每项技能均附独立许可与运行说明。

## Skill Size Audit · 技能体积检查

Find oversized skills, CSV-heavy assets, large files, and duplicate skill directory names. The skill runs the version-pinned OrdoKind CLI on Node.js 20+.

检查本地技能目录的大小、CSV 文件体积、大文件和重名目录。技能通过固定版本的 OrdoKind CLI 执行检查，需要 Node.js 20+。

```bash
npx skills add ordokind/skills --skill skill-size-audit
```

See the [skill instructions](skills/skill-size-audit/SKILL.md) and [MIT license](skills/skill-size-audit/LICENSE).

The current release is `skill-size-audit/v2.0.1`. Each skill records its own semantic version and copyright in `SKILL.md` and carries a `LICENSE`.
