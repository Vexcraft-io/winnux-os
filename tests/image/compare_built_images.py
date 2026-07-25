#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def inspect(image: str) -> dict[str, Any]:
    try:
        output = subprocess.run(
            ("podman", "image", "inspect", image),
            check=True,
            text=True,
            capture_output=True,
            timeout=120,
        ).stdout
    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or "no command output").strip()
        raise RuntimeError(f"podman inspect failed for {image}: {details}") from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"podman inspect timed out for {image}") from error
    return parse_inspection(output, image)


def parse_inspection(output: str, source: str) -> dict[str, Any]:
    inspections = json.loads(output)
    if not isinstance(inspections, list) or len(inspections) != 1:
        raise RuntimeError(f"inspection source must contain exactly one image: {source}")
    inspection = inspections[0]
    if not isinstance(inspection, dict):
        raise RuntimeError(f"inspection image entry is not an object: {source}")
    return inspection


def inspect_file(path: str) -> dict[str, Any]:
    return parse_inspection(Path(path).read_text(encoding="utf-8"), path)


def main() -> int:
    if len(sys.argv) == 4 and sys.argv[1] == "--inspect-files":
        first = inspect_file(sys.argv[2])
        second = inspect_file(sys.argv[3])
    elif len(sys.argv) == 3:
        if sys.argv[1] == sys.argv[2]:
            raise RuntimeError("image references must differ")
        first = inspect(sys.argv[1])
        second = inspect(sys.argv[2])
    else:
        raise RuntimeError(
            "usage: compare_built_images.py IMAGE_A IMAGE_B | "
            "--inspect-files INSPECTION_A INSPECTION_B"
        )

    comparisons = {
        "image_id": first.get("Id") == second.get("Id") and first.get("Id") is not None,
        "rootfs_layers": first.get("RootFS", {}).get("Layers")
        == second.get("RootFS", {}).get("Layers")
        and first.get("RootFS", {}).get("Layers") is not None,
        "created": first.get("Created") == second.get("Created")
        and first.get("Created") is not None,
    }
    failed = [name for name, matches in comparisons.items() if not matches]
    if failed:
        raise SystemExit("IMAGE_REPRODUCIBILITY_FAIL differing=" + ",".join(failed))

    print(
        "IMAGE_REPRODUCIBILITY_PASS "
        f"image_id={first['Id']} rootfs_layers=identical created=identical"
    )
    return 0


if __name__ == "__main__":
    try:
        exit_status = main()
    except Exception as error:
        print(f"IMAGE_REPRODUCIBILITY_FAIL {type(error).__name__}: {error}", file=sys.stderr)
        exit_status = 1
    raise SystemExit(exit_status)
