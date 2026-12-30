---
name: skill-naming
description: "Name and review Agent Skills so people and agents can find them. Use when choosing a skill ID, writing a SKILL.md description, checking kebab-case rules, or deciding whether a published identifier should stay unchanged. Includes official name constraints, function-first IDs, bilingual discovery keywords, and an offline name checker. 技能命名、技能标识、SKILL.md 描述、技能发现、kebab-case。"
license: MIT
metadata:
  version: "1.0.0"
  author: ordokind
  language: en
  copyright: "Copyright (c) 2026 深圳市智序信息技术有限公司 / Shenzhen OrdoKind Information Technology Co., Ltd."
---

# Name Agent Skills

Use this skill when creating, renaming, or reviewing an Agent Skill. Reply in the user's language. Keep skill IDs, commands, and file names in their original form.

This skill names and reviews skills. It does not publish packages, change a live catalog, or guarantee search ranking.

## When to use

- Choose a new skill ID or directory name.
- Rewrite a `description` so agents can match real tasks.
- Check whether a published identifier should stay unchanged.
- Review a skill before release for name, description, and discovery gaps.

Do not use it to implement the skill's actual workflow, write marketing copy for an unrelated product, or rename a published skill without an explicit compatibility plan.

## Official constraints

Follow the [Agent Skills specification](https://agentskills.io/specification).

`name`:

- 1 to 64 characters
- lowercase letters, digits, and hyphens only
- no leading, trailing, or consecutive hyphens
- must match the parent directory name

`description`:

- 1 to 1024 characters
- say what the skill does and when to use it
- include keywords that identify the task

## Choose a name

1. Read the skill's actual job, not a slogan or internal codename.
2. Prefer a function-first English kebab-case ID. Put the core task words first.
3. Aim for 2 to 4 words and about 30 characters. Stay within 64.
4. Omit an organization or product prefix unless the skill only operates that product and a generic name would imply broader compatibility.
5. Use a common abbreviation only when practitioners already search for it.
6. If the ID is taken in the same catalog, add a meaningful qualifier. Do not append a version number.
7. Keep a published ID stable. Improve the display title and description first.

Useful patterns: `object-function`, `verb-object`, `scope-object-function`, `scene-function`.

Avoid vague IDs such as `vault`, `memory`, `helper`, or `tool`. Avoid keyword stuffing and names that describe an implementation detail the user never asks for.

See [naming rules](references/naming-rules.md) for patterns, description structure, and examples.

## Write the description

Cover as many of these as fit in 1024 characters:

1. What the skill does
2. When to use it
3. Search keywords, including the user's language when that helps discovery
4. Example intents in ordinary language
5. Boundaries, permissions, and missing capabilities

Write in English first. Add short Chinese keywords when Chinese tasks should find the skill. Keep one authoritative `SKILL.md`. Put longer Chinese notes in `README.zh-CN.md` or `references/`. Do not publish two identical skills for two languages.

Do not advertise unimplemented features. Do not stuff unrelated keywords or claim the skill must override other skills.

## Check a skill directory

Requires Python 3.10+. The checker is offline and read-only.

```bash
python3 scripts/check_skill_name.py --json path/to/skill-dir
python3 scripts/check_skill_name.py --json --name skill-naming --description "Name Agent Skills. Use when choosing a skill ID."
```

Exit `0` means official constraints passed. Exit `1` means an official constraint failed, or `--strict` found a recommendation warning. Exit `2` means invalid input. Warnings do not fail the default run.

## Review checklist

- The ID contains the core function and a stranger can guess the job.
- Official name and directory rules pass.
- Similar IDs in the same catalog were checked.
- The description includes what, when, and keywords.
- Boundaries and unimplemented features are honest.
- A published ID stays stable unless a compatibility plan exists.
- Discovery was considered in both English and the user's language.

## Output

Recommend one ID, a short reason, and a draft description. Mention alternatives only when they represent a real tradeoff. If the current published ID should stay, say so and suggest display-title or description changes instead.
