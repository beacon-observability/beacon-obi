# Beacon OBI Release Process

Beacon versions are maintained in [VERSION](VERSION). Version `0.1.0` is a locally built Linux
amd64 standalone distribution based on upstream OBI `v1.0.0`. The existing GitHub Release
contains the standalone distribution. The [image workflow](docker/obi/README.md) handles
container distribution separately. The command remains `obi`.
The upstream telemetry schema remains `1.0.0`; Beacon packaging versions do not rename it.

## Build Inputs

Use an isolated worktree at the intended Beacon source commit. The module pins Go `1.27.2`;
allow Go toolchain selection and retain `go.mod` and `go.sum` unchanged. Python 3 is required
for preparation and packaging. For this baseline, download these official upstream assets:

```sh
gh release download v1.0.0 --repo open-telemetry/opentelemetry-ebpf-instrumentation \
  --dir /path/to/upstream \
  --pattern obi-v1.0.0-source-generated.tar.gz \
  --pattern obi-v1.0.0-source-generated.tar.gz.bundle.json \
  --pattern obi-java-agent-v1.0.0.cyclonedx.json
cosign verify-blob /path/to/upstream/obi-v1.0.0-source-generated.tar.gz \
  --bundle /path/to/upstream/obi-v1.0.0-source-generated.tar.gz.bundle.json \
  --certificate-identity https://github.com/open-telemetry/opentelemetry-ebpf-instrumentation/.github/workflows/release.yml@refs/tags/v1.0.0 \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

[prepare-generated.py](scripts/prepare-generated.py) independently requires archive SHA-256
`142eee2e632511e5cac4a8234e051ec54b42a8914084001ea60db5f7e2e5ca0b`, rejects changes to the adopted
BPF/Java source, and imports only 60 generated BPF files and the embedded Java JAR. It does
not import upstream Go source or binaries. The tracked upstream JAR is replaced for the
build; never commit that generated JAR. The Java inventory is separately pinned by
[package.py](scripts/package.py) to its official asset digest.

## Build and Validate

Commit the intended source and version before the final build. Ensure there are no unexpected
source modifications; the generated JAR is the expected build-time change. The build uses
readonly dependencies, trimmed paths, explicit Beacon version and source commit, and
`-buildvcs=false` because the generated JAR changes the worktree during preparation.

```sh
bash beacon/scripts/build.sh /path/to/upstream/obi-v1.0.0-source-generated.tar.gz /path/to/build
go test -p 2 -mod=readonly ./cmd/obi/... ./pkg/buildinfo ./pkg/obi ./pkg/export/otel/otelcfg
make license-header-check
make lint-markdown
uv run --no-project --python 3.14.3 --with opentelemetry-proto==1.45.2 \
  python beacon/scripts/acceptance.py /path/to/build/obi /path/to/acceptance
```

The acceptance procedure uses a privileged Docker container with host PID/network access,
selects only its own temporary application port, starts an HTTP application without an SDK,
and decodes real OTLP HTTP/protobuf traces and metrics in a local receiver. It verifies service
identity, nonzero trace/span IDs, HTTP status 200, duration observations, and clean SIGTERM exit.
It stops its container and application afterward. Use an isolated test host when qualifying
additional platforms. It does not establish DataKit or other production-backend compatibility.

The initial acceptance environment is Ubuntu 24.04, kernel `6.11.0-26-generic`, Linux amd64,
and CPython `3.14.3`. Other runtime matrices, Collector receiver deployment, Kubernetes,
OTLP/gRPC, Profiling, Security, and coexistence with language agents remain unqualified.
Targeted tests do not represent the complete upstream `make verify` matrix.

## Package and Publish

```sh
python3 beacon/scripts/package.py /path/to/build \
  /path/to/upstream/obi-java-agent-v1.0.0.cyclonedx.json /path/to/release
```

Packaging checks the Linux binary version, architecture and revision, preserves licenses and notices,
and emits a platform-specific archive, local `BUILD-INFO.json`, and CycloneDX 1.6 inventory. The inventory
covers linked Go modules and the upstream embedded Java component inventory. BPF source and
license notices are packaged separately; the inventory is not a vulnerability assessment.
These locally built assets have no Beacon signature or GitHub build-provenance attestation.

Extract the archive into a clean directory and rerun acceptance on that executable. Copy its
`result.json` into the release as `acceptance.json`, retain detailed logs outside the worktree,
and generate `SHA256SUMS` over all release files except the checksum file itself. Verify the
manifest before upload. Create an immutable `v<Beacon-version>` tag at the accepted source
commit, upload only the accepted artifacts to a draft GitHub Release, verify its tag/commit
and asset digests, and publish it.

Download the public archive again, verify its checksum and version, and repeat the acceptance
procedure on the public executable. Keep upstream tags and published Beacon tags immutable.
For any correction, issue a new Beacon version rather than overwriting a published asset.

After release, update the [Beacon project index](https://github.com/beacon-observability/beacon/blob/main/docs/languages.md)
and submit bilingual installation and scope changes to the
[Beacon documentation](https://github.com/beacon-observability/docs) through a PR. No unified
Beacon product version or cross-language release gate is introduced.
