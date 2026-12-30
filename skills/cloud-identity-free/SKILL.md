---
name: cloud-identity-free
description: Register Google Cloud Identity Free on a domain that already receives mail. Use when a company needs managed Google accounts without moving MX records or hosting Gmail. Covers signup, domain TXT verification, admin users, 2-step verification, and keeping Chrome Web Store and Google Payments enabled. 中文关键词：Cloud Identity Free、Google 企业账号、域名验证、TXT 记录、不改 MX。
triggers:
  - cloud-identity-free
  - Cloud Identity Free
  - Google Cloud Identity
  - Google 企业账号
  - 域名验证 TXT
  - 不改 MX
tags: [google, cloud-identity, domain-verification, dns, admin]
capabilities: [register-cloud-identity-free, verify-domain-txt, keep-existing-mx, enable-admin-2sv]
task_types: [setup, registration, configuration]
environments: [web]
languages: [en, zh]
scope: project
stage: implementation
license: MIT
metadata:
  version: "1.0.0"
  author: ordokind
  language: en
  copyright: "Copyright (c) 2026 深圳市智序信息技术有限公司 / Shenzhen OrdoKind Information Technology Co., Ltd."
---

# Cloud Identity Free

Register Google Cloud Identity Free so a domain can create managed Google accounts. Cloud Identity Free is identity only. It does not host Gmail. Keep the existing mail service.

Official references, last checked 2026-12-30:

- [Set up Cloud Identity](https://cloud.google.com/identity/docs/how-to/set-up-cloud-identity-admin) (updated 2026-12-10)
- [Cloud Identity Free signup](https://workspace.google.com/gcpidentity/signup?sku=identitybasic)
- [Verify a domain](https://support.google.com/a/answer/60216)
- [Admin console](https://admin.google.com)

Read [the Chinese walkthrough](https://github.com/ordokind/skills/blob/main/skills/cloud-identity-free/references/setup-zh.md) (`references/setup-zh.md`) for the field-by-field order.

## Before you start

Confirm all of these:

1. The domain is registered and you can edit its DNS.
2. The domain already receives mail, or mail is forwarded to an inbox you can open. Google sends admin notices to these addresses.
3. You can create or already have an admin address such as `admin@example.com`.
4. You have a recovery email that is different from the new admin address.
5. A person can complete the password, SMS code, CAPTCHA, and 2-step verification. Do not invent credentials or finish those challenges for them.

If the domain has no working mail, stop and set up mail first. Do not point MX at Google as part of this skill. Cloud Identity Free does not create a Gmail inbox.

## Signup

1. Open the official Cloud Identity Free signup page.
2. Enter the organization name, country, and domain.
3. Use a current email that can receive mail and is not the new admin address.
4. Create the first admin, for example `admin@example.com`. Let the user set the password.
5. If SMS verification fails, stop and use a backup number that can receive international SMS. Do not retry until the number is locked.

The organization name on this page is an Admin console display name. Prefer the legal name on the business license when the form accepts it. A later payments or store verification step may still ask for the license name separately.

## Domain verification

1. In the Admin console, copy the TXT value Google shows, usually `google-site-verification=...`.
2. Add that TXT record at the domain root. Keep existing MX, SPF, DKIM, and other TXT records.
3. Wait for the authoritative nameservers to return the new TXT, then click Verify.
4. Do not delete the verification TXT after success unless Google later says it is unused.

Adding a verification TXT does not move mail. Changing MX is a separate mail-hosting decision and is outside this skill.

## After verification

1. Confirm the admin can sign in at `admin.google.com`.
2. Create any extra users the next service needs. A mail alias is not automatically a Google user. If a later login requires a Google account, create that user or confirm the alias can sign in.
3. Turn on 2-step verification for admin and developer accounts. Prefer an authenticator app over SMS as the long-term second factor.
4. In Apps, then Additional Google services, confirm Chrome Web Store and Google Payments are not disabled. A disabled service blocks later developer registration or payments-profile creation.
5. Record the admin address, recovery email, and domain-verification status in the private account ledger. Do not put passwords or phone numbers in a public skill, README, or handoff.

## Stop and report

Stop when signup needs a password, SMS, CAPTCHA, or payment; when DNS access is missing; or when the domain cannot receive mail. Report the exact page state and the next human action. Do not claim the domain is verified until the Admin console shows it.
