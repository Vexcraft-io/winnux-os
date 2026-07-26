#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: test_translation_coverage.py COVERAGE_SCRIPT")

    coverage_script = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="winnux-fuzzy-test-") as directory:
        root = Path(directory)
        qml = root / "Main.qml"
        qml.write_text('text: KI18n.i18n("Close")\n', encoding="utf-8")
        po = root / "sv.po"
        po.write_text(
            'msgid ""\n'
            'msgstr ""\n'
            '"Content-Type: text/plain; charset=UTF-8\\n"\n'
            '"Language: sv\\n"\n\n'
            '#, fuzzy\n'
            'msgid "Close"\n'
            'msgstr "Stäng"\n',
            encoding="utf-8",
        )
        fuzzy_result = subprocess.run(
            [sys.executable, str(coverage_script), str(qml), str(po)],
            check=False,
            text=True,
            capture_output=True,
        )
        if fuzzy_result.returncode != 1:
            raise AssertionError(
                f"expected fuzzy rejection exit 1, got {fuzzy_result.returncode}"
            )
        if "Fuzzy entries remain:" not in fuzzy_result.stderr:
            raise AssertionError(f"missing fuzzy diagnostic: {fuzzy_result.stderr}")

        po.write_text(
            'msgid ""\n'
            'msgstr ""\n'
            '"Content-Type: text/plain; charset=UTF-8\\n"\n'
            '"Language: sv\\n"\n\n'
            'msgid "Close"\n'
            'msgstr "Stäng"\n',
            encoding="utf-8",
        )
        valid_result = subprocess.run(
            [sys.executable, str(coverage_script), str(qml), str(po)],
            check=False,
            text=True,
            capture_output=True,
        )
        if valid_result.returncode != 0:
            raise AssertionError(
                f"valid translation was rejected: {valid_result.stdout}{valid_result.stderr}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
