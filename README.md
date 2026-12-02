# Personal agent skills

Source repository for reusable personal skills. Edit these files here; installed
skill directories and legacy dot paths point to this checkout.

For the shareable macOS KAIST VPN automation, see
[KAIST VPN Monitor Community](tools/kaist-vpn-monitor/README.md)
for setup, requirements, and validation limits.

- `skills/codex/`: shared skill source installed for both Codex and Claude, including `nature-figure` and `html-research-deck` (talk storylines and HTML slide decks; PPTX decks in the dissertation style on request, with the Pretendard font bundled under `assets/pptx/fonts` and installed automatically).
- `skills/codex/usage-progress/`: a Claude Code plugin, not a skill; it has no `SKILL.md`, so only the link in `~/.claude/skills` loads it.
- `skills/claude`: a link to `skills/codex`, kept so that older paths resolve across the shared Codex/Claude scope.
- `skills/gemini/` selects the Antigravity skills through relative links to `../codex/<skill>`. Codex/Claude-only entries, including `bio-safe-reading` and `usage-progress`, are omitted.
- Retired skills are deleted, not archived; recover one from the Git history when it is needed again.
- `skills/codex/verification-before-completion/` is adapted from obra/superpowers at upstream commit `8ca22db` under MIT. Its LICENSE is included with the skill.
- `hwp-agent-edit` is not in this repository. Its only source is `skills/hwp-agent-edit` in the hwp-local-editor checkout, which links it into `~/.codex/skills` and `~/.claude/skills` with `node scripts/install-skill.mjs --link` (and into Antigravity via `~/dot/bin/install_gemini.sh`); a host has the skill only where that checkout is installed.


## Install or migrate

With the companion dot checkout available:

```bash
~/dot/bin/migrate_agent_skills.sh --destination ~/agent-skills --dry-run
~/dot/bin/migrate_agent_skills.sh --destination ~/agent-skills
```

For Antigravity (Gemini), link and verify `skills/gemini/` with:

```bash
~/dot/bin/install_gemini.sh
~/dot/bin/install_gemini.sh --check
```

The installer links individual skills under `~/.codex/skills` and
`~/.claude/skills` and removes links left by deleted or moved skills. It preserves host-owned `.system` skills and unrelated
plugins. `AGENT_SKILLS_HOME` overrides the default source checkout location.
The normal dot Codex installer invokes the same migration.

For another machine, clone the public repository first, then run migration:

```bash
git clone https://github.com/mseok/agent-skills.git ~/agent-skills
~/dot/bin/migrate_agent_skills.sh
```

## Repository boundary

Track skill instructions, helpers, reference documents and lightweight test fixtures. Keep research outputs, private review material, credentials, installed environments and generated caches outside the repository.
