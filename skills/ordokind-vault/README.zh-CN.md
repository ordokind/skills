# OrdoKind Vault（中文使用说明）

这是 OrdoKind 的 MIT 开源 Skill。资料留在你掌控的 Vault；这个包只说明 AI 何时能按需取用你明确授权分享的内容，不传输 Vault，不包含个人资料、连接凭据或网关实现。安装与授权是两步。

- **本地功能**：已另行安装 OrdoKind CLI 的用户可进行目录体检和离线脱敏 Context Pack 导出。Skill 安装不会安装 CLI；未装 CLI 也可使用手机交接卡或已获授权的远程连接。
- **手机通用入口**：[OrdoKind 手机交接](https://mcp.ordokind.com/)提供预览、复制、可选 Vault 摘要及回原 App 粘贴的流程；普通手机聊天不需要先安装技能或配置 MCP。
- **远程 MCP**：兼容宿主使用 `https://mcp.ordokind.com/mcp`（Streamable HTTP），在宿主连接器的私有设置中配置单独发放的 Bearer。只读工具只返回授权的 L0/L1 投影，不能访问本机身高、鞋码等独立字段，也不接受回写；没有公开 OAuth 或凭据自助注册。不要在聊天、Skill 或共享配置中填写令牌。
- **包内文档**：入口是 `SKILL.md`，工具说明在 `references/mcp-tools-and-scopes.md`，无连接时看 `references/context-pack-fallback.md`。用户要求整理草稿时可使用 `templates/memory-proposal.md`，由用户核对后自行回存。
