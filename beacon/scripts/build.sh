#!/usr/bin/env bash
# Copyright The OpenTelemetry Authors
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
cd "$(dirname "$0")/../.."

if [[ $# != 2 ]]; then
  echo "Usage: $0 <verified-upstream-source-generated.tar.gz> <output-directory>" >&2
  exit 2
fi

version=$(tr -d '[:space:]' < beacon/VERSION)
revision=$(git rev-parse HEAD)
output=$(realpath -m "$2")
python3 beacon/scripts/prepare-generated.py "$1"
mkdir -p "$output"

# go.mod selects the upstream-pinned Go toolchain; never rewrite dependency versions.
export GOTOOLCHAIN="$(awk '$1 == "toolchain" {print $2}' go.mod)"
CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -mod=readonly -trimpath -buildvcs=false \
  -ldflags="-X go.opentelemetry.io/obi/pkg/buildinfo.Version=$version -X go.opentelemetry.io/obi/pkg/buildinfo.Revision=$revision" \
  -o "$output/obi" ./cmd/obi
go version -m "$output/obi" > "$output/go-build-info.txt"
"$output/obi" --version
