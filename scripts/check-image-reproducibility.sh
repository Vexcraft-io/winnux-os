#!/usr/bin/env bash
set -euo pipefail

repository_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
first_image=${1:-localhost/winnux-base:repro-a}
second_image=${2:-localhost/winnux-base:repro-b}

if [[ "$first_image" == "$second_image" ]]; then
    printf 'IMAGE_REPRODUCIBILITY_FAIL image references must differ\n' >&2
    exit 2
fi

cd "$repository_root"
inspection_directory=$(mktemp -d)
trap 'rm -rf -- "$inspection_directory"' EXIT

WINNUX_NO_CACHE=1 scripts/build-base-image.sh "$first_image"
podman image inspect "$first_image" > "$inspection_directory/first.json"
WINNUX_NO_CACHE=1 scripts/build-base-image.sh "$second_image"
podman image inspect "$second_image" > "$inspection_directory/second.json"
python3 tests/image/compare_built_images.py \
    --inspect-files \
    "$inspection_directory/first.json" \
    "$inspection_directory/second.json"
