# Reporting model usage

- Make quota lookup available as a skill without model inference. Unless a single provider is specified, report every active provider regardless of the current chat model.
- Read Codex quota via `codex app-server` (`account/rateLimits/read`), and read Gemini quota through Antigravity (`swarm{action: "models", all: true}`) or an explicitly configured ACP runtime's `/usage` command. Never substitute a billable API key or read credential files directly.
