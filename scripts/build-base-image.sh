#!/usr/bin/env bash
set -euo pipefail

repository_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
image_reference=${1:-localhost/winnux-base:0.1-dev}

cd "$repository_root"
python3 tests/image/test_image_definition.py

build_arguments=(
    --pull=never
    --platform linux/amd64
    --source-date-epoch 0
    --rewrite-timestamp
    --tag "$image_reference"
    --file images/base/Containerfile
)

if [[ ${WINNUX_NO_CACHE:-0} == 1 ]]; then
    build_arguments+=(--no-cache)
fi

podman build "${build_arguments[@]}" .
python3 tests/image/verify_built_image.py "$image_reference"
