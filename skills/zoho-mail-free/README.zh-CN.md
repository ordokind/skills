# Zoho Mail Free · 最高 150 个免费企业邮箱规划与配置

用满 Zoho 永久免费版（`Forever Free`）的 **5 个独立用户 × 30 个地址（1 主 + 29 别名）= 最高 150 个免费企业邮箱地址**，主打海外平台与大规模业务别名扩展。

> **前提**：请先自行注册好域名并确认拥有权威 DNS（如 Cloudflare）管理权限，再运行本技能配置。

- 权威执行指令：[SKILL.md](https://github.com/ordokind/skills/blob/main/skills/zoho-mail-free/SKILL.md) (`SKILL.md`)
- 详细中文实操、150 名额方案表、避坑与脱敏台账：[在线阅读](https://github.com/ordokind/skills/blob/main/skills/zoho-mail-free/references/setup-zh.md) (`references/setup-zh.md`)

## 与相关技能的分工

| 技能 | 职责 |
| --- | --- |
| **`zoho-mail-free`**（本技能） | 核对免费版资格、先有域名硬门禁、**5×30=150** 名额规划、海外平台定位、`mailadmin.zoho.com` 别名与隔离规范、DNS 校验、双向收发实测与私有映射台账 |
| `tencent-exmail-free` | 国内 `.cn` 域名腾讯企业微信免费版规划与注册（`3 公共邮箱 + 15 别名 = 18 地址` + 免费 SMTP/IMAP 客户端密码） |
| `tencent-exmail-dns` | 腾讯企业邮权威 DNS 解析与外部收件箱认证头排查 |

## 常见用法

- 「我已有 `.com` 域名，帮我按方案 A 规划并开通 Zoho 免费企业邮箱（用好 150 个名额）」
- 「把海外平台（GitHub、Cloudflare、Apple/Google、SaaS）的邮箱规划进 Zoho 免费版并记录别名映射」
- 「核对 Zoho 域名 DNS、启用 DKIM，并用外部邮箱实测主地址和别名的双向收发」
