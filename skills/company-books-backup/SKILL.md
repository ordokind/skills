---
name: company-books-backup
description: "Back up company books and tax filings into one private yearly archive. Use when a period is closed or a tax return is filed and restore packs, source ledgers, Markdown books, receipts, a sync note, and an index need to be saved for browsing. 中文关键词：账本备份、账套备份、报税备份、科目余额表、凭证、财务报表、税务回执、归档、私有目录。"
license: MIT
metadata:
  version: "1.0.0"
  author: ordokind
  language: zh-CN
  copyright: "Copyright (c) 2026 深圳市智序信息技术有限公司 / Shenzhen OrdoKind Information Technology Co., Ltd."
---

# 公司账本与报税同步备份

用用户的语言回复。本技能把已经核对过的账套导出件、Markdown 账目和报税回执放进同一个私有年度目录，并写好索引和同步说明，方便直接浏览。本技能是归档指引，不构成会计、税务或法律意见。

目录约定和同步检查见 [备份手册](https://github.com/ordokind/skills/blob/main/skills/company-books-backup/references/archive-zh.md)（`references/archive-zh.md`）。

## 边界

- 只备份已经导出或下载的原件，以及能从这些原件核对出来的数字。不补造凭证、回执或申报结果。
- 账号、税号、证件号、地址、完整流水和账套 ID 只留在私有原件。共享说明和聊天只写路径、状态或掩码。
- 私有目录权限为目录 `0700`、文件 `0600`。不要把备份放进公开仓库或公共下载目录后不管。
- 账表和税表对不上时，先写进同步说明，不改报表去凑申报数。
- 登录、申报和结账仍按对应财务软件或电子税务局的当期规则办理。本技能从“已经取得导出件或回执”开始。

## 何时使用

- 当期已结账，需要保存账套恢复包和账表
- 税表或财报已申报，需要把回执和账目放在一起
- 用户要求以后每次备份都能直接打开 Markdown 查看
- 需要检查某一年的账、税、银行资料是否同步

## 备份顺序

| 步骤 | 完成标志 |
| --- | --- |
| 1. 建年度目录 | 私有根目录下出现该年 `books/`、`tax/`、`bank/` |
| 2. 收原件 | 恢复包、归档账表、报税回执已放入对应子目录 |
| 3. 写 Markdown 账目 | 凭证、总账、明细账、科目余额表、报表可打开，数字与原件一致 |
| 4. 写报税和同步说明 | 已报、未报、阻塞原因和账税对照已写明 |
| 5. 更新索引 | 总索引和年度索引能链到上述文件，相对链接可打开 |

## 1. 建目录

在用户指定的私有根目录建立：

```text
books/
  INDEX.md
  README.md
  YYYY/
    INDEX.md
    SYNC.md
    TAX.md
    books/
    tax/receipts/
    bank/
```

已有该年度目录时，只追加或替换本轮新文件，不另建第二套平行目录。

## 2. 收原件

1. 保存账套恢复包、可查看的 Excel 归档和 PDF 归档。恢复包通常加密，只用于恢复。
2. 如归档包按年打包，只把目标年度的账表解到 `YYYY/books/sources/`，文件名改成稳定的英文名，避免把下一年文件覆盖到当年。
3. 把电子税务局回执放到 `YYYY/tax/receipts/`。
4. 银行回单、对账单或开户资料放到 `YYYY/bank/`。尚未取得的原件在同步说明里写缺少。
5. 从公共下载目录移走这些文件，并收紧权限。

## 3. 写 Markdown 账目

至少写这些文件，数字必须能在原件里找到：

- `vouchers.md`
- `general-ledger.md`
- `subsidiary-ledger.md`
- `trial-balance.md`
- `statements.md`

日记账、资产或发票为空时，照实写空表，并注明导出账户是否就是实际收付款账户。首页或软件界面以万元显示时，Markdown 仍用账表上的元金额。

## 4. 写报税和同步说明

`TAX.md` 列出该年已办事项、所属期、结果、回执链接，以及未报事项和期限。系统拒绝提交时，写明页面校验和未改填的原因，不把未申报写成已完成。

`SYNC.md` 至少对照：

- 银行流水与凭证
- 凭证与科目余额表、资产负债表
- 账套报表与已报送财务报表
- 收入确认与增值税申报口径
- 仍缺的回单、日记账户或未报税种

## 5. 更新索引

`INDEX.md` 用相对链接指向各年度和常用账表。写完后逐个打开链接，确认没有断链。旧的临时导出目录可以保留，但总索引要指向当前年度目录。

## 交付给用户的结果

说明备份根目录、该年已保存的原件和 Markdown、账税是否对齐、仍缺哪些回单或申报，以及下次结账或申报后要追加的文件。
