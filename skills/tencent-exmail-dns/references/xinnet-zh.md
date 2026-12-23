# 新网填写与 Gmail 验收

## 先看报错的位置

如果「邮件服务器」里填了 SPF 文本，新网又要求输入「MX 优先级」，先将记录类型切到 **TXT**。给 `user@example.com` 配置根域时，主机记录填 `@`。填 `mail` 会配置到 `mail.example.com`。线路选默认，TTL 可沿用面板默认值，例如 10 分钟。TXT 不填优先级。

按 [记录表](https://github.com/ordokind/skills/blob/main/skills/tencent-exmail-dns/SKILL.md#prepare-the-smallest-change) (`../SKILL.md`) 逐条核对。已有两条正确 MX 时保留。只有腾讯发信且根域没有 SPF 时才直接新增表中的 SPF。发现多个 `v=spf1` 时，先盘点所有发件系统，再合并。保留其他 TXT 验证记录。

## 从后台或邮件头找 DKIM

在企业微信管理后台的邮箱设置中打开 DKIM 签名配置，选择域名，点击「查看配置」。假设主机名为 `sample._domainkey.example.com`，输入框右侧已显示 `.example.com`，就只填 `sample._domainkey`。完整复制公钥记录值，保存后返回后台验证。不要照抄示例选择器。

若后台只显示「已验证」，可用 Gmail 原始邮件中同一条 DKIM-Signature 的 `d=example.com` 和 `s=sample` 拼出查询名 `sample._domainkey.example.com`。没有选择器时标记「公网公钥待核」，不要根据常见名称查不到就判定失败。

## 如何判断验收结果

请用户从企业邮箱直发一封新邮件到自己控制的 Gmail，打开该封邮件右上角的「更多 → 显示原始邮件」。只需核对顶部三项结果和域名。

| 观察 | 下一步 |
| --- | --- |
| SPF、DKIM、DMARC 均 PASS，签名域与发件域一致 | 记录该次发信通过。需要验收入站时，再从外部邮箱回复并确认企业邮箱收到。 |
| SPF 失败，DKIM 和 DMARC 通过 | 检查实际信封发件域、第三方发送服务及是否经转发。保留正常的 DKIM。 |
| DKIM 未签名 | 核对该发件通道是否启用签名，使用新邮件复测。 |
| SPF 和 DKIM 通过，DMARC 失败 | 分别比较信封域、签名域与可见发件域，检查严格或宽松对齐规则。 |
| 全部通过仍退信或进入垃圾邮件 | 核对同一发送路径的退信码、收件方策略及信誉。不要反复改动已通过的解析。 |

对外报告只保留必要的验证结论。示例为「两处公网解析一致。Gmail 直发样本三项通过。外部回复收件待验。」仅在证据支持时采用。
