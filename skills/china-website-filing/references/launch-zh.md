# 备案通过后的上线检查

示例中的 `example.cn`、`192.0.2.10` 和 `粤ICP备12345678号` 都是占位值，使用时换成自己的。

## 页面内容

- 页面标题和版权信息使用备案主体名称。部分省份明确要求版权信息与单位名称一致。
- 内容与登记的服务内容相符。登记为单位门户网站的，不要直接上线交易、论坛等其他业务。
- 语种与登记一致。海外站和国内站共用源码时，可以为国内站单独生成一份产物，去掉未登记的语种和指向境外服务的入口。
- 有离线缓存（Service Worker）的站点，改页脚后更新缓存版本。

## ICP 备案号

```html
<a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener">粤ICP备12345678号</a>
```

广东用不带序号的主体备案号，其他省份用带序号的服务备案号，例如 `京ICP备12345678号-1`。

```sh
python3 scripts/filing_check.py footer --icp 粤ICP备12345678号-1
```

## DNS

1. 导出或截图保存现有记录。
2. 确认权威 DNS 在哪家，到那家修改。
3. `@` 和 `www` 各加一条 A 记录，指向备案 IP。
4. 删除指向未备案地址的 A 或 AAAA 记录。保留 MX、TXT 等邮件记录。
5. 部分注册商保存时要求短信验证，交给账号持有人。
6. 先查权威服务器，再查公共解析。刚新增的记录在本地可能仍显示不存在，这是旧缓存。

```sh
dig +short NS example.cn
dig +short www.example.cn A @<权威DNS>
dig +short example.cn AAAA @1.1.1.1
```

## 防火墙与证书

- 云防火墙或安全组放行 IPv4 的 TCP 80、443。使用 IPv6 时再放行对应的 IPv6 规则。
- 主机防火墙也要放行。只开放网站端口，内部服务继续监听本机。
- 等解析生效后再让 Web 服务器申请证书，避免反复验证失败。
- 本地缓存未更新时，可以指定 IP 验证：

```sh
curl -sI --resolve www.example.cn:443:192.0.2.10 https://www.example.cn/
```

## 验收

```sh
curl -sI http://example.cn/
curl -s https://example.cn/ -o apex.html
curl -s https://www.example.cn/ -o www.html
python3 scripts/filing_check.py footer --icp 粤ICP备12345678号-1 --html apex.html --html www.html
```

脚本只检查拿到的 HTML。备案号由脚本动态渲染时，要在浏览器里人工确认。最后在手机宽度下看一眼页脚。

## 排错

| 现象 | 常见原因 | 处理 |
| --- | --- | --- |
| 显示未备案拦截页 | 接入商数据未同步，或域名没有在该接入商备案 | 通过后等待同步；换过接入商的办接入备案 |
| 443 连接超时 | 云防火墙缺少 IPv4 的 443 规则 | 补规则后重试 |
| 连接被拒绝 | Web 服务器没有监听公网地址 | 检查监听配置 |
| `www` 打不开 | 缺少 `www` 记录或证书 | 补记录并重新申请证书 |
| 部分网络打不开 | 残留错误的 AAAA 记录 | 核对并清理 |
| 页脚还是旧内容 | CDN 或浏览器缓存 | 刷新缓存并更新版本 |

参考：[备案号悬挂说明](https://cloud.tencent.com/document/product/243/61412) · [备案常见问题](https://cloud.tencent.com/document/product/243/73180)
