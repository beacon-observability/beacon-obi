#!/usr/bin/env bash
# Copyright The OpenTelemetry Authors
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
cd "${BEACON_SOURCE_DIR:-$(dirname "$0")/../..}"

if [[ $# != 2 ]]; then
  echo "Usage: $0 <verified-upstream-source-generated.tar.gz> <output-directory>" >&2
  exit 2
fi

version=$(tr -d '[:space:]' < beacon/VERSION)
revision=$(git rev-parse HEAD)
output=$(realpath -m "$2")

# go.mod selects the upstream-pinned Go toolchain; never rewrite dependency versions.
export GOTOOLCHAIN="$(awk '$1 == "toolchain" {print $2}' go.mod)"
host_arch=$(go env GOHOSTARCH)
arch=${BEACON_ARCH:-$host_arch}
case "$arch" in
  amd64|arm64) ;;
  *) echo "Unsupported Beacon OBI architecture: $arch" >&2; exit 2 ;;
esac
python3 beacon/scripts/prepare-generated.py "$1"
mkdir -p "$output"
CGO_ENABLED=0 GOOS=linux GOARCH="$arch" go build -mod=readonly -trimpath -buildvcs=false \
  -ldflags="-X go.opentelemetry.io/obi/pkg/buildinfo.Version=$version -X go.opentelemetry.io/obi/pkg/buildinfo.Revision=$revision" \
  -o "$output/obi" ./cmd/obi
go version -m "$output/obi" > "$output/go-build-info.txt"
if [[ "$arch" == "$host_arch" && "$(go env GOHOSTOS)" == linux ]]; then
  "$output/obi" --version
fi
