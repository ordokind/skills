# Tencent Exmail Free · 腾讯企业邮箱免费版规划与注册

用满腾讯企业微信邮箱免费版（基础版）的 **3 个公共邮箱 + 15 个免费别名 = 18 个免费公共地址**。

- 权威执行指令：[SKILL.md](https://github.com/ordokind/skills/blob/main/skills/tencent-exmail-free/SKILL.md)
- 详细中文实操、方案对比与避坑指南：[在线阅读](https://github.com/ordokind/skills/blob/main/skills/tencent-exmail-free/references/planning-and-setup-zh.md)。离线使用时，打开技能目录中的 `references/planning-and-setup-zh.md`。

## 与相关技能的分工

| 技能 | 职责 |
| --- | --- |
| **`tencent-exmail-free`**（本技能） | 注册前置核对、免费额度盘点（3+15=18）、方案 A/B 规划、公共邮箱与别名创建避坑、SMTP 客户端密码规划、私有 `alias -> primary` 映射 |
| `tencent-exmail-dns` | 权威邮件解析配置、注册商字段映射与外部收件箱认证头排查 |
| `zoho-mail-free` | 可选的海外 `.com` 域名免费邮局配置（与 `.cn` 零路由冲突互补） |
| `operate-chrome` | 需要 AI 操作有界面本机 Chrome 协助后台配置时调用 |

## 常见用法

- 「帮我规划腾讯企业邮箱免费版，把 3 个公共邮箱和 15 个别名用好」
- 「按方案 A 注册企业微信公共邮箱并配置别名」
- 「检查我的 `.cn` 域名和 `.com` 域名如何做双邮局分工不冲突」
