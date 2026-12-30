# Chrome 扩展发布中文步骤

核对日期：2026-12-30。官方页面会改，动手前再打开 [注册说明](https://developer.chrome.com/docs/webstore/register)、[账号设置](https://developer.chrome.com/docs/webstore/set-up-account)、[发布步骤](https://developer.chrome.com/docs/webstore/publish) 和 [Trader FAQ](https://developer.chrome.com/docs/webstore/program-policies/trader-verification-faq)。

准备好 ZIP 不等于已经上架。商店页能打开、并且能从商店安装之前，不要宣称已经发布。

## 三个名称分开填

| 位置 | 填什么 |
| --- | --- |
| 开发者登录邮箱 | 团队能长期控制的邮箱。创建后不能改。 |
| 付款资料 / Trader 法定名称和地址 | 营业执照上的名称和住所。表单允许执照文字时，逐字照抄。 |
| Publisher name | 扩展下方展示的品牌名，不是法定名称。 |

不要把品牌名填进要对照营业执照的法定名称。只有输入框明确拒绝执照文字时，才改用一套固定的拉丁字母法定名称，并在上传执照时附上盖章翻译件。翻译件用于核对，不保证一定通过。

Trader 的法定名称、地址、电话和邮箱会公开。电话和对外邮箱要选能长期公开的。

## 注册开发者账号

1. 确认所在国家或地区在官方可注册列表中。
2. 用独立浏览器资料登录开发者 Google 账号。若这是域名受管账号，先完成 Cloud Identity，并确认 Chrome Web Store 和 Google Payments 已启用。
3. 打开 [开发者后台](https://chrome.google.com/webstore/devconsole)，同意开发者协议。
4. 官方当前说明一次性注册费为 US$5。付款前先看清结账金额。
5. 在 Account 页设置 Publisher name，填写并验证对外联系邮箱。
6. 打开两步验证。

登录、短信、验证码、两步验证和付款由本人完成。

## Trader 认证

1. 公司以经营为目的发布时，按 Trader 准备材料。
2. 法定名称和地址按营业执照填写。国家选执照所在地。
3. 现在核验电话需要能收短信。不要为了开始注册先去买加急 D-U-N-S。付款资料里如果已经有 D-U-N-S，按页面要求填写，不要编造。
4. 从声明到完成，始终用同一个开发者账号。
5. 短信连续失败就换备用号码，不要把号码试到被锁。

邮箱可在后台改。同一国家内的地址可在 Google Payments 改。国家、电话、名称或 D-U-N-S 要改时，须先改回 Non-Trader 再重新声明。

## 提交扩展

提交前备齐：

- 与拟发布版本一致的 ZIP
- 商店说明、分类和语言
- 与真实数据流一致的隐私披露
- 商店要求的截图和宣传图
- 审核说明，包括配套应用怎么安装
- 公开支持邮箱和隐私政策地址

然后在开发者后台 Add new item，上传 ZIP，填完各页后提交审核。首版优先 Private 可信测试者。`Unlisted` 不是访问控制。新发布者一开始最多发布两个扩展。

分别记录：账号已核验、已提交、审核通过、商店可查、已从商店安装并完成核心流程。审核通过不等于用户已经能安装。
