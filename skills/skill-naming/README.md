# Skill Naming

Name and review Agent Skills so people and agents can find the right skill.

Use this package when choosing a skill ID, writing a `SKILL.md` description, or checking kebab-case rules. The bundled checker runs offline with Python 3.10+.

```bash
npx skills add ordokind/skills --skill skill-naming
python3 scripts/check_skill_name.py --json path/to/skill-dir
```

Current release is `skill-naming/v1.0.0`. See [SKILL.md](SKILL.md), the [naming rules](references/naming-rules.md), and the [MIT license](LICENSE).

The checker validates official name and description constraints and reports recommendation warnings. It does not publish skills or measure catalog ranking.
