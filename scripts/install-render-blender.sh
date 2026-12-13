#!/usr/bin/env bash
set -euo pipefail
version=4.3.2
archive="blender-${version}-linux-x64.tar.xz"
base="https://download.blender.org/release/Blender4.3"
dir="${RUNNER_TEMP:-/tmp}/blender-install"
mkdir -p "$dir"
cd "$dir"
curl --fail --location --retry 4 --retry-all-errors --output "$archive" "$base/$archive"
curl --fail --location --retry 4 --retry-all-errors --output checksums "$base/blender-${version}.sha256"
grep -E "[[:space:]]\*?$archive$" checksums | sha256sum --check --strict
tar -xf "$archive"
echo "$dir/blender-${version}-linux-x64" >> "$GITHUB_PATH"
