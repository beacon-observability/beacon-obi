# Beacon OBI

Beacon OBI is an independent downstream of
[OpenTelemetry eBPF Instrumentation](https://github.com/open-telemetry/opentelemetry-ebpf-instrumentation),
maintained as part of [Beacon](https://github.com/beacon-observability/beacon).
It preserves the complete upstream source and history, based on upstream `v1.0.0`,
without a GitHub fork relationship.

**Under development.** Repository initialization does not constitute a Beacon release.
No Beacon binaries, container images, validated support matrix, or DataKit compatibility
claims are published. The upstream version is a source baseline, not a Beacon version.

## Development

- [Development guide](beacon/README.md)
- [Source baseline and upstream synchronization](beacon/UPSTREAM.md)
- [Beacon release prerequisites](beacon/RELEASING.md)
- [Original upstream README](README.upstream.md), retained for reference; its artifacts and
  installation examples describe upstream OBI, not a Beacon distribution.

Upstream Go module paths, command names, source layout, and configuration are retained.
Inherited GitHub Actions workflows are removed from the Beacon branch; publishing automation
must be reviewed and introduced separately for an actual Beacon release.

## License

The upstream [Apache-2.0 license](LICENSE), [NOTICE](NOTICE), and
[third-party notices](NOTICES/) are retained. Source authorship remains traceable in Git history.
