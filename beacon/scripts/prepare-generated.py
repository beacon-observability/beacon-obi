#!/usr/bin/env python3
# Copyright The OpenTelemetry Authors
# SPDX-License-Identifier: Apache-2.0
"""Install only verified generated inputs from the adopted upstream release."""

import argparse
import hashlib
from pathlib import Path, PurePosixPath
import subprocess
import tarfile

BASELINE = "d23be0d6b709c7e7047067c7e32c2500deee51dd"
ARCHIVE_SHA256 = "142eee2e632511e5cac4a8234e051ec54b42a8914084001ea60db5f7e2e5ca0b"
JAVA_JAR = "pkg/internal/java/embedded/obi-java-agent.jar"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    with args.archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != ARCHIVE_SHA256:
        raise SystemExit("Upstream generated-source archive SHA-256 mismatch")
    subprocess.run(
        ["git", "diff", "--exit-code", BASELINE, "--", "bpf", "pkg/internal/ebpf",
         "pkg/internal/java", f":!{JAVA_JAR}"],
        cwd=root, check=True,
    )
    count = 0
    with tarfile.open(args.archive, "r:gz") as archive:
        for member in archive:
            path = PurePosixPath(*PurePosixPath(member.name).parts[1:])
            generated = str(path).startswith("pkg/") and path.name.endswith(
                ("_bpfel.go", "_bpfel.o", "_bpfeb.go", "_bpfeb.o")
            )
            if not member.isfile() or not (generated or str(path) == JAVA_JAR):
                continue
            if path.is_absolute() or ".." in path.parts:
                raise SystemExit("Unsafe archive path")
            destination = root.joinpath(*path.parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.extractfile(member).read())
            count += 1
    if count != 61:
        raise SystemExit(f"Expected 61 generated inputs, installed {count}")
    print(f"Verified generated inputs installed: {count}")


if __name__ == "__main__":
    main()
