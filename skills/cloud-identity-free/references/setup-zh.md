# Cloud Identity Free 中文步骤

核对日期：2026-12-30。官方页面会改，动手前再打开 [设置说明](https://cloud.google.com/identity/docs/how-to/set-up-cloud-identity-admin) 和 [注册页](https://workspace.google.com/gcpidentity/signup?sku=identitybasic)。

Cloud Identity Free 只提供组织身份和管理后台，不提供 Gmail 收件箱。域名必须已经能收信。

## 注册前

1. 确认能改该域名的权威 DNS。
2. 确认现有邮箱能收到信。例如 `admin@example.com` 已在当前邮件服务中。
3. 准备一个与新管理员地址不同的恢复邮箱。
4. 准备能收短信的手机号。`+86` 可以先试；收不到时换备用号码，不要连续重试。
5. 密码、短信、验证码和两步验证由本人完成。

## 注册

1. 打开官方 Cloud Identity Free 注册页。
2. 组织名称：表单允许时，优先填营业执照上的法定名称。国家/地区按执照所在地选择。
3. 域名填已注册域名，例如 `example.com`。
4. 当前工作邮箱填恢复邮箱，且不能等于即将创建的管理员地址。
5. 创建管理员，例如 `admin@example.com`。密码由本人设置。

这一页的组织名称是管理后台显示名。后面的付款资料或商店核验如果要求对照营业执照，仍要按执照原文另填。

## 验证域名

1. 登录 [Admin 控制台](https://admin.google.com)。
2. 复制 Google 给出的 TXT，通常以 `google-site-verification=` 开头。
3. 只在域名根记录新增这一条 TXT。保留现有 MX、SPF、DKIM 和其他 TXT。
4. 等权威解析返回新记录后再点验证。
5. 验证成功后不要顺手删掉这条 TXT，除非官方说明已经不再需要。

加验证 TXT 不会把邮件迁到 Google。不要为了 Cloud Identity Free 去改 MX。

## 验证之后

1. 确认管理员能登录 Admin 控制台。
2. 为后续服务创建需要的用户。邮件别名不会自动变成 Google 用户。
3. 给管理员和开发者账号打开两步验证，长期第二因素优先用身份验证器。
4. 在「应用 → 额外 Google 服务」确认 Chrome Web Store 和 Google Payments 没有被停用。
5. 把管理员地址、恢复邮箱和域名验证状态记入私有台账。不要把密码或手机号写进公开文档。

域名在控制台显示已验证之前，不要宣称注册完成。
