# Native quota protocols

Recheck the protocol if a newer CLI rejects a request; do not fall back to credentials or a model prompt.

## Design principles

Auth stays inside the official runtimes (never read `auth.json` or Keychain directly, unlike third-party wrappers). The helper checks active native providers only: Codex CLI (`account/rateLimits/read`), Antigravity native model-roster quotas (`swarm{action: "models", all: true}` inside Antigravity sessions), and optional explicit Gemini ACP overrides (`GEMINI_ACP_BIN`).

## Codex

Launch `codex app-server --listen stdio://`, send JSON-RPC `initialize`, then the `initialized` notification, then `account/rateLimits/read`. No thread or turn is created. See the [official app-server protocol](https://learn.chatgpt.com/docs/app-server#6-rate-limits-chatgpt).

Prefer the complete `rateLimitsByLimitId` map when present; otherwise read `rateLimits`. For each bucket, preserve `primary` and `secondary`, `usedPercent`, `windowDurationMins`, and `resetsAt`. Use the reported duration to identify 300-minute and 10080-minute windows; a `primary` window can be weekly.

## Failure and privacy boundaries

Each subprocess has one 25-second deadline and is terminated after its response. No automatic retry is performed. Missing CLIs, rejected initialization or quota requests, unexpected interactive requests, invalid stream JSON, and early exit produce a sanitized error. Raw initialization data, stderr, account identifiers, and token-bearing data are never printed or persisted.

## Gemini in Antigravity sessions and optional explicit ACP

Inside an Antigravity session, `swarm{action: "models", all: true}` reads the local Language Server's live model table directly with zero model inference, returning `quota_remaining` percentages and `quota_resets` timestamps for active Gemini (`gemini-4-*`) models.

When `GEMINI_ACP_BIN` and `GEMINI_ACP_PROFILE` are explicitly set to an active ACP runtime and profile, `node scripts/quota.mjs gemini` (`scripts/gemini-acp.mjs`) sends `initialize`, then `session/new` with no MCP servers, waits for `available_commands_update`, and invokes `/usage` via `session/prompt` only when advertised. It preserves native credential ownership and aborts on any tool call or positive `usage_update.used` token activity. An explicit missing binary/profile returns `acp_runtime_missing` / `acp_profile_missing`.
