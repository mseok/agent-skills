# Reporting model usage

- Make quota lookup available as a skill without model inference. Unless a single provider is specified, report every available provider regardless of the current chat model. On a ChatGPT bridge with a local quota handler, keep a standalone quota exchange out of subsequent model context.
- Keep Claude API usage in its separate runtime. Report that bridge's recorded cost estimate and observation period separately from subscription utilization.
- If Claude's four-week subscription sign-in cannot supply a quota, show the last quota observed in a subscription chat turn together with its observation time. For a one-year Claude token, start the renewal reminder 30 days before the estimated expiry and name `renew-claude-token`. The user performs the sign-in or renewal.
- Read Gemini quota through Antigravity or an explicitly configured ACP runtime's `/usage` command. On an explicit ACP sign-in failure, identify the profile that needs interactive reauthentication. Gemini has no one-year subscription token. Do not substitute a billable API key. With the dedicated Gemini ACP bridge retired, `renew-llm-logins` renews Claude only.
