---
name: chrome-extension-publish
description: Register a Chrome Web Store developer account and publish a browser extension. Use when preparing the one-time registration fee, publisher name, trader verification, listing materials, and review submission. Separates the brand publisher name from the legal name on the business license. 中文关键词：Chrome 扩展发布、Chrome 网上应用店、开发者注册、Trader 认证、发布者名称。
triggers:
  - chrome-extension-publish
  - Chrome Web Store
  - Chrome 扩展发布
  - Chrome 网上应用店
  - Trader 认证
  - 发布者名称
tags: [chrome, webstore, extension, trader, publish]
capabilities: [register-chrome-developer, verify-trader, submit-extension-review]
task_types: [setup, registration, publishing]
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

# Chrome Extension Publish

Register a Chrome Web Store developer account, complete trader verification when required, and submit an extension for review. A prepared ZIP is not a store listing. Do not claim the extension is published until the store page exists and a clean browser can install it.

Official references, last checked 2026-12-30:

- [Register a developer account](https://developer.chrome.com/docs/webstore/register) (updated 2026-11-02)
- [Set up the account](https://developer.chrome.com/docs/webstore/set-up-account)
- [Publish an extension](https://developer.chrome.com/docs/webstore/publish)
- [Trader verification FAQ](https://developer.chrome.com/docs/webstore/program-policies/trader-verification-faq) (updated 2026-10-02)
- [Developer dashboard](https://chrome.google.com/webstore/devconsole)

Read [the Chinese walkthrough](https://github.com/ordokind/skills/blob/main/skills/chrome-extension-publish/references/publish-zh.md) (`references/publish-zh.md`) for the field-by-field order. If the Google account is a managed domain account, finish the `cloud-identity-free` skill first and confirm Chrome Web Store and Google Payments are enabled.

## Names and addresses

Keep these three fields separate:

| Field | What to enter |
| --- | --- |
| Developer login | A mailbox the team controls. The developer email cannot be changed later. |
| Payments or trader legal name and address | The business-license name and registered address. If the form accepts the license language, copy that text exactly. |
| Publisher name | The brand shown under the extension. This is not the legal entity name. |

Do not put the brand into a legal-name field that will be checked against the business license. If a field rejects the license language, use one consistent Latin spelling of the legal name, keep that spelling everywhere, and attach a stamped translation with the license scan when documents are requested. A translation helps a reviewer match the files. It does not guarantee approval.

Trader legal name, address, phone, and email are shown publicly on the listing. Choose a phone and support email that can stay public.

## Register the developer account

1. Confirm the country is on the [supported registration list](https://developer.chrome.com/docs/webstore/register).
2. Sign in with the chosen developer Google account in a dedicated browser profile.
3. Open the developer dashboard, accept the developer agreement, and review the one-time registration fee. Official pages currently describe a US$5 fee. Confirm the checkout amount before anyone pays.
4. On the Account page, set the publisher name, add the public contact email, and verify that email.
5. Turn on 2-step verification for the developer account.

A person completes login, SMS, CAPTCHA, 2-step verification, and payment. Do not invent credentials or finish those steps.

## Trader verification

Follow the current trader FAQ:

- Every publisher declares Trader or Non-Trader. A company publishing for commercial activity should prepare trader materials.
- Phone verification currently needs a number that can receive SMS. A D-U-N-S number is not a reason to skip that SMS step. Do not buy an expedited D-U-N-S only to start Chrome registration. If a D-U-N-S is already on the payments profile, use that number; do not invent one.
- Finish verification on the same developer account that started it.
- Email can be changed in the dashboard. An address in the same country can be changed in Google Payments. Changing country, phone, name, or D-U-N-S requires switching back to Non-Trader and declaring Trader again.

If SMS fails, stop and use a backup number that can receive international SMS.

## Submit the extension

Before upload, prepare:

- A reviewed ZIP that matches the version you intend to publish
- Store description, category, and language
- Privacy disclosures that match the actual data flow
- Screenshots and a small promotional image if the listing requires them
- Reviewer instructions, including how to install any required companion app
- A public support email and privacy-policy URL

Then follow the [publish guide](https://developer.chrome.com/docs/webstore/publish): Add new item, upload the ZIP, complete the listing tabs, and submit for review. Prefer a private trusted-tester release for the first review. `Unlisted` is not access control. New publishers can publish at most two extensions at first.

Record these states separately: account verified, submitted, approved, visible in the store, and installed from the store with the core flow completed. Approval is not the same as a successful install.

## Stop and report

Stop before payment, SMS, or document upload until the user confirms. Stop if the companion app, privacy policy, or reviewer path is missing. Report the dashboard state and the next human action. Do not add a store link to a public site until the listing is reachable.
