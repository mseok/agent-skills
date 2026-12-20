---
name: host-context
description: Read and maintain host-local infrastructure topology, SSH aliases, standing services, devices, and shared tool paths across Mac mini, MacBook, Slurm servers, and cloud hubs. Use before SSH, remote jobs, local service management, Tailscale/preview routing, or device/tool troubleshooting.
---

# Host Context (Progressive Disclosure)

Live, machine-specific and private infrastructure facts (Tailscale IPs/domains, SSH routes, ports, standing services, device quirks) stay **host-local** under `~/.codex/` and are never committed to public repositories.

## How to read

1. Read `~/.codex/host-context.md` first. It is a short routing index (one line per host or topic).
2. Open **only** the card under `~/.codex/host-context/` that matches the current task:
   - `macmini-hub.md`: Mac mini hubs, Tailscale node layout, shared local dev tools, and Tether host routing.
   - `services.md`: Standing local services, LaunchAgents, ports, gateways, and preview URLs.
   - `messi.md`: Lab Slurm server SSH routes, login-node norms, and remote tool tunnels.
   - `runpod-hub.md`: Cloud research hub SSH, remote-control daemon, and container persistence caveats.
   - `devices-and-tools.md`: MacBook, Android phone (ADB), macOS TCC/SSH limits, Hancom/KakaoTalk operational notes, and connector quirks.

## How to maintain (anti-bloat rules)

- **Update in place, never append.** Replace superseded facts directly instead of adding dated patches or `"supersedes the note above"` blocks.
- **Keep each card concise (under ~3 KB).** Store current operational state only; never keep resolved incident diaries, one-off commit/propagation logs, or verbatim chat quotes.
- **Keep project specifics out.** Project virtual environments, build rules, and repo settings belong in each project's `AGENTS.md` or README, not in global host context.
- **Keep private topology local.** Never copy private IPs, tailnet hostnames, tokens, or pod IDs into `~/dot` or `~/agent-skills`.
