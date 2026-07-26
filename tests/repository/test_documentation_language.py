#!/usr/bin/env python3
from __future__ import annotations

import re
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
IGNORED_DIRECTORIES = {".git", "build"}
SWEDISH_PROSE = re.compile(
    r"[åäöÅÄÖ]|\b(?:och|eller|inte|detta|denna|ingen|utan|från|för|är|"
    r"ska|samt|bygg|verifierad|användare|säkerhet)\b",
    re.IGNORECASE,
)
SERIALIZED_LINE_NUMBER = re.compile(r"^\d+\|")


def documentation_files() -> tuple[Path, ...]:
    return tuple(
        sorted(
            path
            for path in REPOSITORY_ROOT.rglob("*.md")
            if not any(
                part in IGNORED_DIRECTORIES
                for part in path.relative_to(REPOSITORY_ROOT).parts
            )
        )
    )


class DocumentationLanguageTest(unittest.TestCase):
    def test_repository_documentation_is_english(self) -> None:
        violations: list[str] = []
        for path in documentation_files():
            relative_path = path.relative_to(REPOSITORY_ROOT)
            for line_number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), start=1
            ):
                if SERIALIZED_LINE_NUMBER.match(line):
                    violations.append(
                        f"{relative_path}:{line_number}: serialized line-number prefix"
                    )
                match = SWEDISH_PROSE.search(line)
                if match:
                    violations.append(
                        f"{relative_path}:{line_number}: Swedish prose marker "
                        f"{match.group(0)!r}"
                    )

        self.assertEqual(violations, [], "\n" + "\n".join(violations))


if __name__ == "__main__":
    unittest.main()
