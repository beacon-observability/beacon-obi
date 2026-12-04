# Beacon OBI container image

The [image workflow](../../../.github/workflows/beacon-image.yml) packages Beacon OBI for
Linux amd64 and arm64 under the same GHCR version tag, for example
`ghcr.io/beacon-observability/beacon-obi:0.1.0`. Pin the published manifest digest for reproducible
deployments. The image starts `/obi` and takes configuration, host access, and Linux privileges
from the deployment. The OCI revision identifies the executable's source commit.

The image contains the executable, a CA bundle, licenses and notices, and product metadata in
`/metadata`. The CycloneDX file inventories the executable and its embedded Java component.

## Publish

Run **Beacon OBI image** from `main` with an existing Beacon version. A pull request can exercise the
same candidate jobs. Native runners verify each candidate's binary and receive real HTTP spans and
request-duration metrics via OTLP HTTP/protobuf before the release job promotes the tested archives.
The publish job uses the `beacon-release` environment and `GITHUB_TOKEN` with package write permission.

For `0.1.0`, the amd64 image reuses the published archive. The arm64 runner builds from the original
`v0.1.0` source commit using the same upstream inputs and records its own binary provenance.
The GHCR release is separate from the GitHub Release assets. A maintainer sets a newly created
package's visibility to public and verifies anonymous pull and both platforms.

## Kubernetes

Set the image registry, repository, and version in the
[upstream OBI Helm chart](https://opentelemetry.io/docs/zero-code/obi/setup/kubernetes-helm/).
Configure the DaemonSet for Linux nodes with BTF, process visibility and the required privileges.
Select the target workload and configure the OTLP endpoint through the chart's configuration.
Validate the target workload and receiver on the intended cluster before rollout.
