# Zoho 免费企业邮箱规划与注册实操指南（最高 150 个地址）

**硬性前提：先注册并掌控好域名。** 必须先拥有已注册域名（例如 `example.com`）并确认能够修改其权威 DNS 解析（如 Cloudflare DNS），再开始开通 Zoho 免费企业邮箱。如果还没有域名或没有 DNS 权限，先停下来补齐，不要在技能流程中代购域名或私自改 NS。

以下所有示例均使用保留域名 `example.com`（Zoho Mail Free）与 `example.cn`（可选互补的腾讯企微免费邮箱），不含任何真实域名、个人邮箱、姓名、手机号或凭据。

## 一、配额全景：怎么算清最高 150 个免费邮箱地址

先在 [Zoho 价格页](https://www.zoho.com/mail/zohomail-pricing.html) 核对当前所在地区的 `Forever Free`（永久免费版）是否开放及实际限制（**严禁为了凑资格伪造/切换地区**）。标准永久免费版常见基线如下：

| 项目 | 永久免费版基线 | 说明 |
| --- | --- | --- |
| **独立用户（独立收件箱/密码）** | 最多 **5 个** | 每个用户是一个独立的收件箱和登录账号 |
| **每个用户可用地址数** | 最多 **30 个** | **1 个主邮箱地址 + 最多 29 个别名地址** |
| **全域名免费地址总量** | 最多 **150 个** | `5 × 30 = 150`（即 **5 个主地址 + 145 个别名**） |
| **存储与附件上限** | 通常 `5 GB/用户`、附件 `25 MB` | 以开通时控制台实时页面为准 |
| **客户端协议限制** | **仅限网页端与 Zoho 移动 App** | 免费版通常不含 IMAP / POP / ActiveSync |

> **关键提醒**：别名与主邮箱**共享同一个收件箱和同一个登录密码**。如果你需要某个同事或协作者**看不到**原有邮件，必须新建独立用户（占 `1/5` 名额），而不能只加别名。

## 二、海外平台分工与双域名互补（可选）

如果你同时拥有 `.com` 和 `.cn` 两个域名，两家邮局通过各自的 DNS 记录独立运行、**零路由冲突**：

| 域名 | 邮局平台 | 推荐分工 | 原因 |
| --- | --- | --- | --- |
| `example.com` | **Zoho Mail Free** | **海外平台、国际商务与批量子项目/测试号**（GitHub、Apple/Google 开发者、Cloudflare、Stripe、海外 SaaS、新闻媒体、国际合作） | 海外投递信誉好；最多 **150 个免费地址**够用；与 `.cn` 可采用对称命名（如 `hello@`、`business@`、`support@`） |
| `example.cn` | 腾讯企业微信免费版（`tencent-exmail-free`） | 国内业务、微信生态（服务号/公众号/小程序/商户号）、国内云厂商、**程序 SMTP/IMAP 发信** | 国内及微信验证信到达快；企微内直接提醒；免费支持客户端专用密码（弥补 Zoho 免费版无 SMTP 的短板） |

## 三、两种 150 名额分配方案

先按业务分类，再决定别名挂在哪个主箱。同一类业务的地址做成别名；这一类需要独立收件箱和独立密码时，就新建用户。不要把后来的地址全部挂到第一个主箱上，也不要为一个地址单独占掉一个用户名额。

### 方案 A（推荐）：按业务分类开箱，预留隔离槽位

适合个人创始人或小团队。对外联络和开发云平台分成两个收件箱，其余用户槽位留给以后真正需要隔离的业务线（预留 3 个用户 = 保留 `90` 个地址）：

| 用户槽位 | 建议主邮箱 | 业务分类 | 别名 |
| --- | --- | --- | --- |
| **用户 1** | `hello@example.com`（超级管理员） | 对外联络：官网、商务、客服、媒体、账单、法务、隐私、安全 | `business@`、`support@`、`press@`、`partners@`、`sales@`、`billing@`、`legal@`、`privacy@`、`security@` |
| **用户 2** | `dev@example.com` | 开发与云平台：开始注册开发者、云厂商或商店账号时新建 | `google@`、`chrome@`、`github@`、`cloudflare@`、`apple@`、`stripe@`、`npm@`、`saas-01@`、`test-01@` |
| **用户 3–5（预留）** | 暂空 | 以后需要独立收件箱的新业务线或协作者 | 每个用户 `1 主 + 29 别名 = 30 个`（共留出 `90` 个名额） |

### 方案 B：立即用满 5 个独立收件箱（5 × 30 = 150）

当明确有 5 个互不干扰的团队或角色（如管理员、客服商务、研发云服务、市场增长、财务法务）需要严格隔离收件箱时，直接在管理后台建满 5 个独立用户，每个挂最多 29 个别名，达到满额 `150` 个地址。

## 四、注册、域名验证与后台避坑步骤

1. **前置核查**：确认域名已注册、已在 DNS 面板（如 Cloudflare）看到实际生效的 NS，先备份原有 MX / TXT / TTL；核对域名**自动续费与付款方式有效**。
2. **开通托管**：在 Zoho 选择 Business Email → `Forever Free`，填入已注册域名与可访问的恢复邮箱，确认订阅显示为 **Mail Free**（若仅见试用或付费版则停止并反馈）。
3. **验证域名所有权**：在 DNS 面板添加向导给出的精确 TXT 记录（Cloudflare 根域填 `@`），等待权威解析生效后回到 Zoho 点击 **Verify TXT Record**。
4. **规范添加别名（避坑重点）**：
   - 创建首号主邮箱（如 `hello@example.com`，将成为超级管理员）。
   - **统一在 `mailadmin.zoho.com` → Users → 目标用户 → Mail Settings → Email Alias** 添加别名，并保持 **Set as Mailbox Address 未勾选**（不改主地址）。这样添加会自动同步到网页端 `My Email Addresses`，确保能正常收信并在写信/回复时切换 `From:` 发件人。
   - **权限隔离提醒**：想让新同事看不到旧邮件，去 `mailadmin.zoho.com` → `Users` → **Add** 新建独立用户（占 `1/5`），不要加别名。
5. **配置 DNS 解析与切换保护**：
   - 在 DNS Mapping 选择手动填写，严格使用本次租户与数据中心的值（不要照抄其他租户记录）。
   - 保留网站 `A`/`AAAA`/`CNAME` 与无关 `TXT`；若旧 MX 仍在用，先确认迁移方案、历史邮件与回滚步骤并获授权后再切换。
   - 每条 MX 单独填写主机名、邮件服务器和优先级；根域 SPF 只保留一条有效策略并核对 10 次 DNS 查询上限；DKIM 粘贴精确 `选择器._domainkey` 与公钥并确认后台已启用签名；新域无 DMARC 时可先建议 `v=DMARC1; p=none` 监控策略。
6. **公网核查与后台验证**：执行 `Verify all records` 并用 `dig` 核对权威 NS 与公共解析（`1.1.1.1` / `8.8.8.8`）。注意区分“面板已保存”“公网已传播”“签名已启用”“真实邮件已送达”。

## 五、私有 `alias -> primary` 台账模板（脱敏示例）

当地址数量从几个扩展到几十乃至 150 个时，强烈建议在业务私有配置 `.private/project.private.json`（目录 `0700`、文件 `0600`，严禁写入公开仓）中记录扁平映射，防止日后忘记某平台的验证码会落入 5 个收件箱中的哪一个：

```json
{
  "groups": {
    "email_accounts": {
      "providers": {
        "zoho_mail_com": {
          "domain": "example.com",
          "plan": "forever_free",
          "user_quota": 5,
          "addresses_per_user_quota": 30,
          "total_address_quota": 150,
          "users": [
            {
              "primary": "hello@example.com",
              "role": "super_admin_external_ops",
              "aliases": [
                "business@example.com",
                "support@example.com",
                "billing@example.com"
              ]
            },
            {
              "primary": "dev@example.com",
              "role": "developer_and_cloud",
              "aliases": [
                "google@example.com",
                "chrome@example.com",
                "github@example.com"
              ]
            }
          ]
        }
      },
      "alias_to_primary": {
        "business@example.com": "hello@example.com",
        "support@example.com": "hello@example.com",
        "billing@example.com": "hello@example.com",
        "google@example.com": "dev@example.com",
        "chrome@example.com": "dev@example.com",
        "github@example.com": "dev@example.com"
      }
    }
  }
}
```

## 六、双向收发验收表

取得发信授权后，用外部邮箱（如 Gmail）分别向主地址与关键别名发送带独立编号的纯文本邮件，再逐封原信回复核验：

| 地址前缀 | 独立主题编号 | Zoho 到件位置 | 回复发件地址（`From:`） | 外部到件位置 | SPF / DKIM / DMARC |
| --- | --- | --- | --- | --- | --- |
| `hello` | H01 | 待查 | 待查 | 待查 | 待查 |
| `support` | S02 | 待查 | 待查 | 待查 | 待查 |
| `business` | B03 | 待查 | 待查 | 待查 | 待查 |

- 若回复默认带出主地址，先切换到对应别名再发送；无法切换则停止该条测试并回到 `mailadmin.zoho.com` 检查别名配置。
- Gmail 收到后展开详情核对发件地址，再通过「更多 → 显示原始邮件」检查三项认证结果与域对齐；落入垃圾邮件需单独标注。
- 仅看到「已发送」不算通过，收件端实测未完成时标记为「待查」。
