# operate-chrome

让 Agent 操作有界面的全功能本机 Chrome。先查询已有个人资料（含显示名、Google 账户名与登录邮箱，方便当场选择）；用户选定或确认新建后，通过单连接持久 CDP 桥完成浏览操作。人工仅在必要时介入。旧名为 `chrome-profile-lookup`。

## 用法

需要 Linux 桌面、Chrome 144+ 和 Python 3.10+。进入安装后的技能目录，先执行第一行，选定后再把 `<Profile N>` 换成实际目录名。按需在 `chrome://inspect/#remote-debugging` 开启远程调试。

```bash
python3 scripts/list_chrome_profiles.py --json
python3 scripts/list_chrome_profiles.py --json --directory "Profile 1"
python3 scripts/chrome_agent_session.py --json status
python3 scripts/chrome_agent_session.py --json attach-plan --directory "<Profile N>"
python3 scripts/chrome_cdp_bridge.py --json start --directory "<Profile N>" --wait-allow 180
python3 scripts/chrome_cdp_bridge.py --json targets --directory "<Profile N>"
```

- 列表包含目录名、显示名、`gaia_name`、邮箱、路径和状态，不输出 Cookie 或密码。邮箱只用于当场选择，不写入 Git 或交接。
- `chrome_cdp_bridge.py` 仅使用 Python 3 标准库，针对 Chrome 144+ 每次 WebSocket 握手都会弹「Allow remote debugging?」的问题：
  - 单例守护：已有 `waiting_allow` / `connected` 桥时绝不重复建连。
  - 耐心等待：默认 `--wait-allow 180` 秒等待你点击一次 **Allow**，不会像短超时工具那样频繁超时重连导致连续弹窗。
  - 长连接保活：连接成功后每 20 秒发送 Ping 保活。新会话写入 `~/.cache/operate-chrome/<session>.sock`（`0600`）；若旧目录 `~/.cache/chrome-profile-lookup/` 仍有存活会话，继续复用该路径，避免已批准的连接被丢掉。随后执行 `targets`、`snapshot`、`click`、`fill`、`press`、`eval`、`screenshot`、`cdp`。
- `status` 只读检查进程、桥状态和 `/proc/net/tcp{,6}` 监听状态，**不会触发 Chrome 允许弹窗**。
- `open` 在目标资料目录不存在时默认拒绝创建，须用户确认后显式加 `--allow-create`。

## 约定

- 主功能是操作全功能 Chrome；资料查询只是前置步骤。
- 先查询，再由用户选择。
- 不把某一个 `Profile X` 写成固定默认值。
- 使用有界面的全功能 Chrome，不用无头浏览器。
- 人工只在选资料、PIN、Passkey、验证码、宿主拦截页或远程调试 Allow 提示时介入。
- `waiting_allow` 期间不要重试或另开连接；步骤之间不要执行 `stop`。
- 多资料同时打开时，新 URL 必须通过 `open --directory "<Profile N>" --url ...` 在目标资料内打开，并仅操作目标资料标签页。
- 用 `chrome://version` 核对资料路径，按唯一网址筛选并核对浏览器上下文。归属不明时暂停。不要用命令行传入密码或验证码。
