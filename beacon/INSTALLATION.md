# Beacon OBI 0.1.0

Beacon OBI is a standalone Linux eBPF instrumentation executable based on official OBI
`v1.0.0`. Beacon versions are independent of upstream versions. The command remains `obi`;
the first Beacon binary distribution targets Linux amd64.

## Requirements and Scope

- Linux amd64 with kernel BTF at `/sys/kernel/btf/vmlinux` and root privileges or equivalent
  capabilities for the selected probes. Upstream requires kernel 5.8+; Beacon acceptance is
  limited to Ubuntu 24.04, kernel 6.11, and CPython 3.14.3 HTTP/1 server requests.
- An OTLP HTTP/protobuf receiver reachable from the OBI process. Local acceptance verifies
  server spans and HTTP request-duration metrics; it does not qualify a production backend.
- A narrowly selected application port. Avoid selecting a port used by a collector or another
  instrumentation process, and do not combine agents without checking duplicate telemetry.

Other kernels, architectures, runtimes, protocols, Kubernetes deployments, OTLP/gRPC,
Profiling, Security, and backend-specific integrations are outside this release's validated
scope. The embedded upstream Java component is retained as a build input, but Java injection
is disabled in the command below and has not been accepted for Beacon 0.1.0.

## Download and Verify

Download from the [0.1.0 release](https://github.com/beacon-observability/beacon-obi/releases/tag/v0.1.0):

```sh
curl -fLO https://github.com/beacon-observability/beacon-obi/releases/download/v0.1.0/beacon-obi-0.1.0-linux-amd64.tar.gz
curl -fLO https://github.com/beacon-observability/beacon-obi/releases/download/v0.1.0/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
mkdir beacon-obi-0.1.0
tar -xzf beacon-obi-0.1.0-linux-amd64.tar.gz -C beacon-obi-0.1.0
cd beacon-obi-0.1.0
./obi --version
```

The version output includes `Beacon OBI 0.1.0` and the release source commit. The archive
contains the executable, installation guide, licenses, notices, and local build provenance.
The release also provides a CycloneDX inventory and acceptance record. Checksums detect
corruption; this locally built release does not claim a Beacon artifact signature or GitHub
build-provenance attestation.

## Start and Verify

Leave the existing application running. Select its listening port, service name, and receiver:

```sh
sudo env \
  OTEL_EBPF_OPEN_PORT=8080 \
  OTEL_SERVICE_NAME=my-service \
  OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 \
  OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf \
  OTEL_EBPF_ENFORCE_SYS_CAPS=true \
  OTEL_EBPF_JAVAAGENT_ENABLED=false \
  ./obi
```

This minimal command uses the upstream legacy environment configuration path, retained for
compatibility. Configuration v2 and migration references remain in
[the versioned upstream-derived guide](../devdocs/config/version-2.0/config-v2.md); the first
Beacon runtime acceptance covers the command above.

Send requests to the selected application. In the receiver, verify `service.name`, valid
trace/span identifiers, HTTP server spans and response status, and
`http.server.request.duration` metrics. Check OBI logs for startup, probe attachment, and export
errors. A successful process start alone is not evidence that telemetry arrived.

For diagnostics, add `OTEL_EBPF_LOG_LEVEL=debug` to the same command. Stop OBI with SIGTERM
or Ctrl+C, allow exporter shutdown, and remove the debug setting afterward. Logs can contain
application metadata; keep them within the intended environment.

## Upgrade and Rollback

Verify each new archive before use, preserve the previous executable and configuration, stop
the current OBI process, and start one replacement with the same explicit selection and export
settings. Confirm telemetry again. To roll back, stop the replacement and restart the retained
version. To remove instrumentation entirely, stop OBI; application source changes are not
required. Do not run two OBI instances over the same target during a transition.
