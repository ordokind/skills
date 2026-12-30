# Skill naming rules

These notes expand the workflow in `SKILL.md`. Official constraints come from the Agent Skills specification. Ranking on any catalog is unverified.

## Discovery layers

| Stage | What matters | Goal |
| --- | --- | --- |
| A person searches a catalog | name, title, keywords, description | the skill can be found |
| An agent looks up a skill | function words, keywords, directory | the skill can be retrieved |
| An agent auto-invokes a skill | `name`, `description`, task context | the skill is used for the right job |
| A person decides to install | explanation, examples, trust | the skill is worth installing |

`name` and `description` are loaded first. Treat them as the discovery surface.

## Recommended ID rules

| Rule | Recommendation |
| --- | --- |
| Word count | Prefer 2 to 4 English words |
| Length | Prefer 30 characters or fewer; never exceed 64 |
| Language | English kebab-case |
| Brand prefix | Omit by default |
| Core keywords | Place them first |
| Scope | One skill, one clear user job |
| Abbreviations | Use only common industry forms |
| Stability | Keep a published ID unless compatibility is planned |
| Collision | Add a meaningful qualifier |

## Patterns

| Pattern | Example |
| --- | --- |
| object + function | `expense-tracker` |
| scope + object + function | `personal-data-vault` |
| tech + object + function | `ai-chat-handoff` |
| verb + object | `compare-ai-answers` |
| trait + object | `cross-ai-memory` |
| scene + function | `family-shopping-list` |
| domain + action | `skill-naming` |

## Weak IDs

| ID | Why it is weak |
| --- | --- |
| `vault` | too broad |
| `memory` | ambiguous and collision-prone |
| `smart-super-ai-tool` | no clear task |
| `personal-data-vault-v2` | version belongs in metadata, not the ID |
| `ai-memory-data-vault-manager-assistant` | keyword stuffing |

Keep a product prefix when the skill only works with that product. Example: a skill that reads one vendor's vault should not look like a generic vault skill.

## Description template

```yaml
description: >
  Search authorized personal notes and project documents.
  Use when the user asks for saved information or earlier decisions.
  Requires an authorized connection or user-provided context.
  个人知识库、历史笔记、项目文档。
```

Stay within 1024 characters. English first, then short keywords in the user's language when needed.

## Language split

| Surface | Language |
| --- | --- |
| Skill ID | English |
| `description` | English, plus short discovery keywords |
| `SKILL.md` body | One language for instructions; English by default |
| `README.md` | English |
| `README.zh-CN.md` | Chinese notes for people |
| Reply to the user | The user's language |

Do not keep two `SKILL.md` files, and do not publish two identical skills for two languages.

## Published IDs

If users already install a skill by ID, keep that ID. Change the display title, description, README, and examples first. A rename needs a compatibility plan for directories, install commands, and upgrades.

## Examples

Good:

- Task: name a new skill. ID: `skill-naming`.
- Task: operate a local Chrome window. ID: `operate-chrome`.
- Task: audit skill folder size. ID: `skill-size-audit`.

Keep:

- A published ID such as `example-vault` if installs already depend on it.

Revise:

- `helper` → `review-skill-names`
- `my-company-ai-tool` → `compare-ai-answers`
