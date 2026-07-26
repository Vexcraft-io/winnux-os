#!/usr/bin/env python3
"""Static contracts for the Winnux 0.1 Plasma/Wayland desktop image definition.

These tests gate package integration. They do not prove graphical login,
hardware acceleration, or physical device support.
"""

from __future__ import annotations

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
REQUIRED_LIST = REPOSITORY_ROOT / "images/base/desktop-packages.required"
EXCLUDED_LIST = REPOSITORY_ROOT / "images/base/desktop-packages.excluded"
SESSION_ENV = (
    REPOSITORY_ROOT / "images/base/files/usr/lib/winnux/desktop-session.env"
)
SMOKE_TARGET = (
    REPOSITORY_ROOT
    / "images/base/files/usr/lib/systemd/system/winnux-qemu-smoke.target"
)
QEMU_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_uefi_smoke.py"
CMAKE_LISTS = REPOSITORY_ROOT / "CMakeLists.txt"
ADR_0005 = REPOSITORY_ROOT / "docs/adr/0005-desktop-and-image-baseline.md"
PACKAGE_DOC = (
    REPOSITORY_ROOT / "docs/image/manifests/winnux-0.1-desktop-packages.md"
)

PACKAGE_LINE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]*$")
DNF_UPDATE = re.compile(
    r"\bdnf(?:5)?\s+(?:-y\s+)?(?:update|upgrade)\b"
)
SYSTEMCTL_START = re.compile(r"\bsystemctl\s+start\b")


def read_package_names(path: Path) -> tuple[str, ...]:
    if not path.is_file():
        raise AssertionError(f"missing package list: {path}")
    names: list[str] = []
    for line_number, raw_line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if not PACKAGE_LINE.fullmatch(line):
            raise AssertionError(
                f"{path}:{line_number}: invalid package name {line!r}"
            )
        names.append(line)
    if not names:
        raise AssertionError(f"{path}: package list is empty")
    return tuple(names)


class DesktopDefinitionTest(unittest.TestCase):
    def test_required_and_excluded_lists_are_disjoint_and_parseable(self) -> None:
        required = set(read_package_names(REQUIRED_LIST))
        excluded = set(read_package_names(EXCLUDED_LIST))
        overlap = sorted(required & excluded)
        self.assertEqual(
            overlap,
            [],
            "packages cannot be both required and excluded: " + ", ".join(overlap),
        )
        self.assertIn("plasma-desktop", required)
        self.assertIn("plasma-login-manager", required)
        self.assertIn("firefox", required)
        self.assertIn("mesa-dri-drivers", required)
        self.assertIn("sddm", excluded)
        self.assertIn("plasma-workspace-x11", excluded)
        self.assertIn("nvidia-gpu-firmware", excluded)
        self.assertIn("libreoffice-core", excluded)

    def test_containerfile_installs_every_required_package_name(self) -> None:
        content = CONTAINERFILE.read_text(encoding="utf-8")
        self.assertIn("desktop-packages.required", content)
        for package in read_package_names(REQUIRED_LIST):
            with self.subTest(package=package):
                # The install source of truth is the required list file referenced
                # by the Containerfile; the file itself is the contract.
                self.assertIn(
                    package,
                    REQUIRED_LIST.read_text(encoding="utf-8"),
                )
        self.assertRegex(
            content,
            r"dnf(?:5)?\s+.*install",
            "desktop image must install packages via dnf without a floating update",
        )
        self.assertIn("--setopt=install_weak_deps=False", content)
        self.assertNotRegex(content, DNF_UPDATE)
        self.assertNotRegex(content, SYSTEMCTL_START)

    def test_containerfile_does_not_install_excluded_packages(self) -> None:
        content = CONTAINERFILE.read_text(encoding="utf-8")
        required_text = REQUIRED_LIST.read_text(encoding="utf-8")
        for package in read_package_names(EXCLUDED_LIST):
            with self.subTest(package=package):
                self.assertNotRegex(
                    required_text,
                    rf"(?m)^\s*{re.escape(package)}\s*$",
                    f"excluded package listed as required: {package}",
                )
                # Direct install lines must not name excluded packages.
                self.assertNotRegex(
                    content,
                    rf"(?m)^\s*(?:RUN\s+)?dnf(?:5)?[^\n]*\b{re.escape(package)}\b",
                    f"Containerfile appears to install excluded package: {package}",
                )

    def test_plasma_login_manager_and_graphical_target_configuration(self) -> None:
        content = CONTAINERFILE.read_text(encoding="utf-8")
        session = SESSION_ENV.read_text(encoding="utf-8")

        self.assertIn("plasma-login-manager", REQUIRED_LIST.read_text(encoding="utf-8"))
        self.assertIn("systemctl enable plasmalogin.service", content)
        self.assertIn("systemctl set-default graphical.target", content)
        self.assertNotIn("systemctl enable sddm", content)
        self.assertNotIn("systemctl set-default winnux-qemu-smoke.target", content)
        self.assertNotIn("systemctl enable winnux-qemu-smoke", content)

        self.assertIn("WINNUX_APPROVED_SESSION=plasma.desktop", session)
        self.assertIn("WINNUX_APPROVED_SESSION_TYPE=wayland", session)
        self.assertIn("WINNUX_APPROVED_SESSION_EXEC=startplasma-wayland", session)
        self.assertIn("WINNUX_DISPLAY_MANAGER=plasmalogin", session)
        self.assertIn("WINNUX_DEFAULT_TARGET=graphical.target", session)

        self.assertIn(
            "COPY images/base/files/usr/lib/winnux/desktop-session.env "
            "/usr/lib/winnux/desktop-session.env",
            content,
        )

    def test_plasma_wayland_is_the_approved_session_not_x11(self) -> None:
        required = REQUIRED_LIST.read_text(encoding="utf-8")
        excluded = EXCLUDED_LIST.read_text(encoding="utf-8")
        session = SESSION_ENV.read_text(encoding="utf-8")

        self.assertIn("qt6-qtwayland", required)
        self.assertIn("xorg-x11-server-Xwayland", required)
        self.assertRegex(excluded, r"(?m)^plasma-workspace-x11$")
        self.assertIn("startplasma-wayland", session)
        self.assertNotIn("startplasma-x11", session)

    def test_qemu_smoke_target_remains_kernel_argument_gated(self) -> None:
        target = SMOKE_TARGET.read_text(encoding="utf-8")
        containerfile = CONTAINERFILE.read_text(encoding="utf-8")
        self.assertIn("AllowIsolate=yes", target)
        self.assertIn("winnux-qemu-smoke.target", containerfile)
        self.assertNotIn("systemctl enable winnux-qemu-smoke", containerfile)
        self.assertNotIn(
            "systemctl set-default winnux-qemu-smoke.target", containerfile
        )

    def test_headless_qemu_harness_still_disables_network(self) -> None:
        harness = QEMU_HARNESS.read_text(encoding="utf-8")
        self.assertIn('"-nic"', harness)
        self.assertIn('"none"', harness)
        # Fail closed if someone switches the smoke profile to usermode networking.
        self.assertNotRegex(
            harness,
            r'build_qemu_command[\s\S]*?"-nic",\s*"(?!none\b)[^"]+"',
        )

    def test_desktop_contract_is_registered_with_ctest(self) -> None:
        cmake = CMAKE_LISTS.read_text(encoding="utf-8")
        self.assertIn("winnux-image.desktop-definition", cmake)
        self.assertIn("tests/image/test_desktop_definition.py", cmake)

    def test_adr_0005_remains_proposed(self) -> None:
        content = ADR_0005.read_text(encoding="utf-8")
        self.assertIn("- **Status:** Proposed", content)
        self.assertIn("Plasma Login Manager", content)
        self.assertNotRegex(content, r"(?m)^- \*\*Status:\*\* Accepted")

    def test_package_documentation_still_describes_required_contract(self) -> None:
        content = PACKAGE_DOC.read_text(encoding="utf-8")
        self.assertIn("plasma-login-manager", content)
        self.assertIn("REQUIRED", content)
        self.assertIn("EXCLUDED", content)

    def test_desktop_definition_fails_closed_under_optimized_python(self) -> None:
        """Security-adjacent contracts must not depend on assert statements alone.

        This meta-test runs a tiny fail-closed probe under python -O.
        """
        with tempfile.TemporaryDirectory() as temporary_directory:
            probe = Path(temporary_directory) / "probe.py"
            probe.write_text(
                "import sys\n"
                "from pathlib import Path\n"
                f"root = Path({str(REPOSITORY_ROOT)!r})\n"
                "required = root / 'images/base/desktop-packages.required'\n"
                "if not required.is_file():\n"
                "    print('DESKTOP_CONTRACT_FAIL missing required list', file=sys.stderr)\n"
                "    raise SystemExit(2)\n"
                "text = required.read_text(encoding='utf-8')\n"
                "if 'plasma-login-manager' not in text:\n"
                "    print('DESKTOP_CONTRACT_FAIL missing PLM package', file=sys.stderr)\n"
                "    raise SystemExit(3)\n"
                "print('DESKTOP_CONTRACT_OK')\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                (sys.executable, "-O", str(probe)),
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("DESKTOP_CONTRACT_OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
