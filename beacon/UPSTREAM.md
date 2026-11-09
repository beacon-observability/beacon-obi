# OpenTelemetry eBPF Instrumentation Upstream Maintenance

## Initial Source Baseline

- Repository: <https://github.com/open-telemetry/opentelemetry-ebpf-instrumentation>
- Official release: [v1.0.0](https://github.com/open-telemetry/opentelemetry-ebpf-instrumentation/releases/tag/v1.0.0)
- Annotated tag object: `770651d28a7247bac97399b578091a336142629b`
- Source commit: `d23be0d6b709c7e7047067c7e32c2500deee51dd`
- License: Apache-2.0, with upstream notices retained.

The complete history reachable from this release is imported without squashing. The tag object
was verified against GitHub's upstream API, which reports its signature as verified. This is
source provenance, not Beacon build or runtime acceptance. No upstream tags are published as
Beacon release tags.

## Local Remotes

Confirm existing remote URLs before changing configuration. After cloning Beacon OBI:

```sh
git remote add upstream https://github.com/open-telemetry/opentelemetry-ebpf-instrumentation.git
git config remote.upstream.tagOpt --no-tags
git config --replace-all remote.upstream.fetch '+refs/heads/main:refs/remotes/upstream/main'
git config remote.pushDefault origin
```

`origin` must point to `https://github.com/beacon-observability/beacon-obi.git`.
Remote configuration is local and is not included in commits. Never push to upstream.

## Adopt a Later Baseline

1. Review the official release notes, source, license changes, module dependencies, configuration,
   telemetry schema, and documented platform limitations.
2. Fetch only the selected upstream tag into a namespaced reference, then independently verify
   the annotated tag object, peeled commit, and signature against official upstream records:

   ```sh
   git fetch --no-tags upstream refs/tags/<tag>:refs/upstream-tags/<tag>
   git rev-parse refs/upstream-tags/<tag>
   git rev-parse 'refs/upstream-tags/<tag>^{commit}'
   ```

3. Update Beacon `main` with `git pull --ff-only origin main` from a clean checkout, create an
   isolated synchronization worktree, and merge the verified upstream commit. Preserve history
   and all Beacon-specific changes; do not replace the downstream tree with a new source copy.
4. Review inherited automation before pushing. Do not reintroduce upstream publishing, bot,
   credential, or release destinations as active Beacon workflows.
5. Generate required artifacts, run affected checks and regressions, and validate the declared
   platform and receiver scope. The build entry points are in [README.md](README.md).
6. Record the adopted tag, tag object, commit, Beacon differences, and actual validation results
   here. Confirm the adopted commit is an ancestor of the Beacon branch with
   `git merge-base --is-ancestor <commit> HEAD`.

Upstream fetch, source adoption, successful builds, receiver acceptance, and Beacon release
publication are distinct states. Keep licenses, notices, and upstream authorship intact.
