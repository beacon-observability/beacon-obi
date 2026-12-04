FROM alpine:3.23@sha256:469c9ea410b9215eaee7976ba6c0639039b444be8e5d638f7abbada189971eb2 AS certificates

FROM scratch
ARG BEACON_VERSION
ARG BEACON_SOURCE_REVISION
LABEL org.opencontainers.image.title="Beacon OBI" \
      org.opencontainers.image.source="https://github.com/beacon-observability/beacon-obi" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.version="${BEACON_VERSION}" \
      org.opencontainers.image.revision="${BEACON_SOURCE_REVISION}"

COPY --from=certificates /etc/ssl/cert.pem /etc/ssl/certs/ca-certificates.crt
COPY --chmod=0555 obi /obi
COPY LICENSE NOTICE /licenses/
COPY NOTICES/ /licenses/NOTICES/
COPY BUILD-INFO.json obi.cyclonedx.json /metadata/

ENTRYPOINT ["/obi"]
