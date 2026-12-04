# Beacon OBI

Beacon OBI is an independent downstream of
[OpenTelemetry eBPF Instrumentation](https://github.com/open-telemetry/opentelemetry-ebpf-instrumentation),
maintained as part of [Beacon](https://github.com/beacon-observability). See [Beacon Docs](https://beacon-observability.github.io/docs/) for user guides.
It preserves the complete upstream source and history, based on upstream `v1.0.0`,
without a GitHub fork relationship.

The first Beacon release is **0.1.0**, with a Linux amd64 standalone binary archive,
checksums, component inventory, and local build provenance. Its accepted scope is HTTP/1
server traces and request-duration metrics from CPython 3.14.3 on Ubuntu 24.04 / kernel 6.11
through local OTLP HTTP/protobuf. Other platforms, protocols, and backend integrations are
outside the validated Beacon scope. Upstream `v1.0.0` is a source baseline, not a Beacon version.

- [Download Beacon OBI 0.1.0](https://github.com/beacon-observability/beacon-obi/releases/tag/v0.1.0)
- [Install, verify, and roll back](beacon/INSTALLATION.md)

## Development

- [Development guide](beacon/README.md)
- [Source baseline and upstream synchronization](beacon/UPSTREAM.md)
- [Beacon release process](beacon/RELEASING.md)
- [Original upstream README](README.upstream.md), retained for reference; its artifacts and
  installation examples describe upstream OBI, not a Beacon distribution.

Upstream Go module paths, command names, source layout, and configuration are retained.
Inherited GitHub Actions workflows are removed from the Beacon branch; publishing automation
must be reviewed and introduced separately for an actual Beacon release.

## License

The upstream [Apache-2.0 license](LICENSE), [NOTICE](NOTICE), and
[third-party notices](NOTICES/) are retained. Source authorship remains traceable in Git history.
