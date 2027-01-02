# OrdoKind Skills

Public Agent Skills by OrdoKind. Each skill carries its own license and installation requirements.

智序公开技能仓。每项技能均附独立许可与运行说明。

## 跨 AI 取用已授权资料 · Authorized Context Retrieval

Use authorized Vault context when relevant, or prepare a reviewed handoff for a host without MCP. The Skill contains guidance only. The optional hosted connector is separately authorized and read-only; it does not read on-device profile fields.

在原来的 AI 里按需使用你授权的 Vault 摘要；未连接时可预览并复制交接卡。公开技能包不携带个人资料，连接器由用户独立授权。

安装标识为 `authorized-context-retrieval`。`authorized-context-retrieval/v0.3.3` · [Skill](skills/authorized-context-retrieval/SKILL.md) · [中文说明](skills/authorized-context-retrieval/README.zh-CN.md) · [MIT](skills/authorized-context-retrieval/LICENSE)

## Skill Size Audit · 技能体积检查

Find oversized skills, CSV-heavy assets, and duplicate skill folders. Compare disk usage before and after a skill loads additional resources. The bundled auditor runs offline with Python 3.10+ on Linux, macOS, or WSL.

检查技能体积、CSV 文件及重名目录。先记录安装基线，用户正常使用技能后再复扫，可定位动态资源增长。审计器仅读取文件系统元数据，跳过符号链接、.git 和 .private。

```bash
npx skills add ordokind/skills --skill skill-size-audit
```

Current release is `skill-size-audit/v3.0.0`. See the [skill instructions](skills/skill-size-audit/SKILL.md) and [MIT license](skills/skill-size-audit/LICENSE). The [older npm CLI](https://github.com/ordokind/cli) remains available separately.

The scan reports logical bytes and blocks allocated to each path. Hard-linked files can be counted more than once. A script-name hint is only a prompt to establish a baseline. For a private, human-operated terminal inspection, the auditor accepts `--show-paths`. Keep that output out of agent inputs and shared reports.

## Tencent Exmail DNS · 腾讯企业邮箱配置与验收

Map DNS fields, check mail authentication records and interpret a Gmail delivery test. Includes a Chinese walkthrough for Xinnet and WeCom.

按新网面板填写腾讯企业邮箱解析，定位 SPF 重复、DKIM 选择器与域名对齐问题，区分 DNS 生效和邮件实际验收。

```bash
npx skills add ordokind/skills --skill tencent-exmail-dns
```

[tencent-exmail-dns/v1.0.1](skills/tencent-exmail-dns/SKILL.md) · [中文指南](skills/tencent-exmail-dns/references/xinnet-zh.md) · [MIT](skills/tencent-exmail-dns/LICENSE)

## Tencent Exmail Free · 腾讯企业邮箱免费版规划与注册

Plan and register Tencent WeCom Mail Free to maximize all 3 free Public Mailboxes and 15 free alias slots (18 total public addresses), with Use Member isolation, console pitfalls, and a redacted alias-to-primary ledger.

规划并注册腾讯企业微信邮箱免费版，用满 3 个公共邮箱与 15 个免费别名（共 18 个免费公共地址），按业务分类挂别名，覆盖方案选型、后台避坑、客户端专用密码规划与脱敏别名台账。

```bash
npx skills add ordokind/skills --skill tencent-exmail-free
```

[tencent-exmail-free/v1.1.2](skills/tencent-exmail-free/SKILL.md) · [中文指南](skills/tencent-exmail-free/references/planning-and-setup-zh.md) · [中文说明](skills/tencent-exmail-free/README.zh-CN.md) · [MIT](skills/tencent-exmail-free/LICENSE)

## Zoho Mail Free · 自有域名免费企业邮箱（最高 150 个地址）

Register your domain first and confirm DNS control. Maximize Zoho Forever Free with up to 5 users x 30 addresses (150 free overseas-ready addresses), verify DNS records, isolate aliases cleanly, and test bidirectional delivery with an external inbox.

请先注册域名并确认权威 DNS 管理权限。面向海外平台规划并用满 Zoho 永久免费版 5 个用户 × 30 个地址（最高 150 个免费邮箱），按业务分类新建用户或挂别名，并做 DNS 核查与双向收发实测。

```bash
npx skills add ordokind/skills --skill zoho-mail-free
```

[zoho-mail-free/v1.2.0](skills/zoho-mail-free/SKILL.md) · [中文指南](skills/zoho-mail-free/references/setup-zh.md) · [中文说明](skills/zoho-mail-free/README.zh-CN.md) · [MIT](skills/zoho-mail-free/LICENSE)

## Cloud Identity Free · Google 企业身份注册

Register Google Cloud Identity Free on a domain that already receives mail. Verify the domain with a TXT record and keep the existing mail service.

在已经能收信的域名上注册 Google Cloud Identity Free。域名验证只加 TXT，保留现有邮件服务。

```bash
npx skills add ordokind/skills --skill cloud-identity-free
```

[cloud-identity-free/v1.0.0](skills/cloud-identity-free/SKILL.md) · [中文步骤](skills/cloud-identity-free/references/setup-zh.md) · [中文说明](skills/cloud-identity-free/README.zh-CN.md) · [MIT](skills/cloud-identity-free/LICENSE)

## Chrome Extension Publish · Chrome 扩展发布

Register a Chrome Web Store developer account, complete trader verification when required, and submit an extension for review. Keep the publisher brand name separate from the legal name on the business license.

注册 Chrome 网上应用店开发者账号，按需完成 Trader 认证，并提交扩展审核。发布者品牌名和营业执照法定名称分开填写。

```bash
npx skills add ordokind/skills --skill chrome-extension-publish
```

[chrome-extension-publish/v1.0.0](skills/chrome-extension-publish/SKILL.md) · [中文步骤](skills/chrome-extension-publish/references/publish-zh.md) · [中文说明](skills/chrome-extension-publish/README.zh-CN.md) · [MIT](skills/chrome-extension-publish/LICENSE)

## Operate Android · 操作安卓手机

Use ADB on Linux to inspect and operate an authorized phone. Recheck the screen before tapping and verify the result afterwards. Python 3.10+ and Android Platform Tools are required. Optional scrcpy supports mirroring and recording. Automated UTF-8 paste requires scrcpy 3.3.4.

先检查 USB 连接与授权，再按界面元素操作手机。页面变化后，旧的点击引用会失效。支持中文粘贴、投屏和录制。

```bash
npx skills add ordokind/skills --skill operate-android
```

[operate-android/v1.0.1](skills/operate-android/SKILL.md) · [中文指南](skills/operate-android/README.zh-CN.md) · [MIT](skills/operate-android/LICENSE)

## Operate iPhone · 操作 iPhone / iPad

Install and start the local iPhone or iPad control service when it is missing, then report device count and lock state and operate a paired device. Covers macOS, Linux, experimental Windows 11, and a WSL check. Unlocking, pairing and Developer Mode stay with the device owner.

先安装并启动本机控制服务，再报告设备数和锁屏状态，然后操作已配对设备。覆盖 macOS、Linux、实验性 Windows 11 和 WSL 检查。配对、解锁和开发者模式由机主完成。

```bash
npx skills add ordokind/skills --skill operate-iphone
```

[operate-iphone/v1.1.0](skills/operate-iphone/SKILL.md) · [中文指南](skills/operate-iphone/README.zh-CN.md) · [MIT](skills/operate-iphone/LICENSE)

## China Website Filing · 中国大陆网站备案

Walk through ICP filing for a website hosted in mainland China, launch it with the right footer number, and prepare the public security filing. Includes an offline checker for footer numbers and deadlines.

覆盖 ICP 备案准备与提交、通过后的备案号悬挂和上线验收、公安联网备案材料整理与期限跟踪。

```bash
npx skills add ordokind/skills --skill china-website-filing
```

[china-website-filing/v1.0.0](skills/china-website-filing/SKILL.md) · [上线检查](skills/china-website-filing/references/launch-zh.md) · [公安备案](skills/china-website-filing/references/police-filing-zh.md) · [MIT](skills/china-website-filing/LICENSE)

## Ningmengyun Bookkeeping · 柠檬云财税建账、结账与导出

Set up first books in Ningmengyun finance: create an account set, post verified bank transactions, check the trial balance and balance sheet, close the period, and export backups. Unpaid capital stays out of opening balances. Unidentified receipts stay in payables until confirmed.

在柠檬云财务软件中新建账套、按已核对流水录入凭证、核对账表，并在结账后导出备份。认缴未实缴不填期初；来源尚未确认的入账先挂往来。报税页纳税人识别号须先与电子税务局核对。

```bash
npx skills add ordokind/skills --skill ningmengyun-bookkeeping
```

[ningmengyun-bookkeeping/v1.1.0](skills/ningmengyun-bookkeeping/SKILL.md) · [建账手册](skills/ningmengyun-bookkeeping/references/first-books-zh.md) · [中文说明](skills/ningmengyun-bookkeeping/README.zh-CN.md) · [MIT](skills/ningmengyun-bookkeeping/LICENSE)

## Company Books Backup · 公司账本与报税同步备份

Back up company books and tax filings into one private yearly archive with Markdown ledgers, source files, receipts, a sync note, and an index.

把已核对的账套导出件、Markdown 账目和报税回执放进同一个私有年度目录，并写好索引和同步说明。

```bash
npx skills add ordokind/skills --skill company-books-backup
```

[company-books-backup/v1.0.0](skills/company-books-backup/SKILL.md) · [备份手册](skills/company-books-backup/references/archive-zh.md) · [中文说明](skills/company-books-backup/README.zh-CN.md) · [MIT](skills/company-books-backup/LICENSE)

## Skill Naming · 技能命名

Name and review Agent Skills so people and agents can find them. Check official kebab-case rules, write a discoverable description, and keep a published identifier stable. Includes an offline checker.

为 Agent Skill 选择功能型标识、撰写可发现的描述，并核对官方命名约束。已发布技能优先保持安装标识稳定。附带离线检查器。

```bash
npx skills add ordokind/skills --skill skill-naming
```

[skill-naming/v1.0.0](skills/skill-naming/SKILL.md) · [命名规则](skills/skill-naming/references/naming-rules.md) · [中文说明](skills/skill-naming/README.zh-CN.md) · [MIT](skills/skill-naming/LICENSE)
