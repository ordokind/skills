# 柠檬云财税首次建账

在柠檬云财务软件里新建账套、按已核对流水录入首笔凭证，并核对科目余额表和资产负债表。

- 权威执行指令：[SKILL.md](https://github.com/ordokind/skills/blob/main/skills/ningmengyun-bookkeeping/SKILL.md)
- 字段和页面路径：[首次建账手册](https://github.com/ordokind/skills/blob/main/skills/ningmengyun-bookkeeping/references/first-books-zh.md)

## 适用

- 新公司准备用该软件开始记账
- 需要先核银行流水、实收资本和纳税人类型，再保存账套
- 来源尚未确认的入账需要先挂往来，而不是直接记收入

登录、保存和申报由账套负责人确认。账号、税号和回单留在私有目录。

```bash
npx skills add ordokind/skills --skill ningmengyun-bookkeeping
```

当前版本为 `ningmengyun-bookkeeping/v1.0.0`，许可为 [MIT](https://github.com/ordokind/skills/blob/main/skills/ningmengyun-bookkeeping/LICENSE)。
