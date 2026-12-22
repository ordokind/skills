# 已注册域名如何开通 Zoho 免费企业邮箱

先申请好域名，再确认可以修改实际生效的 DNS。以下用保留域名 example.com 演示，所有解析值均以本次 Zoho 后台为准。

1. 在[价格页](https://www.zoho.com/mail/zohomail-pricing.html)找 Forever Free，选 Business Email 和已有域名。只有付费版或限时试用就停止。核对网页邮箱能否满足需求，尤其是需要第三方客户端时。
2. 核对域名的 NS。如果域名在注册商购买、NS 指向 Cloudflare，应在 Cloudflare 的 DNS → Records 操作。先保存旧记录和 TTL，核对原邮箱、转发、网站发信及迁移安排。仅按授权修改。
3. 在 Zoho 添加域名。到 DNS 面板添加 TXT，主机名按向导填写，根域在 Cloudflare 填 `@`。内容粘贴本次验证值。回到 Zoho 点击 Verify TXT Record。
4. 确认管理员登录地址后创建主邮箱，例如 hello@example.com。进入 Users → 主邮箱 → Mailbox Settings → Email Alias，按需添加 support 和 business。保留 Set as Mailbox Address 未选中，刷新核对主地址。
5. 在 DNS Mapping 选择手动设置。每条 MX 单独填写主机名、邮件服务器和优先级。SPF 只保留一条有效策略。DKIM 主机名通常形如 `选择器._domainkey`，只粘贴公钥。确认签名已启用。检查 DMARC 后再决定是否新增监控策略。
6. 执行 Verify all records，并核对公共解析。若旧 MX 仍在使用，先确认原收件人和转发均已安排，取得切换授权后再替换。不能因网站共用根域就删除网站 A 记录。

## 验收示例

取得发信授权后，外部邮箱分别向三个地址发信，按原信逐封回复。下面是待填写的记录表。

| 地址前缀 | 独立主题编号 | Zoho 到件位置 | 回复发件地址 | 外部到件位置 | SPF / DKIM / DMARC |
| --- | --- | --- | --- | --- | --- |
| hello | H01 | 待查 | 待查 | 待查 | 待查 |
| support | S02 | 待查 | 待查 | 待查 | 待查 |
| business | B03 | 待查 | 待查 | 待查 | 待查 |

每次使用新编号。若回复默认显示主地址，先切换到对应别名。Gmail 收到后展开详情核对发件地址，再用“显示原始邮件”查看认证摘要。进入垃圾邮件要单独标明。若只看到已发送，收件端仍记待查。
