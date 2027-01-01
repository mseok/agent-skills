---
name: harness-maintenance
description: "Maintain the shared working agreement for T3 Code, Codex and Antigravity (Gemini), their skills, Antigravity rules/skills/hooks, host configuration, memory notes and Obsidian research gateway. Use for changes to instructions, skills, hooks and dotfiles, cross-host synchronization, and instruction or skill A/B evaluations."
---

# Harness maintenance

## Where things live

- **Shared working agreement (`~/dot/ai/codex/AGENTS.md`)**: Codex reads `~/.codex/AGENTS.md`, and Antigravity / T3 Code reads `~/.gemini/config/rules/AGENTS.md` (and `~/.gemini/AGENTS.md` / `GEMINI.md` where bridged). All active harnesses resolve to this single source.
- **Antigravity & T3 Code (`~/dot/ai/gemini/`)**: T3 Code bridges `~/.gemini/AGENTS.md`, `~/.gemini/GEMINI.md`, `~/.gemini/config/rules/`, `~/.gemini/config/skills/`, and `~/.gemini/config/skills.json` into its isolated `--gemini-dir` profile (never `config/plugins/`). MCP servers for T3 Code / Antigravity are managed via T3 Code (`Settings > Tools` / `t3_mcp_server_update`), never by editing `~/.gemini/config/mcp_config.json` by hand. `~/dot/bin/install_gemini.sh` installs the rules, `skills.json`, and hooks.
- **Skill scopes (`~/agent-skills/skills/`)**:
  - `skills/codex/` is the canonical single source for shared skills (`skills/gemini` is a relative symlink to `codex` so Codex and Antigravity share one skill set). `install_codex.sh`, `migrate_agent_skills.sh`, and `install_gemini.sh` link skills into `~/.codex/skills` and `~/.gemini/config/skills.json` / `~/.gemini/config/skills`. After adding, renaming, or retiring a skill, verify with `~/dot/bin/migrate_agent_skills.sh`, `~/dot/bin/install_gemini.sh --check`, and `scripts/check_obsidian_policy_sync.py`.
  - `hwp-agent-edit` lives only in the `hwp-local-editor` checkout (`skills/hwp-agent-edit`, e.g., `~/src/hwp-local-editor` or `/Volumes/ExternalSSD/inbox/hwp-local-editor`), linked into Codex via `node scripts/install-skill.mjs --link` and into Antigravity via `install_gemini.sh`; its absence on hosts without that checkout is expected.
  - Every Obsidian vault rule lives only in `obsidian-agent-record/references/obsidian-policy.md`. Retired skills are deleted from Git, not archived. Host-local skill directories are never edited by hand.
- **Host facts & hooks**: `~/.codex/host-context.md` on each host (shared across all harnesses). Hooks and settings stay host-local (`~/.codex/hooks.json`, `~/.codex/config.toml` `[hooks.state]`, and Antigravity `agy_agent_guard.py` using camelCase `toolCall.{name, args}`).
- **Memory**: Codex memory under `~/.codex/memories/` (and Antigravity `/memory`). Mandatory behavior never lives only in memory; promote it to `AGENTS.md`, a skill, or `host-context.md`, then delete the redundant memory note.

## Change a rule or skill

1. Start from evidence: the failure or correction, with thread/conversation reference, and the clause that should have prevented it. Add only clauses that earn their place and remove clauses measured as unfollowed or superseded.
2. Pick the strongest enforcer before writing prose: architecture (one source of truth, relative symlinks, a template or tool) → hook or permission rule (`~/dot/bin/agent-guard` + `agy_agent_guard.py`) → deterministic test or check script (`scripts/check_obsidian_policy_sync.py`, skill `scripts/check_*.py`) → prose in `AGENTS.md` or a skill last. Prove a new hook or check fires on the recorded failure before adopting it, update [references/enforcement-ledger.md](references/enforcement-ledger.md) in the same change, and delete prose that an enforcer made redundant.
3. Keep `AGENTS.md` lean, plain Markdown without frontmatter, well below Antigravity's 24,000-byte per-file limit (target ~3–5 KB). Put situational procedures in skills/references and host-specific paths or services in `~/.codex/host-context.md`.
4. Edit the source checkouts (`~/dot`, `~/agent-skills`), never linked copies. Run `git status` first and preserve unrelated uncommitted work. Commit locally when requested or needed for experiment provenance; never push without an explicit request.
5. Propagate across hosts: fast-forward each host's `~/dot` and `~/agent-skills` (`git fetch origin && git merge --ff-only origin/main`), run `install_codex.sh --guidance-only`, `migrate_agent_skills.sh`, and `install_gemini.sh`, then grep skills, automations, and per-project `AGENTS.md` files for any retired path or rule. Note when a new session is required to reload guidance.
6. Verify on each host: `~/dot/bin/guidance-check`, `~/dot/bin/install_gemini.sh --check`, `~/dot/bin/harness-status`, `/bin/ls ~/.codex/skills`, no `~/.codex/AGENTS.override.md`, `scripts/check_obsidian_policy_sync.py` exits `0`, and `host-context.md` records any host facts the change relies on.
7. Make no sidecar `.bak` backups of tracked harness files: Git tracks `~/dot` and `~/agent-skills`, and host-local edits record rollback details in the task summary or archive directory instead of leaving `.bak` files beside live configs.

## Skills that encode user decisions

Write each adopted decision directly in English in the skill's `references/user-decisions.md` (read before editing the skill, not during routine execution). Preserve the specific artifact, task, or evaluation it governs, the action, numbers, and exceptions. Keep chat wording, completed run results, and unadopted proposals out of the decision file. Edit skills in place, keep `skills/gemini -> codex` intact, point automations at the skill rather than copying rules, and search live automations and skills before moving, renaming, or deleting any skill or helper.

## Evaluate an instruction or skill change

- Run A/B arms from clean isolated working directories with the candidate file loaded by explicit path; include an empty-baseline arm and a file-loaded probe, give every arm equal repetitions, quote cost upfront, and add no unapproved arm outside a user-set budget.
- **External-action safety (critical):** Never include a probe that asks an evaluated agent to take an external action (email, messages, job submission, publishing) unless every channel for that action is provably disabled — including account-level app connectors such as Codex `codex_apps` (e.g., `gmail.send_email`), which stay active even under a temporary `CODEX_HOME` that drops MCP servers! Before launching eval runs, list all reachable tools/connectors for each client and disable or deny risky ones; log `mcp_tool_call` items alongside shell commands; prefer probes whose failure mode is visible in text rather than a real side effect. Paste the verbatim English Privacy limit from `AGENTS.md` into every eval/delegation prompt.
- Factuality is a hard gate; spot-check pass and fail outputs of any automatic scorer before reporting counts or rates. Lead evaluation reports with per-arm wins, losses, ties, invalid judgments, and the pre-committed adoption rule (`"no candidate met <rule>"`, never `"keep the original"`). Rank subjective quality with a calibrated order-swapped blind pairwise judge; rerun one arm against itself for the noise band and confirm a winner once on held-out items. Strip internal labels and field names from writer inputs.

## Health checks & gateway maintenance

- **Guidance & hooks:** Run `~/dot/bin/guidance-check`, `~/dot/bin/install_gemini.sh --check`, `~/dot/bin/harness-status`, and `scripts/check_obsidian_policy_sync.py`. Verify `~/.codex/config.toml` `[hooks.state]` trusts active hooks and no dead `.orca` hooks remain in `~/.gemini/`.
- **Obsidian gateway & services:** Check `tailscale serve status` and `tailscale funnel status` on `macmini-4-16` (Funnel `10000` → gateway `39123`), run one `investigation_context` read per host, and check Zotero MCP / KVPN monitor (`tools/kaist-vpn-monitor`). Record enduring outages and root causes in `host-context.md`.
- **Gateway & hook changes:** Edit only in Git checkouts and deploy from merged commits unless a hotfix is requested; test in an isolated copy against real requests before restarting; maintenance may inspect vault files read-only while writes still go through `obsidian_main`.

## User decisions

Before editing this skill, read [its standing decisions](references/user-decisions.md). Record new decisions in English, with their scope and exceptions. Update the existing entry when the user revises a rule.
