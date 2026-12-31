# iPhone / iPad 真机控制

本技能先把本机控制服务装好并启动，再操作已连接的 iPhone 或 iPad。宿主里没有 `iphone-control` 命令、也没有 `iphone_*` 工具时，不要直接停。先安装、启动服务，再报告设备数和锁屏状态。

运行程序来自第三方 [iphone-control](https://github.com/Derrors/iphone-control)。当前上游说明覆盖 macOS 11+、Linux，以及实验性的 Windows 11。iOS 17 起可用；iOS 27 起可不装 Apple ID 和 WebDriverAgent。本技能不打包该程序。

## 安装与启动

先判断系统：macOS、Linux、WSL 或 Windows。

macOS 或 Linux，用普通用户执行：

```bash
curl -fsSLo iphone-control-install.sh https://github.com/Derrors/iphone-control/releases/latest/download/install.sh
sh iphone-control-install.sh
export PATH="$HOME/.local/bin:$PATH"
```

Linux 还需要系统 `usbmuxd`。WSL 可按 Linux 安装，但上游没有写明 USB 透传。装好后如果 `iphone-control devices` 看不到手机，报告 WSL 设备访问未验证，然后停止。

Windows 11 在非管理员 PowerShell 执行：

```powershell
irm https://github.com/Derrors/iphone-control/releases/latest/download/install.ps1 | iex
```

然后新开终端。Windows 还需要微软商店里的 Apple Devices。

装好后检查：

```bash
command -v iphone-control
iphone-control service status
iphone-control service start
iphone-control doctor
iphone-control devices
iphone-control status
```

服务未安装时用 `iphone-control service install`。不要用 root 或 sudo 运行 `iphone-control`。

## 工具与设备

当前会话已有 `iphone_status` 和 `iphone_list_devices` 时，用这些工具。宿主能添加本机 MCP 时，按 `iphone-control mcp-config` 打印的命令注册，再开新会话。当前会话加不了 MCP 时，改用 `devices` 和 `status`，不要停在“没有工具”。

先回报两件事：设备数，以及锁屏、未锁屏或无法判断。没有设备时，设备数为 0，锁屏状态无法判断，请机主接上数据线并解锁。配对时的信任、解锁、开发者模式和 Apple ID 密码由机主完成。锁屏且未配置自动解锁时，停下来请机主解锁，不要读取锁屏内容。

设备就绪后再读界面。先读元素或截图，再按可见标签点击，每步核对结果。备忘录任务要确认新标题出现在列表里。付款、发送、删除、安装应用或改账号设置前，须有明确授权。屏幕、设备标识和日志只留在本机私有范围。

- 上游程序：[iphone-control](https://github.com/Derrors/iphone-control)
- 本技能说明：[SKILL.md](https://github.com/ordokind/skills/blob/main/skills/operate-iphone/SKILL.md) (`SKILL.md`)
