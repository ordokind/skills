# 公司账本与报税备份手册

配合 [SKILL.md](https://github.com/ordokind/skills/blob/main/skills/company-books-backup/SKILL.md) 使用。

## 推荐目录

```text
<private-root>/books/
  INDEX.md
  README.md
  YYYY/
    INDEX.md
    SYNC.md
    TAX.md
    books/
      INDEX.md
      vouchers.md
      general-ledger.md
      subsidiary-ledger.md
      trial-balance.md
      journals.md
      assets.md
      statements.md
      sources/
        restore-pack.zip
        archive-excel.zip
        archive-pdf.zip
        excel/
        pdf/
    tax/
      INDEX.md
      receipts/
    bank/
      INDEX.md
```

`<private-root>` 由用户指定，常见为项目私有目录。目录 `0700`，文件 `0600`。

## 文件职责

| 文件 | 用途 |
| --- | --- |
| `INDEX.md` | 总入口和年度入口 |
| `README.md` | 浏览方法和以后备份的固定要求 |
| `SYNC.md` | 账、税、银行是否一致 |
| `TAX.md` | 已报、未报和回执链接 |
| `books/*.md` | 可直接阅读的账表 |
| `sources/` | 恢复包和导出原件 |
| `tax/receipts/` | 电子税务局回执 |
| `bank/` | 回单、对账单和开户资料 |

## 解包注意

有的财务软件把年度文件放进同一个压缩包，条目名可能使用反斜杠。先按目标年度筛选，再改成稳定文件名。不要按文件序号直接覆盖，否则下一年的 `01` 号文件会盖掉当年文件。

## 同步检查

1. 凭证借贷合计相等，并与科目余额表本期发生额一致。
2. 资产负债表资产合计等于负债和所有者权益合计。
3. 已报送财务报表的主要余额与账套报表一致。
4. 未确认归属的收款不记营业收入，也不因此把增值税应税收入写成有销售额。
5. 日记账账户与实际开户银行一致；不一致时在 `SYNC.md` 写明。
6. 未申报税种保持未完成，并写明系统校验或缺少的事实。

## 不要写入共享文档的内容

完整账号、税号、证件号、地址、回单原图、账套 ID 和恢复包内容。共享文档只保留私有路径和办理状态。
