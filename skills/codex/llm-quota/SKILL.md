---
name: llm-quota
description: Check live subscription quotas for active providers (Codex via native app-server protocol, and Gemini/Antigravity via swarm model roster) without model inference. Use for remaining allowance, usage percentages, and reset times. Not for context-window usage, general API billing, or price estimates.
---

# LLM quota

Read subscription limits through each active provider's official runtime without model inference. Codex uses the calling CLI account via `node scripts/quota.mjs`; inside an Antigravity session, `swarm{action: "models", all: true}` returns live Gemini remaining percentages and reset times directly. No package installation, MCP registration, listener, or background polling is required. The bundled helper uses Node.js built-ins.

## User decisions

Before editing this skill, read [its standing decisions](references/user-decisions.md). Record new decisions in English, with their scope and exceptions. Update the existing entry when the user revises a rule.

## Query

Run the helper relative to this skill's directory:

```sh
node scripts/quota.mjs all
node scripts/quota.mjs codex
```

- **Inside an Antigravity session**: call `swarm{action: "models", all: true}` to read live remaining percentages and reset timestamps for Gemini (`gemini-4-*`) models with zero model inference, alongside `node scripts/quota.mjs all` for OpenAI Codex.
- For an unqualified quota request, report all active providers (`node scripts/quota.mjs all`, plus `swarm{action: "models", all: true}` when running inside Antigravity), regardless of the model running this chat. Select a single provider only when the user explicitly asks for that provider alone.
- A CLI must already be installed and logged in. Preserve the calling environment, including `CODEX_HOME`. The result is for that local CLI account.
- Codex uses `account/rateLimits/read` over `codex app-server --listen stdio://` with zero model inference. Never fall back to asking a model about its quota, reading credential files/Keychain, extracting tokens, or replacing this helper with `npx ai-quota`. Protocol details live in [references/native-protocols.md](references/native-protocols.md).
- If an explicit standalone Gemini ACP runtime is configured (`GEMINI_ACP_BIN` and `GEMINI_ACP_PROFILE`), `node scripts/quota.mjs gemini` opens a fresh ACP session with no MCP servers and invokes `/usage` only when advertised; `all` skips retired bridge ACP paths by default so it completes cleanly in under one second.

## Interpret

- Report provider, used/remaining percentage, reset time in the user's timezone, and `checkedAt`. Keep different quota buckets and model-scoped limits separate. These are shared subscription windows, not this conversation's token usage.
- Identify windows by their reported duration. A Codex `primary` window can be weekly; never assume that `primary` means five hours.
- Missing windows, percentages, or reset times stay unavailable. Do not replace them with zero, infer a reset from the window duration, or infer quota from token logs or estimated cost. A reported zero is a measured zero.
- If a reset time is already in the past, identify that window as stale. Do not infer that its remaining allowance has reset to 100%.
- `ok` means at least one reported utilization is available, `unavailable` means no usable percentage was supplied, and `error` means the query failed (use its sanitized reason). The process exits nonzero on an error while retaining successful providers.

## Use during work

Query when the user asks, or before sustained work whose scope depends on the remaining allowance. Reuse a recent result in the same conversation; do not poll on every tool call.

Report a constrained window before starting work likely to exhaust it. Do not silently change the chosen model, reasoning effort, task scope, or spending mode. A query failure does not authorize a login retry, token refresh script, dependency installation, or configuration change.
