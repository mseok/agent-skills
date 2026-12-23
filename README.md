# Personal agent skills

Source repository for reusable personal skills. Edit these files here; installed
skill directories and legacy dot paths point to this checkout.

For the shareable macOS KAIST VPN automation, see
[KAIST VPN Monitor Community](tools/kaist-vpn-monitor/README.md)
for setup, requirements, and validation limits.

- `skills/codex/`: canonical single source for shared skills installed across Codex, Claude and Antigravity (Gemini), including `nature-figure` and `html-research-deck` (talk storylines and HTML slide decks; PPTX decks in the dissertation style on request, with the Pretendard font bundled under `assets/pptx/fonts` and installed automatically).
- `skills/claude` and `skills/gemini`: relative links to `codex` so Codex, Claude and Antigravity share the exact same skill set from one source.
- Retired skills are deleted, not archived; recover one from the Git history when it is needed again.
- `skills/codex/verification-before-completion/` is adapted from obra/superpowers at upstream commit `8ca22db` under MIT. Its LICENSE is included with the skill.
- `hwp-agent-edit` is not in this repository. Its only source is `skills/hwp-agent-edit` in the hwp-local-editor checkout, which links it into `~/.codex/skills` and `~/.claude/skills` with `node scripts/install-skill.mjs --link` (and into Antigravity via `~/dot/bin/install_gemini.sh`); a host has the skill only where that checkout is installed.

## Skills

All 23 shared skills live under `skills/codex/` and are shared across Codex, Claude Code and Antigravity (`skills/claude -> codex`, `skills/gemini -> codex`).

### Papers, Proposals & Applications

| Skill | Role |
|---|---|
| `paper-writing` | Plan, draft, polish and revise English research papers (Nature-family journals & ML conferences; LaTeX/Markdown/Overleaf) with `scripts/check_prose.py` |
| `paper-qa` | Read-only pre-submission QA for journal and ML conference projects (multi-file `.tex`/`.bib` via `scripts/check_project.py`, batched rule review, PDF/figure visual audit, `reference-verification` handoff) |
| `proposal-writing` | Plan, draft, polish and revise English/Korean grant and joint R&D proposals, assigned institutional forms and budgets across DOCX, HWP/HWPX (`hwp-agent-edit`) and Google Docs |
| `proposal-qa` | Read-only pre-submission and revision QA for English/Korean proposals, HWP/HWPX forms and budgets (PI decision fidelity, `scripts/check_proposal.py`, scope/template drift, rendered-page QA) |
| `research-application` | Draft and review postdoc, fellowship and industry research applications, check field limits and prepare for interviews |

### Figures, Slides & Comparisons

| Skill | Role |
|---|---|
| `nature-figure` | Quantitative scientific plots, multi-panel figures and publication artwork (matplotlib, PyMOL, SVG, Figma) |
| `concept-figure` | Scientific illustrations, biology from animals to proteins drawn as vector SVG, method overviews and architecture figures in editable HTML or SVG, with optional rendered layers and visual quality checks |
| `html-research-deck` | Research presentation storylines and static HTML slide decks (plus PPTX/PDF on request) |
| `benchmark-comparison` | Set up, re-aggregate and audit benchmark comparisons with deterministic receipt checks before reporting numbers |

### Literature, Review & Research Continuity

| Skill | Role |
|---|---|
| `reference-verification` | Verify bibliography metadata against official records and audit citation claim support |
| `journal-editor-review` | Simulate target-journal editorial screening or peer review against official journal criteria |
| `research-review` | Investigate papers, compare prior art, audit novelty and evaluate research ideas |
| `single-paper-review` | Create a detailed Korean Obsidian review note for a single paper with embedded figures |
| `research-workflow` | Maintain cumulative Obsidian research question reports across sessions and hosts |
| `experiment-ledger` | Record comparable terminal experiment outcomes and link them to question reports |
| `obsidian-agent-record` | Create or revise reusable agent-facing records in Obsidian (`Inbox/Agents`) |
| `obsidian-user-note` | Write or revise user-requested Obsidian concept notes, prose or meeting notes |

### Harness, Handoffs & Operations

| Skill | Role |
|---|---|
| `harness-maintenance` | Maintain shared rules, skills, Antigravity plugin, host parity and A/B skill evaluations |
| `thread-handoff` | Cross-thread/harness handoffs (`codex-task-state`), swarm/subagent preflight and bulk thread operations |
| `host-context` | Read and maintain host topology, SSH aliases, standing services and tool paths |
| `llm-quota` | Check live Codex, Claude and Gemini subscription quotas and recorded bridge API estimates without inference |
| `message-as-user` | Draft or prepare external messages (email, Slack, collaborator notes) in the user's voice |
| `verification-before-completion` | Require fresh command evidence before claiming work is complete, fixed or passing |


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
