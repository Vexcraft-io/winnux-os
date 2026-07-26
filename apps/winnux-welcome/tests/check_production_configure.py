#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: check_production_configure.py SOURCE_DIR BUILD_DIR")

    source_directory = Path(sys.argv[1]).resolve(strict=True)
    parent_build_directory = Path(sys.argv[2]).resolve(strict=True)
    build_directory = parent_build_directory / "production-no-tests"
    if build_directory.exists():
        shutil.rmtree(build_directory)

    subprocess.run(
        [
            "cmake",
            "-S",
            str(source_directory),
            "-B",
            str(build_directory),
            "-G",
            "Ninja",
            "-DBUILD_TESTING=OFF",
        ],
        check=True,
    )
    subprocess.run(
        ["cmake", "--build", str(build_directory), "--target", "winnux-welcome"],
        check=True,
    )
    cache = (build_directory / "CMakeCache.txt").read_text(encoding="utf-8")
    for test_only_entry in ("Python3_EXECUTABLE", "Qt6Test_DIR"):
        if test_only_entry in cache:
            raise AssertionError(
                f"BUILD_TESTING=OFF discovered test-only dependency: {test_only_entry}"
            )

    listing = subprocess.run(
        ["ctest", "--test-dir", str(build_directory), "--show-only=json-v1"],
        check=True,
        text=True,
        capture_output=True,
    ).stdout
    if json.loads(listing).get("tests"):
        raise AssertionError("BUILD_TESTING=OFF unexpectedly configured tests")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
