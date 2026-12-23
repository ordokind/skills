# iPhone / iPad 真机控制

本技能依赖第三方 [iphone-control](https://github.com/Derrors/iphone-control) 的本机服务和 MCP 工具。请先安装上游技能与守护进程。

在本机先确认命令和服务：

```bash
command -v iphone-control
iphone-control service status
```

优先使用 USB。由机主完成配对、解锁和开发者模式。锁屏且未配置自动解锁时，停下来请机主解锁，不要读取锁屏内容。MCP 能列出设备后再查看界面。先读元素或截图，再按可见标签点击，每步核对结果。付款、发送、删除、安装应用或改账号设置前，须有明确授权。屏幕、设备标识和日志只留在本机私有范围。

- 上游技能与服务：[iphone-control](https://github.com/Derrors/iphone-control)
- 本技能说明：[SKILL.md](https://github.com/ordokind/skills/blob/main/skills/operate-iphone/SKILL.md) (`SKILL.md`)
