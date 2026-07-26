#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CONTAINERFILE = REPOSITORY_ROOT / "images/base/Containerfile"
RELEASE_FILE = REPOSITORY_ROOT / "images/base/files/usr/lib/winnux-release"
ADR_FILE = REPOSITORY_ROOT / "docs/adr/0002-system-image-base.md"
IMAGE_README = REPOSITORY_ROOT / "images/base/README.md"
TEST_EVIDENCE = REPOSITORY_ROOT / "docs/testing/phase-3-image-foundation.md"
BUILD_SCRIPT = REPOSITORY_ROOT / "scripts/build-base-image.sh"
VERIFY_SCRIPT = REPOSITORY_ROOT / "tests/image/verify_built_image.py"
COMPARE_SCRIPT = REPOSITORY_ROOT / "tests/image/compare_built_images.py"
REPRODUCIBILITY_SCRIPT = REPOSITORY_ROOT / "scripts/check-image-reproducibility.sh"
EXPECTED_BASE = (
    "quay.io/fedora/fedora-bootc@"
    "sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820"
)


class ImageDefinitionTest(unittest.TestCase):
    def test_base_image_is_digest_pinned(self) -> None:
        content = CONTAINERFILE.read_text(encoding="utf-8")
        self.assertRegex(content, rf"(?m)^FROM {re.escape(EXPECTED_BASE)}$")
        self.assertNotRegex(content, r"(?m)^FROM .*:(?:latest|44)$")

    def test_definition_avoids_mutating_update_and_runtime_service_start(self) -> None:
        content = CONTAINERFILE.read_text(encoding="utf-8")
        forbidden = (
            r"\bdnf(?:5)?\s+(?:-y\s+)?(?:update|upgrade)\b",
            r"\bsystemctl\s+start\b",
            r"\bbootc\s+install\b",
        )
        for pattern in forbidden:
            with self.subTest(pattern=pattern):
                self.assertNotRegex(content, pattern)

    def test_release_manifest_is_explicit_developer_preview(self) -> None:
        entries = {}
        for line in RELEASE_FILE.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                key, value = line.split("=", 1)
                entries[key] = value.strip('"')
        self.assertEqual(entries["WINNUX_RELEASE"], "0.1")
        self.assertEqual(entries["WINNUX_RELEASE_CLASS"], "developer-preview")
        self.assertEqual(entries["WINNUX_BASE_ID"], "fedora")
        self.assertEqual(entries["WINNUX_BASE_VERSION_ID"], "44")
        self.assertEqual(entries["WINNUX_TARGET"], "x86_64-uefi-qemu")

    def test_adr_is_proposed_not_falsely_accepted(self) -> None:
        content = ADR_FILE.read_text(encoding="utf-8")
        self.assertIn("- **Status:** Proposed", content)
        self.assertIn(EXPECTED_BASE, content)
        self.assertIn("no QEMU boot", content)

    def test_phase_three_documentation_is_english(self) -> None:
        content = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (ADR_FILE, IMAGE_README, TEST_EVIDENCE)
        )
        swedish_prose = re.compile(
            r"[åäöÅÄÖ]|\b(?:och|eller|inte|detta|denna|ingen|utan|från|för|är|"
            r"ska|samt|bygg|verifierad|användare|säkerhet)\b",
            re.IGNORECASE,
        )
        self.assertNotRegex(content, swedish_prose)

    def test_build_uses_deterministic_timestamps(self) -> None:
        content = BUILD_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("--source-date-epoch 0", content)
        self.assertIn("--rewrite-timestamp", content)

    def test_build_explicitly_targets_linux_amd64(self) -> None:
        content = BUILD_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("--platform linux/amd64", content)

    def test_definition_has_standard_oci_base_provenance(self) -> None:
        content = CONTAINERFILE.read_text(encoding="utf-8")
        self.assertIn(
            'org.opencontainers.image.base.name="quay.io/fedora/fedora-bootc"', content
        )
        self.assertIn(
            'org.opencontainers.image.base.digest="'
            'sha256:2162e41f1678b7ed289135354be661c3ef96712fcf6ff82a6e41682888dd6c7c"',
            content,
        )

    def test_release_parser_rejects_malformed_non_comment_lines(self) -> None:
        specification = importlib.util.spec_from_file_location(
            "verify_built_image", VERIFY_SCRIPT
        )
        if specification is None or specification.loader is None:
            self.fail("could not load runtime verifier module")
        verifier = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(verifier)

        with self.assertRaisesRegex(verifier.VerificationError, "malformed metadata line"):
            verifier.parse_key_values('WINNUX_RELEASE="0.1"\nMALFORMED_LINE\n')

    def test_release_parser_rejects_unescaped_internal_quote(self) -> None:
        specification = importlib.util.spec_from_file_location(
            "verify_built_image_quotes", VERIFY_SCRIPT
        )
        if specification is None or specification.loader is None:
            self.fail("could not load runtime verifier module")
        verifier = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(verifier)

        with self.assertRaisesRegex(verifier.VerificationError, "malformed metadata line"):
            verifier.parse_key_values('GOOD="va"lue"\n')

    def test_runtime_verifier_fails_closed_with_optimized_python(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            fake_podman = Path(temporary_directory) / "podman"
            fake_podman.write_text(
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:3] == ['image', 'inspect']:\n"
                "    print(json.dumps([{'Architecture': 'arm64', 'Config': {'Labels': {}}}]))\n"
                "else:\n"
                "    print('')\n",
                encoding="utf-8",
            )
            fake_podman.chmod(fake_podman.stat().st_mode | stat.S_IXUSR)
            environment = os.environ.copy()
            environment["PATH"] = temporary_directory + os.pathsep + environment["PATH"]
            result = subprocess.run(
                (sys.executable, "-O", str(VERIFY_SCRIPT), "invalid-image"),
                text=True,
                capture_output=True,
                env=environment,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("IMAGE_VERIFY_FAIL", result.stderr)

    def test_image_comparison_rejects_identical_references(self) -> None:
        environment = os.environ.copy()
        environment["PATH"] = ""
        result = subprocess.run(
            (sys.executable, str(COMPARE_SCRIPT), "same-image", "same-image"),
            text=True,
            capture_output=True,
            env=environment,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("references must differ", result.stderr)

    def test_reproducibility_script_rejects_identical_references_before_build(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory)
            scripts_directory = temporary_root / "scripts"
            tests_directory = temporary_root / "tests/image"
            scripts_directory.mkdir(parents=True)
            tests_directory.mkdir(parents=True)
            copied_script = scripts_directory / REPRODUCIBILITY_SCRIPT.name
            copied_script.write_text(
                REPRODUCIBILITY_SCRIPT.read_text(encoding="utf-8"), encoding="utf-8"
            )
            fake_builder = scripts_directory / "build-base-image.sh"
            fake_builder.write_text(
                "#!/usr/bin/env bash\nprintf 'called\\n' >> build-called\n",
                encoding="utf-8",
            )
            fake_comparison = tests_directory / "compare_built_images.py"
            fake_comparison.write_text("raise SystemExit(0)\n", encoding="utf-8")
            for executable in (copied_script, fake_builder):
                executable.chmod(executable.stat().st_mode | stat.S_IXUSR)

            result = subprocess.run(
                (str(copied_script), "same-image", "same-image"),
                text=True,
                capture_output=True,
                check=False,
            )
            builder_was_called = (temporary_root / "build-called").exists()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("references must differ", result.stderr)
        self.assertFalse(builder_was_called)


if __name__ == "__main__":
    unittest.main()
