#!/usr/bin/env python3
from __future__ import annotations

import configparser
import os
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
REPOSITORY_ROOT = Path(__file__).resolve().parents[3]


class CaseSensitiveConfigParser(configparser.ConfigParser):
    def optionxform(self, optionstr: str) -> str:
        return optionstr


def png_dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as image:
        header = image.read(24)
    assert header[:8] == PNG_SIGNATURE, f"invalid PNG signature: {path}"
    assert header[12:16] == b"IHDR", f"missing PNG IHDR: {path}"
    return struct.unpack(">II", header[16:24])


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: check_install_tree.py BUILD_DIR PREFIX")

    build_directory = Path(sys.argv[1]).resolve(strict=True)
    prefix = Path(sys.argv[2]).resolve()
    if prefix.name != "install-root" or build_directory not in prefix.parents:
        raise SystemExit(f"refusing unsafe install prefix: {prefix}")
    if prefix.exists():
        shutil.rmtree(prefix)

    subprocess.run(
        ["cmake", "--install", str(build_directory), "--prefix", str(prefix)],
        check=True,
    )

    executable = prefix / "bin/winnux-welcome"
    assert executable.is_file(), f"missing executable: {executable}"
    assert executable.stat().st_mode & stat.S_IXUSR, f"not executable: {executable}"
    build_locale = build_directory / "apps/winnux-welcome/locale"
    assert str(build_locale).encode() not in executable.read_bytes(), (
        "installed executable embeds the build-tree locale path"
    )

    catalog = prefix / "share/locale/sv/LC_MESSAGES/winnux-welcome.mo"
    assert catalog.is_file() and catalog.stat().st_size > 0, f"missing catalog: {catalog}"

    desktop_file = prefix / "share/applications/org.winnux.welcome.desktop"
    parser = CaseSensitiveConfigParser(interpolation=None, strict=True)
    with desktop_file.open(encoding="utf-8") as stream:
        parser.read_file(stream)
    desktop = parser["Desktop Entry"]
    assert desktop["Exec"] == "winnux-welcome"
    assert desktop["Icon"] == "org.winnux.welcome"
    assert desktop["Name[sv]"] == "Välkommen till Winnux"

    for size in (64, 128, 256, 512):
        icon = prefix / f"share/icons/hicolor/{size}x{size}/apps/org.winnux.welcome.png"
        source_icon = (
            REPOSITORY_ROOT
            / "assets/brand/transparent/icons"
            / f"winnux-os-app-icon-transparent-{size}x{size}.png"
        )
        assert icon.is_file(), f"missing icon: {icon}"
        assert png_dimensions(icon) == (size, size), f"wrong icon dimensions: {icon}"
        assert icon.read_bytes() == source_icon.read_bytes(), (
            f"installed icon differs from canonical transparent asset: {icon}"
        )

    expected_files = {
        "bin/winnux-welcome",
        "share/applications/org.winnux.welcome.desktop",
        "share/locale/sv/LC_MESSAGES/winnux-welcome.mo",
        *{
            f"share/icons/hicolor/{size}x{size}/apps/org.winnux.welcome.png"
            for size in (64, 128, 256, 512)
        },
    }
    installed_files = {
        path.relative_to(prefix).as_posix()
        for path in prefix.rglob("*")
        if path.is_file() or path.is_symlink()
    }
    assert installed_files == expected_files, (
        f"unexpected install tree: expected={sorted(expected_files)} "
        f"actual={sorted(installed_files)}"
    )

    hidden_build_locale = build_locale.with_name("locale.install-test-hidden")
    if hidden_build_locale.exists():
        raise AssertionError(f"stale hidden locale path: {hidden_build_locale}")
    build_locale.rename(hidden_build_locale)
    try:
        with tempfile.TemporaryDirectory(prefix="winnux-installed-smoke-") as directory:
            isolated = Path(directory)
            environment = os.environ.copy()
            environment.update(
                {
                    "LANG": "sv_SE.UTF-8",
                    "LC_ALL": "sv_SE.UTF-8",
                    "QT_QPA_PLATFORM": "offscreen",
                    "XDG_CACHE_HOME": str(isolated / "cache"),
                    "XDG_CONFIG_HOME": str(isolated / "config"),
                    "XDG_DATA_HOME": str(isolated / "data"),
                    "XDG_DATA_DIRS": str(prefix / "share"),
                    "XDG_RUNTIME_DIR": str(isolated / "runtime"),
                }
            )
            (isolated / "runtime").mkdir(mode=0o700)
            result = subprocess.run(
                [str(executable), "--smoke-test"],
                check=True,
                env=environment,
                text=True,
                capture_output=True,
            )
            output = result.stdout + result.stderr
            assert "WINNUX_WELCOME_SMOKE_TRANSLATION=Välkommen till Winnux" in output, output
    finally:
        hidden_build_locale.rename(build_locale)

    print("INSTALL_TREE_PASS binary=1 desktop=1 catalog=sv transparent_icons=4 smoke=sv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
