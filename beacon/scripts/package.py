#!/usr/bin/env python3
# Copyright The OpenTelemetry Authors
# SPDX-License-Identifier: Apache-2.0
"""Package a built Linux binary with provenance, notices and an inventory."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import uuid


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("java_sbom", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source-dir", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.source_dir.resolve()
    version = (root / "beacon/VERSION").read_text().strip()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    binary = args.build / "obi"
    assert subprocess.check_output([str(binary.resolve()), "--version"], text=True).strip() == f"Beacon OBI {version} (revision {revision})"
    assert sha256(args.java_sbom) == "b13257aeeda77cbb690f49e57a6efd8da948d59a72209ce01b3f9dba59a886de"
    args.output.mkdir(parents=True, exist_ok=True)
    info = subprocess.check_output(["go", "version", "-m", str(binary)], text=True)
    settings = dict(line.strip().removeprefix("build\t").split("=", 1)
                    for line in info.splitlines() if line.strip().startswith("build\t") and "=" in line)
    arch = settings.get("GOARCH")
    if settings.get("GOOS") != "linux" or arch not in ("amd64", "arm64"):
        raise SystemExit("Expected a Linux amd64 or arm64 binary")
    stem = f"beacon-obi-{version}-linux-{arch}"
    info = "obi:" + info.split(":", 1)[1]
    components = []
    for line in info.splitlines():
        fields = line.split()
        if fields and fields[0] == "dep":
            path, dep_version = fields[1:3]
            purl = f"pkg:golang/{path}@{dep_version}"
            component = {"type": "library", "name": path, "version": dep_version, "purl": purl, "bom-ref": purl}
            if len(fields) > 3:
                component["properties"] = [{"name": "go:module:checksum", "value": fields[3]}]
            components.append(component)
    java = json.loads(args.java_sbom.read_text())
    components.append(java["metadata"]["component"])
    components.extend(java["components"])
    sbom = {
        "bomFormat": "CycloneDX", "specVersion": "1.6", "serialNumber": f"urn:uuid:{uuid.uuid4()}", "version": 1,
        "metadata": {"timestamp": datetime.now(timezone.utc).isoformat(),
                     "component": {"type": "application", "name": "beacon-obi", "version": version,
                                   "hashes": [{"alg": "SHA-256", "content": sha256(binary)}]},
                     "properties": [{"name": "inventory:scope", "value": "Linked Go modules and upstream embedded Java component inventory; BPF source notices are packaged separately. Not a vulnerability assessment."}]},
        "components": components,
    }
    (args.output / f"{stem}.cyclonedx.json").write_text(json.dumps(sbom, indent=2) + "\n")
    provenance = {"product": "Beacon OBI", "version": version, "source_repository": "https://github.com/beacon-observability/beacon-obi",
                  "source_commit": revision, "upstream_tag": "v1.0.0", "upstream_commit": "d23be0d6b709c7e7047067c7e32c2500deee51dd",
                  "generated_input_sha256": "142eee2e632511e5cac4a8234e051ec54b42a8914084001ea60db5f7e2e5ca0b",
                  "binary_sha256": sha256(binary), "go_build_info": info, "architecture": arch,
                  "embedded_java_jar_sha256": sha256(root / "pkg/internal/java/embedded/obi-java-agent.jar"),
                  "signature": "Local build provenance; no GitHub build attestation or Beacon artifact signature is claimed."}
    (args.output / "BUILD-INFO.json").write_text(json.dumps(provenance, indent=2) + "\n")
    with tempfile.TemporaryDirectory(prefix="beacon-obi-package-") as directory:
        staging = Path(directory)
        for path in [binary, root / "LICENSE", root / "NOTICE", root / "beacon/INSTALLATION.md", args.output / "BUILD-INFO.json"]:
            shutil.copy2(path, staging / path.name)
        (staging / "NOTICES").mkdir()
        for name in ["bpf", "java"]:
            shutil.copytree(root / "NOTICES" / name, staging / "NOTICES" / name)
        shutil.copytree(root / "NOTICES" / arch, staging / "NOTICES", dirs_exist_ok=True)
        epoch = int(subprocess.check_output(["git", "show", "-s", "--format=%ct", "HEAD"], cwd=root, text=True))

        def normalize(member):
            member.uid = member.gid = 0
            member.uname = member.gname = ""
            member.mtime = epoch
            return member

        with tarfile.open(args.output / f"{stem}.tar.gz", "w:gz", compresslevel=6) as archive:
            for path in sorted(staging.iterdir()):
                archive.add(path, arcname=path.name, filter=normalize)
    print(f"Packaged {stem}; inventory components: {len(components)}")


if __name__ == "__main__":
    main()
