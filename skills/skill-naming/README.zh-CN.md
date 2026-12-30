# 技能命名

给 Agent Skill 起一个人和 Agent 都能找到的名字，并检查 `SKILL.md` 的名称与描述。

适用于新技能命名、改写描述、核对 kebab-case 规则，以及判断已发布标识是否应保持不变。附带的检查器使用 Python 3.10+，离线只读。

```bash
npx skills add ordokind/skills --skill skill-naming
python3 scripts/check_skill_name.py --json path/to/skill-dir
```

当前版本为 `skill-naming/v1.0.0`。执行说明见 [SKILL.md](SKILL.md)，细则见 [命名规则](references/naming-rules.md)，许可为 [MIT](LICENSE)。

检查器核验官方名称和描述约束，并报告推荐项警告。它不负责发布技能，也不测量目录排名。
