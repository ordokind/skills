---
name: tencent-exmail-free
description: Plan, register, and configure free Tencent Exmail (WeCom Mail Free) on a custom domain to maximize all 3 free Public Mailboxes and 15 free alias slots (18 total free public addresses). Covers prerequisites, quota allocation plans, Use Member isolation, console setup pitfalls, IMAP/SMTP client passwords, private alias-to-primary mapping, and optional dual-domain pairing with Zoho Mail Free. 中文关键词：腾讯企业邮箱、企业微信邮箱、免费版邮箱规划、公共邮箱、15个免费别名、18个免费地址、邮箱别名、业务邮箱、客户端专用密码、邮箱注册。
triggers:
  - tencent-exmail-free
  - wecom-mail-free
  - 腾讯企业邮箱免费版
  - 腾讯企业邮箱规划
  - 企业微信邮箱规划
  - 企微邮箱注册
  - 公共邮箱
  - 15个免费名额
  - 15个别名
  - 18个免费地址
  - 邮箱别名规划
  - 公共邮箱别名
  - 客户端专用密码
  - 业务邮箱
tags: [tencent-exmail, wecom, email, free-tier, planning, aliases, public-mailbox]
capabilities: [plan-free-quota, register-wecom-mail, create-public-mailbox, configure-public-aliases, track-alias-mapping, plan-smtp-auth]
task_types: [planning, setup, configuration, audit]
environments: [web, cross-platform]
languages: [en, zh]
scope: project
stage: implementation
license: MIT
metadata:
  version: "1.1.2"
  author: ordokind
  language: en
  copyright: "Copyright (c) 2026 深圳市智序信息技术有限公司 / Shenzhen OrdoKind Information Technology Co., Ltd."
---

# Tencent Exmail Free · Planning & Registration

Use this skill to plan, register, and configure **WeCom Mail Free (企业微信邮箱免费版 / 腾讯企业邮箱基础版)** on an already registered custom domain, using up to all **3 free Public Mailboxes + 15 free alias slots (= 18 total free public addresses)**.

For detailed Chinese UI paths, worked allocation tables (`example.cn` / `example.com`), pitfalls, and the redacted mapping template, see [中文实操指南](https://github.com/ordokind/skills/blob/main/skills/tencent-exmail-free/references/planning-and-setup-zh.md). For offline use, open `references/planning-and-setup-zh.md` in the installed skill directory.

## Scope & Companion Skills

- **This skill**: Prerequisites, free-tier quota verification, 3+15=18 address allocation, WeCom console setup, Use Member isolation, IMAP/SMTP client password planning, and private `alias -> primary` ledger.
- **Mail DNS companion**: Authoritative mail DNS configuration and delivery authentication checks. That work lives in a separate public skill; do not treat it as a file inside this package.
- **Overseas mailbox companion**: Optional secondary overseas `.com` domain hosting (separate mail-routing zones, no conflict with `.cn`). That work also lives in a separate public skill.

## 1. Verify Live Free-Tier Quotas First

Never assume quotas from old screenshots alone. Open the tenant's live WeCom Admin Console (`Collaboration -> Email -> Overview / Management`) and confirm the current Free (基础版) plan limits before committing addresses.

Standard WeCom Mail Free baseline:

- **Public Mailboxes (公共邮箱 / 业务邮箱)**: Up to **3** independent shared inboxes (do **not** confuse with `Other email accounts / 其他邮箱账号`, which requires paid Advanced Features and shows `0` free quota).
- **Aliases per Public Mailbox**: Up to **5** aliases each → `3 × 5 =` **15 free alias slots**.
- **Total Free Functional Public Addresses**: `3 primary + 15 aliases =` **18 free public addresses**.
- **Member Mailboxes (成员邮箱)**: Tied to WeCom directory members (`1 GB` default, `2 GB` after the member logs in to WeCom), also supporting up to 5 aliases each — **do not** use personal Member mailboxes for company platform registrations.
- **Mail Groups (邮件群组)**: Forwarding-only distribution addresses (no independent inbox or shared history).

If the live tenant console displays different limits, report the exact live quota and pause before applying a plan.

## 2. Prerequisites & Registration Checklist

Confirm each item before creating mailboxes or aliases:

1. **Domain ownership & real-name status**: The custom domain (e.g., `example.cn`) is registered, verified, and controlled by the company.
2. **Authoritative DNS access**: You can edit the live delegated DNS zone (not just the registrar page if NS points elsewhere). Hand off authoritative mail DNS records and authentication verification to the separate mail DNS skill.
3. **WeCom organization & domain binding**: Organization created in WeCom Admin Console and domain added under `Collaboration -> Email -> Email domain`.
4. **Renewal & balance hygiene**: Enable domain auto-renew **and** confirm sufficient registrar account balance before the expiration date.
5. **ICP filing clarification**: A `.cn` domain still undergoing ICP filing does **not** block activating WeCom Mail or registering domestic platform accounts (such as WeChat Service Accounts, Official Accounts, or Mini Programs). ICP filing is only required later when hosting public websites or configuring JS-SDK/OAuth/business domains.

## 3. Choose a Quota Allocation Plan (Maximize All 15 Alias Slots)

**Core rule**: Group addresses by business category. Put aliases on the public mailbox that owns that category, and create another public mailbox when a category needs its own inbox. Never bind external business identities, customer support, payment accounts, or platform logins (`mp@`, `service@`, `mini@`, `pay@`) to an individual employee's Member mailbox. Staff turnover will break account recovery and lose historical mail.

### Plan A (Recommended): 2 Active + 1 Reserved Isolation Slot

Use 2 Public Mailboxes immediately for clear separation of external ops vs. platform ecosystems, and hold the 3rd Public Mailbox slot in reserve until you need strict permission isolation or a dedicated programmatic SMTP inbox. Over time, Plan A scales smoothly to the full `3 + 15 = 18`:

- **Public Mailbox 1 — External Ops & Support**: `service@example.cn` (primary) + up to 5 aliases (e.g., `hello@`, `business@`, `support@`, `billing@`, `pr@`).
- **Public Mailbox 2 — Ecosystem & Platform Registrations**: `mp@example.cn` (primary) + up to 5 aliases (e.g., `mini@`, `open@`, `pay@`, `cloud@`, `dev@`).
- **Public Mailbox 3 — Reserved Slot**: Hold empty until a separate team/contractor requires inbox isolation, or a dedicated outbound notification mailbox is needed (`noreply@example.cn` + up to 5 aliases).

### Plan B: Immediate 3-Way Isolation

Create all 3 Public Mailboxes up front only when 3 distinct teams or roles strictly must not view each other's mail (e.g., `service@`, `mp@`, `mini@` or `ops@`). Total capacity remains `3 + 15 = 18`, with `0` spare isolation slots left.

### Optional Dual-Domain Pairing (Zero Routing Conflict)

- **Domestic `.cn` → WeCom Mail Free**: Fast domestic & WeChat verification delivery, push notifications inside WeCom, free client password for IMAP/SMTP/Exchange (`wecom.work`), up to `18` public addresses.
- **Overseas `.com` → Zoho Mail Free**: Strong international deliverability and overseas SaaS sign-ups, up to 5 free users × bulk aliases via the separate Zoho Mail Free skill.

Because each domain owns its own mail-routing records, both providers coexist cleanly without conflicts.

## 4. Console Setup Workflow & UI Pitfalls

1. **Create Public Mailboxes** at `Collaboration -> Email -> Management -> Public mailbox`.
   - Avoid `Add member email` (binds to a person) and avoid `Other email accounts` (paid Advanced Features, `0` free quota).
2. **Assign Use Members (使用成员)**:
   - Bind explicit WeCom directory members who can switch into and manage each Public Mailbox.
   - Mail groups cannot be selected as Use Members.
3. **Add Up to 5 Aliases per Public Mailbox**:
   - Navigate to `Management -> Alias address -> Configure alias address`.
   - **Critical UI pitfall**: Switch the target selector tab from **`Member (成员)`** to **`Public mailbox (公共邮箱)`** — otherwise Public Mailboxes will not appear in the picker.
   - Refresh the page and verify every row in the `Members | Mailbox | Alias email` table.
4. **Organize Shared Inboxes with Routing Rules**:
   - When multiple aliases share one inbox, configure mail rules matching the `To:` header to sort verification codes and notices into dedicated folders automatically.
5. **Client / SMTP Access (`Get password`)**:
   - WeCom Public Mailboxes support Exchange / IMAP / SMTP via `Get password` (server `wecom.work`).
   - Client passwords are generated and managed exclusively by the human administrator in the WeCom Admin Console, only when a tool or app genuinely needs SMTP/IMAP access, and stored only in the operator's OS keychain or secret manager.
   - Note: Removing a Use Member automatically invalidates that member's client password.
   - **Security**: The agent never generates, views, requests, writes to files, or tests login with client passwords. Never print, screenshot, or commit plaintext passwords or auth codes. Record only the boolean `smtp_auth_configured` in the ledger.

## 5. Private `alias -> primary` Ledger & Verification

Maintain a single structured mapping inside your local private config (e.g., `.private/project.private.json`, directory `0700`, file `0600`) so any future team member can immediately locate where verification emails arrive. Never commit real addresses or secrets into shared docs or public repos.

Record for each mailbox:
- `primary_mailbox`
- `purpose`
- `authorized_use_members` (roles/IDs — keep sensitive personal details strictly private)
- `aliases` (list of up to 5)
- `alias_to_primary` flat lookup map (`"alias@example.cn": "primary@example.cn"`)
- `smtp_auth_configured` (`true`/`false`, never the plaintext secret)

### Final Verification Checklist

- [ ] Console confirms Public Mailboxes used `<= 3` and each has `<= 5` aliases (`N/3`, `M/5`).
- [ ] Every Public Mailbox has at least one active authorized Use Member who can switch into it.
- [ ] Authoritative mail DNS records and inbound/outbound delivery authentication verified with the separate mail DNS skill.
- [ ] Optional SMTP/IMAP access (if needed) configured and verified directly by the user via their own secret manager, with no credentials shared with the agent.
- [ ] Private `alias -> primary` ledger updated and permissions tightened (`0700`/`0600`).

## Output

Respond in the user's preferred language. Keep technical identifiers, UI labels, and DNS record types accurate, and use reserved example domains (`example.cn` / `example.com`) whenever producing reusable documentation or templates.
