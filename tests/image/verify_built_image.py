#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys

EXPECTED_RELEASE = {
    "WINNUX_RELEASE": "0.1",
    "WINNUX_RELEASE_CLASS": "developer-preview",
    "WINNUX_BASE_ID": "fedora",
    "WINNUX_BASE_VERSION_ID": "44",
    "WINNUX_TARGET": "x86_64-uefi-qemu",
}
EXPECTED_BASE_INDEX_DIGEST = (
    "sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820"
)
EXPECTED_BASE_MANIFEST_DIGEST = (
    "sha256:2162e41f1678b7ed289135354be661c3ef96712fcf6ff82a6e41682888dd6c7c"
)
EXPECTED_DESCRIPTION = (
    "Winnux 0.1 Developer Preview bootc image with Plasma/Wayland desktop packages; "
    "graphical login and hardware support are not verified by the image definition alone"
)
QUOTED_VALUE_PATTERN = re.compile(r'"(?:[^"\\]|\\["\\$`])*"')
UNQUOTED_VALUE_PATTERN = re.compile(r"[A-Za-z0-9._+:/-]*")


class VerificationError(RuntimeError):
    pass


def run(*arguments: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            arguments,
            check=True,
            text=True,
            capture_output=True,
            timeout=120,
        )
    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or "no command output").strip()
        raise VerificationError(
            f"command failed ({error.returncode}): {' '.join(arguments)}: {details}"
        ) from error
    except subprocess.TimeoutExpired as error:
        raise VerificationError(f"command timed out: {' '.join(arguments)}") from error


def require(condition: bool, diagnostic: str) -> None:
    if not condition:
        raise VerificationError(diagnostic)


def parse_key_values(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped_line = line.strip()
        if not stripped_line or stripped_line.startswith("#"):
            continue
        require("=" in line, f"malformed metadata line {line_number}: missing '='")
        key, value = line.split("=", 1)
        require(
            re.fullmatch(r"[A-Z][A-Z0-9_]*", key) is not None,
            f"malformed metadata line {line_number}: invalid key",
        )
        require(key not in values, f"duplicate metadata key: {key}")
        if value.startswith('"'):
            require(
                QUOTED_VALUE_PATTERN.fullmatch(value) is not None,
                f"malformed metadata line {line_number}: invalid quoted value",
            )
            parsed_value = re.sub(r'\\(["\\$`])', r"\1", value[1:-1])
        else:
            require(
                UNQUOTED_VALUE_PATTERN.fullmatch(value) is not None,
                f"malformed metadata line {line_number}: invalid unquoted value",
            )
            parsed_value = value
        values[key] = parsed_value
    return values


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_built_image.py IMAGE_REFERENCE")

    image = sys.argv[1]
    inspections = json.loads(run("podman", "image", "inspect", image).stdout)
    require(
        isinstance(inspections, list) and len(inspections) == 1,
        "podman inspect did not return exactly one image",
    )
    inspection = inspections[0]
    require(isinstance(inspection, dict), "podman inspect image entry is not an object")
    labels = inspection.get("Labels") or inspection.get("Config", {}).get("Labels", {})
    require(isinstance(labels, dict), "image labels are missing or malformed")
    require(inspection.get("Architecture") == "amd64", "image architecture is not amd64")
    require(labels.get("containers.bootc") == "1", "containers.bootc label is not 1")
    require(labels.get("ostree.bootable") == "true", "ostree.bootable label is not true")
    require(
        labels.get("org.opencontainers.image.title") == "Winnux Developer Preview",
        "OCI title label is invalid",
    )
    require(labels.get("org.opencontainers.image.version") == "0.1", "OCI version is invalid")
    require(
        labels.get("org.opencontainers.image.description") == EXPECTED_DESCRIPTION,
        "OCI description is invalid",
    )
    require(
        labels.get("org.opencontainers.image.base.name")
        == "quay.io/fedora/fedora-bootc",
        "OCI base name is invalid",
    )
    require(
        labels.get("org.opencontainers.image.base.digest") == EXPECTED_BASE_MANIFEST_DIGEST,
        "OCI base digest is invalid",
    )
    require(
        labels.get("org.winnux.release-class") == "developer-preview",
        "Winnux release class label is invalid",
    )
    require(
        labels.get("org.winnux.base.digest") == EXPECTED_BASE_INDEX_DIGEST,
        "Winnux base digest label is invalid",
    )
    require(
        labels.get("org.winnux.desktop-session") == "plasma-wayland",
        "Winnux desktop session label is invalid",
    )
    require(
        labels.get("org.winnux.display-manager") == "plasmalogin",
        "Winnux display manager label is invalid",
    )

    release = parse_key_values(
        run("podman", "run", "--rm", image, "cat", "/usr/lib/winnux-release").stdout
    )
    require(release == EXPECTED_RELEASE, f"Winnux release metadata is invalid: {release!r}")

    os_release = parse_key_values(
        run("podman", "run", "--rm", image, "cat", "/usr/lib/os-release").stdout
    )
    require(os_release.get("ID") == "fedora", "base operating system ID is not fedora")
    require(os_release.get("VERSION_ID") == "44", "base operating system version is not 44")

    session = parse_key_values(
        run(
            "podman",
            "run",
            "--rm",
            image,
            "cat",
            "/usr/lib/winnux/desktop-session.env",
        ).stdout
    )
    require(
        session.get("WINNUX_APPROVED_SESSION") == "plasma.desktop",
        "approved session is not plasma.desktop",
    )
    require(
        session.get("WINNUX_APPROVED_SESSION_TYPE") == "wayland",
        "approved session type is not wayland",
    )
    require(
        session.get("WINNUX_DISPLAY_MANAGER") == "plasmalogin",
        "display manager metadata is not plasmalogin",
    )
    require(
        session.get("WINNUX_DEFAULT_TARGET") == "graphical.target",
        "default target metadata is not graphical.target",
    )

    default_target = run(
        "podman",
        "run",
        "--rm",
        image,
        "readlink",
        "-f",
        "/etc/systemd/system/default.target",
    ).stdout.strip()
    require(
        default_target.endswith("/graphical.target"),
        f"default target is not graphical.target: {default_target}",
    )

    for package in (
        "plasma-desktop",
        "plasma-login-manager",
        "firefox",
        "mesa-dri-drivers",
    ):
        run("podman", "run", "--rm", image, "rpm", "-q", package)

    run("podman", "run", "--rm", image, "test", "-x", "/usr/bin/winnux-welcome")
    run(
        "podman",
        "run",
        "--rm",
        image,
        "test",
        "-f",
        "/usr/share/applications/org.winnux.welcome.desktop",
    )
    run("podman", "run", "--rm", image, "id", "winnux")
    run(
        "podman",
        "run",
        "--rm",
        image,
        "test",
        "-f",
        "/etc/plasmalogin.conf.d/10-winnux-developer-preview.conf",
    )
    run(
        "podman",
        "run",
        "--rm",
        image,
        "test",
        "-f",
        "/usr/share/plasma/layout-templates/org.winnux.desktop.defaultPanel/contents/layout.js",
    )

    for package in ("sddm", "plasma-workspace-x11", "nvidia-gpu-firmware"):
        try:
            run("podman", "run", "--rm", image, "rpm", "-q", package)
        except VerificationError:
            continue
        raise VerificationError(f"excluded package is installed: {package}")

    lint = run("podman", "run", "--rm", image, "bootc", "container", "lint")
    require(
        "Checks passed:" in lint.stdout,
        "bootc lint did not report passed checks: " + (lint.stdout + lint.stderr).strip(),
    )

    print(
        "IMAGE_VERIFY_PASS "
        f"image={image} arch=amd64 release=0.1 class=developer-preview "
        "base=fedora44 desktop=plasma-wayland display-manager=plasmalogin "
        "bootc_lint=pass"
    )
    return 0


if __name__ == "__main__":
    try:
        exit_status = main()
    except Exception as error:
        print(f"IMAGE_VERIFY_FAIL {type(error).__name__}: {error}", file=sys.stderr)
        exit_status = 1
    raise SystemExit(exit_status)
