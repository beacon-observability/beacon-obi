# Beacon OBI Release Prerequisites

Beacon OBI has no official release or Beacon release workflow. Upstream `v1.0.0` identifies
the imported source baseline only. Do not publish upstream artifacts under a Beacon name or
interpret upstream tags, successful source imports, or upstream support as Beacon acceptance.

Before an initial Beacon release:

1. Define the independent Beacon version, artifact identities, supported deployment modes,
   public destinations, and publishing permissions. Review upstream module and command names
   before changing them; repository creation does not establish package ownership.
2. Build from pinned source and dependencies. Inspect generated eBPF objects and any embedded
   components, retain licenses and notices, and document checksums, provenance, and SBOM scope.
3. Install the candidate artifacts in clean environments. Validate the claimed Linux kernels,
   architectures, privileges, protocols, runtimes, and coexistence with language agents.
4. Verify actual traces and metrics through the intended receiver. DataKit compatibility,
   service identity, trace correlation, duplicate telemetry, and shutdown delivery require
   explicit acceptance evidence.
5. Publish versioned configuration, limitations, upgrade, and rollback guidance. Introduce
   only reviewed Beacon CI and release automation with appropriate permission boundaries.
6. Publish immutable tags and the exact accepted artifacts, then repeat public-artifact checks.
   Update the [Beacon project index](https://github.com/beacon-observability/beacon/blob/main/docs/languages.md)
   and synchronize the [Beacon documentation](https://github.com/beacon-observability/docs)
   through a PR after an official release.

Until these steps are complete, describe the project as under development and link only to
development documentation, not official Beacon installation instructions.
