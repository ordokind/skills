# Android 真机控制

在 Linux 安装 Python 3.10+ 和 Android 平台工具 adb。请由机主在手机上确认 USB 调试授权。投屏、录制、中文粘贴另用 scrcpy。先执行 `python3 scripts/android_control.py --json check`，只读统计连接和授权状态，不输出序列号或屏幕内容。

在本目录用 Bash 启动一次独立任务，先查看设备并将 serial 换成目标序列号。

```bash
adb devices -l
serial=目标序列号
task="settings-$$"
ctl=(python3 scripts/android_control.py --serial "$serial" --session "$task")
"${ctl[@]}" snapshot
```

按快照选择目标，使用 `tap e1`、`swipe up`、`back` 或 `home`。在普通编辑框聚焦后使用 `text Test42` 或 `printf '%s' '中文' | "${ctl[@]}" paste`。每步核对返回的包名和文本，必要时重新读取。全局参数 `--json`、`--limit 100` 放在子命令前。成功退出只表示取到结果，业务成功需额外判断。

临时目录只缓存设备与会话对应的页面摘要，引用有效期 180 秒，操作后重新编号。并行会话须分别命名，同一手机按顺序控制。截图用 `screenshot 新文件.png`，按原图像素执行 `point X Y`。文件已存在会拒绝覆盖。仅在私有目录短期留存，勿提交屏幕、序列号或日志。

- [ADB 操作](https://github.com/ordokind/skills/blob/main/skills/operate-android/references/adb.md) (`references/adb.md`)
- [投屏、录制与剪贴板](https://github.com/ordokind/skills/blob/main/skills/operate-android/references/scrcpy.md) (`references/scrcpy.md`)
- [常见问题](https://github.com/ordokind/skills/blob/main/skills/operate-android/references/troubleshooting.md) (`references/troubleshooting.md`)
