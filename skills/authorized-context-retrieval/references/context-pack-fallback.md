# Context Pack Fallback Guide (Non-MCP AI Clients)

If the current AI client cannot use the authorized MCP connection, use a mobile handoff card or **Context Pack v1.0** instead of pasting raw local files.

## On a phone: one card for ChatGPT, Gemini and Doubao

1. In the first AI, ask: **“Summarize the current goal, decisions, constraints and next step in under 200 words. Do not include names, contacts, secrets or raw transcripts.”**
2. Copy the summary, open [OrdoKind Handoff](https://mcp.ordokind.com/), paste it into the conclusions field and write the next task. Optionally select already authorized Vault snippets.
3. Review the card and copy. Switch to the next AI's existing conversation and paste. The user decides when to send. Sharing is optional and its targets vary by phone.

The desktop Context Pack runs the full deterministic Vault export. The mobile text draft stays on the device and has a narrower safety check; always check what you copy. The mobile “save draft” action saves only the two text fields, not Vault results.

## Option A: Local CLI (requires a separate OrdoKind CLI installation)

Run locally against the Vault directory the user selects. An AI in a cloud workspace should not look for the user's files.

1. Preview included documents, character count, and PII redaction counts first:
   ```bash
   ordokind vault pack --root <vault-dir> --domains coding,writing --max-chars 6000 --dry-run --json
   ```
2. Generate the sanitized Markdown pack to a file outside protected Vault directories:
   ```bash
   ordokind vault pack --root <vault-dir> --domains coding,writing --max-chars 6000 --output ./context-pack.md
   ```
3. Review the exported file, then let the user select and share only the relevant text in the target AI conversation.

## Option B: OrdoKind Studio Local Web Console

1. Launch loopback-only Studio:
   ```bash
   ordokind vault studio --root <vault-dir> --port 8765
   ```
2. Open the **Context Pack** tab, select domains and character cap (`2,000` / `6,000` / `12,000` / `24,000`), click **生成脱敏包**, then click **复制 Markdown**.

## Export boundaries

- `L3` and `vault-private/` files are excluded.
- Unapproved `L2`, unverified `inbox/` drafts, expired notes, and files containing PEM private keys are excluded.
- `L1` documents pass through redaction rules. Automated checks may miss sensitive details, so review what will be shared.
