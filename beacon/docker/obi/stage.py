#!/usr/bin/env python3
# Copyright The OpenTelemetry Authors
# SPDX-License-Identifier: Apache-2.0
"""Verify a Beacon OBI distribution and stage its files for the image."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("revision")
    parser.add_argument("arch", choices=("amd64", "arm64"))
    parser.add_argument("assets", type=Path)
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()

    stem = f"beacon-obi-{args.version}-linux-{args.arch}"
    names = [f"{stem}.tar.gz", f"{stem}.cyclonedx.json", "BUILD-INFO.json"]
    manifest = dict(reversed(line.split(maxsplit=1)) for line in
                    (args.assets / "SHA256SUMS").read_text().splitlines() if line)
    for name in names:
        if sha256(args.assets / name) != manifest.get(name):
            raise SystemExit(f"Checksum mismatch for {name}")

    args.stage.mkdir()
    with tarfile.open(args.assets / names[0]) as archive:
        members = [member for member in archive.getmembers()
                   if member.name.split("/", 1)[0] in {"obi", "LICENSE", "NOTICE", "NOTICES", "BUILD-INFO.json"}]
        if any(not (member.isfile() or member.isdir()) for member in members):
            raise SystemExit("Unexpected link or special file in release archive")
        archive.extractall(args.stage, members=members, filter="data")

    provenance_path = args.stage / "BUILD-INFO.json"
    provenance = json.loads(provenance_path.read_text())
    binary_sha = sha256(args.stage / "obi")
    expected = {"version": args.version, "source_commit": args.revision, "binary_sha256": binary_sha}
    if any(provenance.get(key) != value for key, value in expected.items()):
        raise SystemExit("Binary, version or source revision differs from release provenance")
    if provenance_path.read_bytes() != (args.assets / names[2]).read_bytes():
        raise SystemExit("Archive provenance differs from the release asset")
    settings = provenance["go_build_info"].split()
    if f"GOARCH={args.arch}" not in settings or "GOOS=linux" not in settings:
        raise SystemExit("Binary platform differs from the requested image platform")

    inventory_path = args.assets / names[1]
    inventory = json.loads(inventory_path.read_text())
    if {"alg": "SHA-256", "content": binary_sha} not in inventory["metadata"]["component"]["hashes"]:
        raise SystemExit("Release inventory does not identify the staged binary")
    shutil.copyfile(inventory_path, args.stage / "obi.cyclonedx.json")


if __name__ == "__main__":
    main()
