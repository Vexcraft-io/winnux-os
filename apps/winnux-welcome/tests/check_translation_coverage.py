#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


def run(*arguments: str, capture_output: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        arguments,
        check=True,
        text=True,
        capture_output=capture_output,
    )


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: check_translation_coverage.py QML_FILE PO_FILE")

    qml_file = Path(sys.argv[1]).resolve(strict=True)
    po_file = Path(sys.argv[2]).resolve(strict=True)

    with tempfile.TemporaryDirectory(prefix="winnux-i18n-") as directory:
        pot_file = Path(directory) / "winnux-welcome.pot"
        run(
            "xgettext",
            "--language=JavaScript",
            "--from-code=UTF-8",
            "--keyword=i18n:1",
            "--keyword=i18nc:1c,2",
            "--keyword=i18np:1,2",
            f"--output={pot_file}",
            str(qml_file),
        )
        fuzzy = run(
            "msgattrib",
            "--only-fuzzy",
            "--no-obsolete",
            str(po_file),
            capture_output=True,
        ).stdout
        fuzzy_entries = [
            block
            for block in fuzzy.strip().split("\n\n")
            if block and "Project-Id-Version:" not in block
        ]
        if fuzzy_entries:
            print("Fuzzy entries remain:", file=sys.stderr)
            print("\n\n".join(fuzzy_entries), file=sys.stderr)
            return 1
        run("msgcmp", str(po_file), str(pot_file))
        untranslated = run(
            "msgattrib",
            "--untranslated",
            "--no-obsolete",
            str(po_file),
            capture_output=True,
        ).stdout
        untranslated_entries = [
            block
            for block in untranslated.strip().split("\n\n")
            if block and "Project-Id-Version:" not in block
        ]
        if untranslated_entries:
            print("Untranslated entries remain:", file=sys.stderr)
            print("\n\n".join(untranslated_entries), file=sys.stderr)
            return 1
        run("msgfmt", "--check", "--check-format", "--output-file=/dev/null", str(po_file))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
