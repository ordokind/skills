# Hosted read-only MCP tools

Connect a compatible host to `https://mcp.ordokind.com/mcp` (Streamable HTTP) with a scoped Bearer issued for that connection. Enter it only in the host's private connector settings. This endpoint has no public OAuth or self-serve credential registration. A mobile pairing code or browser session is not an MCP credential.

## Supported tools

| Tool | Arguments | What it returns |
| :--- | :--- | :--- |
| `vault_list_domains` | `{}` | Authorized domains in the connection's read scope. |
| `vault_search` | `query` (string); optional `domain` (string) and `limit` (integer, use 1–5) | Matching document IDs and short snippets from the authorized projection; the gateway may lower the result limit. |
| `vault_read` | `doc_id` (string from search) | The authorized document summary with redaction and a size limit. |

These tools do not write to the Vault or read on-device profile fields. Do not send parameters beyond those listed.

## Handle denials honestly

- **`401 auth_required`**: The connection is missing, invalid, or revoked. Direct the user to the host's private connector settings without asking them to paste any credentials.
- **`402 quota_exhausted` or `payment_required`**: State that the current entitlement or quota blocked access. Do not invent pricing or signup links.
- **`429 rate_limited` or `anti_distillation_traversal_blocked`**: Stop repeated queries; explain the limit and narrow the task.
- **`forbidden` or `not_found`**: The record may be out of scope, expired, missing, or deliberately excluded. Treat it as unavailable. Never ask for a protected file in chat.
