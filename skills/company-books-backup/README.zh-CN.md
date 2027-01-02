# 公司账本与报税同步备份

把已核对的账套导出件、Markdown 账目和报税回执放进同一个私有年度目录，并写好索引和同步说明。

- 权威执行指令：[SKILL.md](https://github.com/ordokind/skills/blob/main/skills/company-books-backup/SKILL.md)
- 目录和同步检查：[备份手册](https://github.com/ordokind/skills/blob/main/skills/company-books-backup/references/archive-zh.md)

## 适用

- 当期已结账，需要保存恢复包和账表
- 税表或财报已申报，需要把回执和账目放在一起
- 以后每次备份都要能直接打开 Markdown 查看

只归档已经取得的原件。账号、税号和回执留在私有目录。

```bash
npx skills add ordokind/skills --skill company-books-backup
```

当前版本为 `company-books-backup/v1.0.0`，许可为 [MIT](https://github.com/ordokind/skills/blob/main/skills/company-books-backup/LICENSE)。
