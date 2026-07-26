#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import struct
import unittest
import zlib
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
TRANSPARENT_ASSET_ROOT = REPOSITORY_ROOT / "assets/brand/transparent"
ASSET_INVENTORY = REPOSITORY_ROOT / "docs/brand/ASSET-INVENTORY.md"
ROOT_README = REPOSITORY_ROOT / "README.md"
ROOT_CMAKE = REPOSITORY_ROOT / "CMakeLists.txt"

EXPECTED_PNG_DIMENSIONS = {
    "boot/winnux-boot-logo-light-transparent-1920x1080.png": (1920, 1080),
    "boot/winnux-boot-logo-light-transparent.png": (1301, 454),
    "boot/winnux-boot-logo-transparent-1920x1080.png": (1920, 1080),
    "boot/winnux-boot-logo-transparent.png": (1301, 454),
    "icons/winnux-os-app-icon-transparent-1024.png": (1024, 1024),
    "icons/winnux-os-app-icon-transparent-128x128.png": (128, 128),
    "icons/winnux-os-app-icon-transparent-256x256.png": (256, 256),
    "icons/winnux-os-app-icon-transparent-512x512.png": (512, 512),
    "icons/winnux-os-app-icon-transparent-64x64.png": (64, 64),
    "logo/winnux-logo-primary-light-transparent.png": (1301, 454),
    "logo/winnux-logo-primary-transparent.png": (1301, 454),
    "logo/winnux-logo-stacked-light-transparent.png": (810, 724),
    "logo/winnux-logo-stacked-transparent.png": (810, 724),
    "logo/winnux-symbol-transparent-1024.png": (1024, 1024),
    "web/winnux-favicon-transparent-16x16.png": (16, 16),
    "web/winnux-favicon-transparent-180x180.png": (180, 180),
    "web/winnux-favicon-transparent-192x192.png": (192, 192),
    "web/winnux-favicon-transparent-256x256.png": (256, 256),
    "web/winnux-favicon-transparent-32x32.png": (32, 32),
    "web/winnux-favicon-transparent-48x48.png": (48, 48),
    "web/winnux-favicon-transparent-512x512.png": (512, 512),
    "web/winnux-favicon-transparent-64x64.png": (64, 64),
}
EXPECTED_ICO = "web/favicon-transparent.ico"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_metadata(path: Path) -> tuple[int, int, int, tuple[int, int, int, int]]:
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a PNG")

    width, height, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    if bit_depth != 8 or color_type != 6:
        raise ValueError(f"{path} must use 8-bit RGBA")

    offset = 8
    compressed = bytearray()
    while offset < len(data):
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        chunk_type = data[offset + 4 : offset + 8]
        chunk_data = data[offset + 8 : offset + 8 + length]
        if chunk_type == b"IDAT":
            compressed.extend(chunk_data)
        offset += 12 + length

    raw = zlib.decompress(compressed)
    first_pixel = (raw[1], raw[2], raw[3], raw[4])
    return width, height, color_type, first_pixel


class TransparentBrandAssetTest(unittest.TestCase):
    def test_brand_contract_is_registered_with_ctest(self) -> None:
        self.assertIn(
            "winnux-repository.transparent-brand-assets",
            ROOT_CMAKE.read_text(encoding="utf-8"),
        )

    def test_inventory_records_new_assets_and_boot_limit(self) -> None:
        inventory = ASSET_INVENTORY.read_text(encoding="utf-8")
        violations: list[str] = []
        for relative_path in sorted(EXPECTED_PNG_DIMENSIONS) + [EXPECTED_ICO]:
            asset_path = TRANSPARENT_ASSET_ROOT / relative_path
            digest = hashlib.sha256(asset_path.read_bytes()).hexdigest()
            if relative_path not in inventory:
                violations.append(f"missing inventory path: {relative_path}")
            if digest not in inventory:
                violations.append(f"missing inventory digest: {relative_path}")
        if "does not prove that any Winnux image boots" not in inventory:
            violations.append("missing boot-evidence limitation")
        self.assertEqual(violations, [], "\n" + "\n".join(violations))

    def test_root_readme_uses_transparent_primary_logo(self) -> None:
        self.assertIn(
            "assets/brand/transparent/logo/winnux-logo-primary-transparent.png",
            ROOT_README.read_text(encoding="utf-8"),
        )

    def test_transparent_asset_set_is_complete(self) -> None:
        actual = {
            str(path.relative_to(TRANSPARENT_ASSET_ROOT))
            for path in TRANSPARENT_ASSET_ROOT.rglob("*")
            if path.is_file()
        }
        expected = set(EXPECTED_PNG_DIMENSIONS) | {EXPECTED_ICO}
        self.assertEqual(actual, expected)

    def test_png_assets_have_expected_dimensions_and_transparent_corner(self) -> None:
        self.assertTrue(
            TRANSPARENT_ASSET_ROOT.is_dir(),
            f"missing transparent asset directory: {TRANSPARENT_ASSET_ROOT}",
        )
        for relative_path, expected_dimensions in EXPECTED_PNG_DIMENSIONS.items():
            with self.subTest(asset=relative_path):
                width, height, color_type, first_pixel = png_metadata(
                    TRANSPARENT_ASSET_ROOT / relative_path
                )
                self.assertEqual((width, height), expected_dimensions)
                self.assertEqual(color_type, 6)
                self.assertEqual(first_pixel[3], 0)


if __name__ == "__main__":
    unittest.main()
