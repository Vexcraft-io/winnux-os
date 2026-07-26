#!/usr/bin/env python3
"""Static contracts for the tryable Developer Preview desktop image."""

from __future__ import annotations

import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CONTAINERFILE = REPOSITORY_ROOT / "images/base/Containerfile"
TRY_DOC = (
    REPOSITORY_ROOT / "images/base/files/usr/share/doc/winnux/DEVELOPER-PREVIEW-TRY.txt"
)
AUTOLOGIN = (
    REPOSITORY_ROOT
    / "images/base/files/etc/plasmalogin.conf.d/10-winnux-developer-preview.conf"
)
PANEL_LAYOUT = (
    REPOSITORY_ROOT
    / "images/base/files/usr/share/plasma/layout-templates/"
    / "org.winnux.desktop.defaultPanel/contents/layout.js"
)
LOOK_AND_FEEL = (
    REPOSITORY_ROOT
    / "images/base/files/usr/share/plasma/look-and-feel/org.winnux.desktop/metadata.json"
)
WELCOME_AUTOSTART = (
    REPOSITORY_ROOT / "images/base/files/etc/xdg/autostart/org.winnux.welcome.desktop"
)
TRY_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_desktop_try.py"
CMAKE_LISTS = REPOSITORY_ROOT / "CMakeLists.txt"


class TryableDesktopDefinitionTest(unittest.TestCase):
    def test_trial_account_and_autologin_are_explicit_developer_preview(self) -> None:
        containerfile = CONTAINERFILE.read_text(encoding="utf-8")
        autologin = AUTOLOGIN.read_text(encoding="utf-8")
        try_doc = TRY_DOC.read_text(encoding="utf-8")

        self.assertIn("useradd", containerfile)
        self.assertIn("winnux:winnux", containerfile)
        self.assertIn('org.winnux.try-account="winnux"', containerfile)
        self.assertIn("User=winnux", autologin)
        self.assertIn("Session=plasma.desktop", autologin)
        self.assertIn("Developer Preview", try_doc)
        self.assertIn("Username: winnux", try_doc)
        self.assertIn("Password: winnux", try_doc)
        self.assertIn("approved for installation on a real personal computer disk", try_doc)
        self.assertIn("is not production-ready", try_doc)

    def test_welcome_is_built_into_the_image(self) -> None:
        containerfile = CONTAINERFILE.read_text(encoding="utf-8")
        self.assertIn("AS welcome-builder", containerfile)
        self.assertIn("COPY --from=welcome-builder /welcome-root/", containerfile)
        self.assertIn("test -x /usr/bin/winnux-welcome", containerfile)
        self.assertTrue(WELCOME_AUTOSTART.is_file())
        self.assertIn("Exec=winnux-welcome", WELCOME_AUTOSTART.read_text(encoding="utf-8"))

    def test_classic_bottom_panel_layout_is_shipped(self) -> None:
        layout = PANEL_LAYOUT.read_text(encoding="utf-8")
        self.assertIn('panel.location = "bottom"', layout)
        self.assertIn("org.kde.plasma.kickoff", layout)
        self.assertIn("org.kde.plasma.icontasks", layout)
        self.assertIn("org.kde.plasma.systemtray", layout)
        self.assertIn("org.kde.plasma.digitalclock", layout)
        self.assertNotIn("org.kde.plasma.pager", layout)
        self.assertTrue(LOOK_AND_FEEL.is_file())

    def test_try_harness_defaults_to_localhost_vnc_and_no_network(self) -> None:
        harness = TRY_HARNESS.read_text(encoding="utf-8")
        self.assertIn('default="127.0.0.1:5901"', harness)
        self.assertIn('default="none"', harness)
        self.assertIn("user,model=virtio-net-pci", harness)
        self.assertIn('"-nic", "none"', harness)
        self.assertIn("127.0.0.1", harness)
        self.assertNotIn("0.0.0.0", harness)

    def test_tryable_contract_is_registered_with_ctest(self) -> None:
        cmake = CMAKE_LISTS.read_text(encoding="utf-8")
        self.assertIn("winnux-image.tryable-desktop-definition", cmake)
        self.assertIn("tests/image/test_tryable_desktop_definition.py", cmake)


if __name__ == "__main__":
    unittest.main()
