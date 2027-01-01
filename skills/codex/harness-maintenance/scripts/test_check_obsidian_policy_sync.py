#!/usr/bin/env python3
"""Unit tests for check_obsidian_policy_sync.py across synthetic clean/dirty trees and live skills."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_obsidian_policy_sync import _collect_scan_files, audit_skills_root, main


class CheckObsidianPolicySyncTests(unittest.TestCase):
    def test_clean_tree_with_directory_symlink_deduplicates_and_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            policy = root / "codex" / "obsidian-agent-record" / "references" / "obsidian-policy.md"
            policy.parent.mkdir(parents=True)
            policy.write_text(
                "# Policy\n## 2. 실행된 배치 및 단건 기록 색인 (Evidence Index)\n"
                "`provenance_state`: `retained`, `partial`, `unverified`, `not-applicable`\n",
                encoding="utf-8",
            )
            un = root / "codex" / "obsidian-user-note"
            un.mkdir(parents=True)
            (un / "SKILL.md").write_text(
                '- **Concepts:** use `knowledge_revise(action: "create", path: "Concepts/<title>.md")` '
                "with YAML `title`, `created`, `updated`, `tags`.\n",
                encoding="utf-8",
            )
            deck = root / "codex" / "html-research-deck"
            deck.mkdir(parents=True)
            (deck / "SKILL.md").write_text(
                "Deck workflow (the former `research-talk` skill was merged into this one on 2026-11-12).\n",
                encoding="utf-8",
            )
            hm_cod = root / "codex" / "harness-maintenance" / "references"
            hm_cod.mkdir(parents=True)
            (hm_cod.parent / "SKILL.md").write_text("# Unified multi-harness maintenance\n", encoding="utf-8")
            (hm_cod / "user-decisions.md").write_text("- 2026-11-18: unified.\n", encoding="utf-8")
            (root / "gemini").symlink_to("codex")

            router = Path(tmp) / "research-router.md"
            router.write_text("Uses html-research-deck and obsidian-agent-record.\n", encoding="utf-8")
            scanned = _collect_scan_files(root / "codex", root / "gemini", router)
            self.assertEqual(len(scanned), len({p.resolve() for p in scanned}))
            self.assertEqual(audit_skills_root(root, router), [])
            self.assertEqual(main(["--skills-root", str(root), "--router", str(router)]), 0)

    def test_dirty_tree_catches_all_defect_classes_including_references(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            policy = root / "codex" / "obsidian-agent-record" / "references" / "obsidian-policy.md"
            policy.parent.mkdir(parents=True)
            policy.write_text(
                "# Policy\n## 2. 실행된 배치 및 단건 기록 색인 (Evidence Index)\n"
                "`provenance_state`: `retained`, `partial`, `unverified`, `not-applicable`\n",
                encoding="utf-8",
            )
            rw = root / "codex" / "research-workflow"
            (rw / "references").mkdir(parents=True)
            (rw / "SKILL.md").write_text(
                "Add to ## 2. 실행된 배치 및 단건 기록 색인 (Evidence Index) and run renew-gemini-login or claude rc.\n",
                encoding="utf-8",
            )
            (rw / "references" / "stale.md").write_text(
                "Follow live-docs-and-gui.md via migrated-settings_obsidian_main on MacBook with Opus 5.5, Claude Fable, and cover-letter.\n",
                encoding="utf-8",
            )
            un = root / "codex" / "obsidian-user-note"
            un.mkdir(parents=True)
            (un / "SKILL.md").write_text(
                '- **Concepts:** use `knowledge_revise(action: "create", path: "Concepts/<title>.md")` '
                "with YAML `title`, `created`, `tags`.\n",
                encoding="utf-8",
            )
            hm_cod = root / "codex" / "harness-maintenance" / "references"
            hm_cod.mkdir(parents=True)
            (hm_cod.parent / "SKILL.md").write_text("One scope: never add a second scope.\n", encoding="utf-8")
            (hm_cod / "user-decisions.md").write_text("- 2026-11-10: old.\n", encoding="utf-8")

            hm_gem = root / "gemini" / "harness-maintenance" / "references"
            hm_gem.mkdir(parents=True)
            (hm_gem.parent / "SKILL.md").write_text("# Fork\n", encoding="utf-8")
            (hm_gem / "user-decisions.md").write_text("- 2026-11-18: new.\n", encoding="utf-8")
            (root / "gemini" / "broken-skill").symlink_to("../codex/does-not-exist")

            router = Path(tmp) / "research-router.md"
            router.write_text("Uses research-talk's presentation note.\n", encoding="utf-8")

            issues = audit_skills_root(root, router)
            kinds = {str(item["kind"]) for item in issues}
            self.assertEqual(
                kinds,
                {
                    "broken_gemini_symlink",
                    "duplicate_policy_rule",
                    "missing_updated_field",
                    "retired_reference",
                    "user_decisions_divergence",
                },
            )
            ref_details = {str(item["detail"]) for item in issues if str(item["path"]).endswith("stale.md")}
            self.assertEqual(len(ref_details), 6)
            self.assertEqual(main(["--skills-root", str(root), "--router", str(router), "--json"]), 1)

    def test_wrong_gemini_symlink_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills"
            policy = root / "codex" / "obsidian-agent-record" / "references" / "obsidian-policy.md"
            policy.parent.mkdir(parents=True)
            policy.write_text("# Policy\n", encoding="utf-8")
            (root / "other").mkdir()
            (root / "gemini").symlink_to("other")
            issues = audit_skills_root(root)
            self.assertEqual([item["kind"] for item in issues], ["broken_gemini_symlink"])

    def test_live_repository_skills_pass(self) -> None:
        skills_root = Path(__file__).resolve().parents[3]
        self.assertEqual(audit_skills_root(skills_root), [])


if __name__ == "__main__":
    unittest.main()
