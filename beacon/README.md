# Beacon OBI Development Guide

This repository maintains a complete-source downstream of official OpenTelemetry eBPF
Instrumentation. Source history is preserved to support reviewed upstream merges and isolate
future Beacon changes. The initial baseline is upstream `v1.0.0`; its immutable commit and tag
object are recorded in [UPSTREAM.md](UPSTREAM.md).

The default development branch is `main`. There is no official Beacon release, and neither
the upstream version nor upstream build output establishes Beacon support or acceptance.
The initial import changes documentation and automation only; instrumentation source is unchanged.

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

Inherited GitHub Actions workflows are removed and Actions is disabled during initialization.
Their original definitions remain in the upstream baseline history. Add only reviewed CI that
serves a specific Beacon validation need. Publishing requires Beacon-owned destinations and
credentials; upstream release workflows are not Beacon release entry points.

Module paths and the `obi` command retain upstream identities. There are no Beacon-specific
runtime enhancements yet. Define packaging, versions, platform coverage, coexistence with
language agents, receiver compatibility, and rollback before a release. See
[release prerequisites](RELEASING.md).
