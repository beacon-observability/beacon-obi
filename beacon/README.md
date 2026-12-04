# Beacon OBI Development Guide

This repository maintains a complete-source downstream of official OpenTelemetry eBPF
Instrumentation. Source history is preserved to support reviewed upstream merges and isolate
future Beacon changes. The initial baseline is upstream `v1.0.0`; its immutable commit and tag
object are recorded in [UPSTREAM.md](UPSTREAM.md).

The default development branch is `main`. Beacon OBI `0.1.0` distributes a Linux amd64
standalone binary; its [installation guide](INSTALLATION.md) and
[release record](https://github.com/beacon-observability/beacon-obi/releases/tag/v0.1.0)
define accepted scope. Upstream versions and build output do not establish additional Beacon
support. Instrumentation source remains at the imported baseline; Beacon adds version output,
build packaging, provenance, and an executable acceptance procedure.

## Source and Build Entry Points

| Area | Entry |
| --- | --- |
| Instrumentation pipeline | [Pipeline map](../devdocs/pipeline-map.md) |
| Go binary entry points | [cmd](../cmd/) |
| eBPF source | [bpf](../bpf/) |
| Go packages | [pkg](../pkg/) |
| Integration tests | [internal/test/integration](../internal/test/integration/) |
| Build and verification targets | [Makefile](../Makefile) |
| Pinned build images | [dependencies.Dockerfile](../dependencies.Dockerfile) |
| Contribution guidance | [CONTRIBUTING.md](../CONTRIBUTING.md) |

Use the toolchain versions declared in the module files and pinned build images. Upstream
development instructions remain in [README.upstream.md](../README.upstream.md). From the root:

```sh
make lint-markdown
make docker-generate
make verify
make build
```

Generation, compilation, integration tests, and receiver acceptance are separate checks.
The initialization task does not claim that these build or runtime checks have passed.
Generated files must not be edited manually; consult [AGENTS.md](../AGENTS.md).

## Automation and Product Scope

Inherited GitHub Actions workflows remain in the upstream baseline history. Add only reviewed CI that
serves a specific Beacon validation need. Publishing requires Beacon-owned destinations and
credentials; upstream release workflows are not Beacon release entry points.

Module paths and the `obi` command retain upstream identities. Beacon's version is maintained
in [VERSION](VERSION), independently from the upstream baseline and telemetry schema version.
The release is built locally from the Beacon source plus the checksum-pinned, signature-verified
upstream generated BPF/Java inputs. See [release maintenance](RELEASING.md) for exact commands,
inventory scope, validation, packaging, and publication.

The [Beacon image workflow](docker/obi/README.md) distributes the executable for
Linux amd64 and arm64 under a single container tag.
