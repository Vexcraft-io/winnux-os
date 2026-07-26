#!/usr/bin/env python3

from __future__ import annotations

import pathlib
import unittest


REPOSITORY_ROOT = pathlib.Path(__file__).resolve().parents[2]


def normalized_text(path: pathlib.Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


class CommunityHealthTests(unittest.TestCase):
    def test_required_community_files_exist(self) -> None:
        required = (
            "README.md",
            "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md",
            "SECURITY.md",
            "SUPPORT.md",
            ".github/PULL_REQUEST_TEMPLATE.md",
            ".github/ISSUE_TEMPLATE/bug_report.yml",
            ".github/ISSUE_TEMPLATE/feature_request.yml",
            ".github/ISSUE_TEMPLATE/config.yml",
        )
        for relative_path in required:
            with self.subTest(path=relative_path):
                self.assertTrue((REPOSITORY_ROOT / relative_path).is_file())

    def test_public_links_use_current_organization(self) -> None:
        checked_files = (
            REPOSITORY_ROOT / "README.md",
            REPOSITORY_ROOT / "SECURITY.md",
            REPOSITORY_ROOT / ".github/ISSUE_TEMPLATE/config.yml",
        )
        for path in checked_files:
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("Vexcraft-io", text)
                self.assertIn("Winnux-OS", text)

    def test_readme_preserves_evidence_boundaries(self) -> None:
        text = normalized_text(REPOSITORY_ROOT / "README.md")
        self.assertIn("Developer Preview under active development", text)
        self.assertIn("remain unverified", text)
        self.assertIn("QEMU evidence only; no physical certification", text)
        self.assertIn("External code", text)

    def test_security_policy_uses_private_reporting(self) -> None:
        text = normalized_text(REPOSITORY_ROOT / "SECURITY.md")
        self.assertIn("/security/advisories/new", text)
        self.assertIn("no production-supported release", text)
        self.assertIn("cannot promise a response SLA or bug bounty", text)

    def test_pull_request_template_has_required_evidence(self) -> None:
        text = (
            REPOSITORY_ROOT / ".github/PULL_REQUEST_TEMPLATE.md"
        ).read_text(encoding="utf-8")
        for heading in (
            "## Risks",
            "## Tests performed",
            "## Tests not performed",
            "## Rollback plan",
            "## Licensing impact",
            "## AI usage",
            "## Human approval",
        ):
            with self.subTest(heading=heading):
                self.assertIn(heading, text)

    def test_issue_templates_block_unsafe_reporting_paths(self) -> None:
        bug_text = (
            REPOSITORY_ROOT / ".github/ISSUE_TEMPLATE/bug_report.yml"
        ).read_text(encoding="utf-8")
        config_text = (
            REPOSITORY_ROOT / ".github/ISSUE_TEMPLATE/config.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("This is not a security vulnerability", bug_text)
        self.assertIn("disposable data", bug_text)
        self.assertIn("blank_issues_enabled: false", config_text)
        self.assertIn("security/advisories/new", config_text)


if __name__ == "__main__":
    unittest.main()
