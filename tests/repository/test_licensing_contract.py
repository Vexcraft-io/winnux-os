#!/usr/bin/env python3

from __future__ import annotations

import pathlib
import unittest


REPOSITORY_ROOT = pathlib.Path(__file__).resolve().parents[2]
ADR = REPOSITORY_ROOT / "docs/adr/0006-licensing-and-distribution-compliance.md"
BOUNDARIES = REPOSITORY_ROOT / "docs/legal/LICENSING-BOUNDARIES.md"
NOTICES_TEMPLATE = REPOSITORY_ROOT / "docs/legal/THIRD-PARTY-NOTICES.template.md"
SOURCE_PLAN = REPOSITORY_ROOT / "docs/legal/SOURCE-COMPLIANCE-PLAN.md"


class LicensingContractTests(unittest.TestCase):
    def test_required_compliance_documents_exist(self) -> None:
        for path in (ADR, BOUNDARIES, NOTICES_TEMPLATE, SOURCE_PLAN):
            with self.subTest(path=path):
                self.assertTrue(path.is_file(), f"missing licensing document: {path}")

    def test_adr_remains_proposed_until_legal_review(self) -> None:
        text = ADR.read_text(encoding="utf-8")
        self.assertIn("- **Status:** Proposed", text)
        self.assertIn("qualified legal review", text)
        self.assertIn("Tests not performed", text)

    def test_boundaries_do_not_claim_an_entirely_proprietary_image(self) -> None:
        text = BOUNDARIES.read_text(encoding="utf-8")
        self.assertIn(
            "proprietary operating-system product built using separately",
            text,
        )
        prohibited_claim = "Winnux contains no open-source software"
        self.assertIn(f"Do not state that {prohibited_claim}", text)

    def test_release_bundle_fails_closed_on_unknown_components(self) -> None:
        adr_text = ADR.read_text(encoding="utf-8")
        boundary_text = BOUNDARIES.read_text(encoding="utf-8")
        template_text = NOTICES_TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("Missing, unknown, contradictory, or unreviewed data fails", adr_text)
        self.assertIn("Never distribute a release candidate with an unknown", boundary_text)
        self.assertIn("An entry remains `blocked`", template_text)

    def test_source_plan_requires_exact_source_and_secret_review(self) -> None:
        text = SOURCE_PLAN.read_text(encoding="utf-8")
        self.assertIn("exact release candidate", text)
        self.assertIn("source RPM", text)
        self.assertIn("no source archive contains secrets", text)


if __name__ == "__main__":
    unittest.main()
