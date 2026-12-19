# OrdoKind Skills

Public Agent Skills by OrdoKind. Each skill carries its own license and installation requirements.

智序公开技能仓。每项技能均附独立许可与运行说明。

## Skill Size Audit · 技能体积检查

Find oversized skills, CSV-heavy assets, and duplicate skill folders. Compare disk usage before and after a skill loads additional resources. The bundled auditor runs offline with Python 3.10+ on Linux, macOS, or WSL.

检查技能体积、CSV 文件及重名目录。先记录安装基线，用户正常使用技能后再复扫，可定位动态资源增长。审计器仅读取文件系统元数据，跳过符号链接、.git 和 .private。

```bash
npx skills add ordokind/skills --skill skill-size-audit
```

Current release is `skill-size-audit/v3.0.0`. See the [skill instructions](skills/skill-size-audit/SKILL.md) and [MIT license](skills/skill-size-audit/LICENSE). The [older npm CLI](https://github.com/ordokind/cli) remains available separately.

The scan reports logical bytes and blocks allocated to each path. Hard-linked files can be counted more than once. A script-name hint is only a prompt to establish a baseline. For a private, human-operated terminal inspection, the auditor accepts `--show-paths`. Keep that output out of agent inputs and shared reports.
