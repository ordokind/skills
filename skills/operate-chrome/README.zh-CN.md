# operate-chrome

让 Agent 操作有界面的全功能本机 Chrome。可为一个项目指定本机专用资料。确认资料归属后，通过单连接持久 CDP 桥完成浏览操作。人工仅在必要时介入。旧名为 `chrome-profile-lookup`。

## 用法

支持 Linux、Windows 和 macOS 桌面。需要 Chrome 144+ 和 Python 3.10+，只依赖标准库。使用运行 Chrome 的系统账号。Windows 请在原生 PowerShell 中把下方 `python3` 换为 `py -3 -X utf8` 或 `python -X utf8`，不要通过 WSL 操作 Windows Chrome。macOS 和 Linux 使用 `python3`。

进入安装后的技能目录，已绑定的项目先做下方的本机检查。首次使用执行列表查询，选定后再把 `<Profile N>` 换成实际目录名。按需在 `chrome://inspect/#remote-debugging` 开启远程调试。

```bash
python3 scripts/list_chrome_profiles.py --json --fields directory,name,path,exists
python3 scripts/chrome_agent_session.py --json status
python3 scripts/chrome_agent_session.py --json attach-plan --directory "<Profile N>"
python3 scripts/chrome_cdp_bridge.py --json start --directory "<Profile N>" --wait-allow 180
python3 scripts/chrome_cdp_bridge.py --json targets --directory "<Profile N>" --url-contains "<任务网址>"
```

- 上面的列表只显示目录、显示名、路径和存在状态。需要区分同名资料且用户要求时再查邮箱。邮箱只用于当场选择，不写入 Git 或交接。
- `chrome_cdp_bridge.py` 仅使用 Python 3 标准库，针对 Chrome 144+ 每次 WebSocket 握手都会弹「Allow remote debugging?」的问题：
  - 单例守护：已有 `waiting_allow` / `connected` 桥时绝不重复建连。
  - 耐心等待：默认 `--wait-allow 180` 秒等待你点击一次 **Allow**，不会像短超时工具那样频繁超时重连导致连续弹窗。
  - 长连接保活：连接成功后每 20 秒发送 Ping 保活。Linux 和 macOS 使用权限为 0600 的 Unix 套接字。Windows 使用经过身份验证的命名管道，缓存中的 .sock 文件含临时密钥，禁止输出或同步。随后执行 `targets`、`snapshot`、`click`、`fill`、`press`、`eval`、`screenshot`、`cdp`。
- `status` 只读检查进程、桥状态和本机监听状态（Linux 使用 procfs，Windows 和 macOS 使用 netstat），**不会触发 Chrome 允许弹窗**。
- `open` 在目标资料目录不存在时默认拒绝创建，须用户确认后显式加 `--allow-create`。

### 默认位置

| 系统 | Chrome 稳定版数据目录 | 桥接缓存 |
| --- | --- | --- |
| Linux | `~/.config/google-chrome` | `~/.cache/operate-chrome` |
| Windows | `%LOCALAPPDATA%\Google\Chrome\User Data` | `%LOCALAPPDATA%\operate-chrome` |
| macOS | `~/Library/Application Support/Google/Chrome` | `~/Library/Caches/operate-chrome` |

非标准安装可把 `OPERATE_CHROME_BIN` 设为可信 Chrome 可执行文件的绝对路径，macOS 指向 .app 内的实际程序。自定义根目录时，给 `chrome_agent_session.py` 的子命令前和 `chrome_cdp_bridge.py` 的子命令后分别加上 `--user-data-dir "数据目录"`。先用 `open --directory "Profile 1" --dry-run` 检查启动参数，示例编号需换成已确认的资料。

## 记住本机的项目资料

1. 换电脑先提示用户选择专用资料，或通过 Chrome 头像菜单添加新资料。即使编号相同也要重新确认。其他项目可自行选择，不继承当前项目的授权。
2. 用户要求改名时，在选定窗口进入「设置 → 您与 Google → 自定义个人资料」，把名称改为如 `Demo · Agent`。点击标题使输入框失焦，再查看列表并核对 `chrome://version/` 的完整 Profile Path。只改显示名，保留原目录和 Google 账号。
3. 仅在用户要求长期使用时执行第一条命令，把核对过的输出保存到本机私有、不进 Git、不同步的文件。项目名从当前项目独立确定。后续先执行第二条。工具只读本地元数据，不会修改 Chrome。自定义数据根目录需为各命令统一传入 `--user-data-dir`。

```bash
python3 scripts/profile_binding.py --project demo --prepare "<版本页完整路径>"
python3 scripts/profile_binding.py --project demo --check "<本机绑定文件>"
```

检查项目、完整路径、目录编号、显示名及文件系统设备号和 inode。退出码 2 表示需重新确认。挂载变化也可能触发复核。通过时可复用原选择，仍须核对版本页和目标标签的 `browserContextId`，再操作页面。详细存储示例见 `references/chrome-profiles.md`。

## 约定

- 主功能是操作全功能 Chrome；资料查询只是前置步骤。
- 复用已授权的单一持久连接。缺少有效选择时先查询，再由用户选择。
- 不把某一个 `Profile X` 写成固定默认值。
- 使用有界面的全功能 Chrome，不用无头浏览器。
- 人工只在选资料、PIN、Passkey、验证码、宿主拦截页或远程调试 Allow 提示时介入。
- `waiting_allow` 期间不要重试或另开连接；步骤之间不要执行 `stop`。
- 多资料同时打开时，新 URL 必须通过 `open --directory "<Profile N>" --url ...` 在目标资料内打开，并仅操作目标资料标签页。
- 用 `chrome://version` 核对资料路径，按唯一网址筛选并核对浏览器上下文。归属不明时暂停。不要用命令行传入密码或验证码。
