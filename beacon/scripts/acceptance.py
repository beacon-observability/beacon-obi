#!/usr/bin/env python3
# Copyright The OpenTelemetry Authors
# SPDX-License-Identifier: Apache-2.0
"""Exercise the release binary against an unchanged Python HTTP process and OTLP receiver."""

import argparse
import gzip
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import platform
import subprocess
import sys
import threading
import time
import urllib.request

SERVICE = "beacon-obi-acceptance"
IMAGE = "busybox@sha256:bdf57e528e45e4433820e045b29b4597825a1c9e38353532d90a01445013f82e"


class Application(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"beacon-obi-acceptance\n")

    def log_message(self, *_):
        pass


def main():
    if sys.argv[1:] == ["--application"]:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Application)
        print(server.server_port, flush=True)
        server.serve_forever()
        return

    from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import ExportMetricsServiceRequest
    from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--image", help="Run the candidate image's own entrypoint")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    traces, metrics = [], []

    class Receiver(BaseHTTPRequestHandler):
        def do_POST(self):
            data = self.rfile.read(int(self.headers["Content-Length"]))
            if self.headers.get("Content-Encoding") == "gzip":
                data = gzip.decompress(data)
            if self.path == "/v1/traces":
                traces.append(ExportTraceServiceRequest.FromString(data))
            elif self.path == "/v1/metrics":
                metrics.append(ExportMetricsServiceRequest.FromString(data))
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/x-protobuf")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *_):
            pass

    receiver = ThreadingHTTPServer(("127.0.0.1", 0), Receiver)
    threading.Thread(target=receiver.serve_forever, daemon=True).start()
    app = subprocess.Popen([sys.executable, __file__, "--application"], stdout=subprocess.PIPE, text=True)
    port = int(app.stdout.readline().strip())
    container = f"beacon-obi-acceptance-{port}"
    log = (args.output / "obi.log").open("w")
    command = [
        "docker", "run", "--rm", "--name", container, "--privileged", "--pid=host", "--network=host",
        "-e", f"OTEL_EBPF_OPEN_PORT={port}", "-e", f"OTEL_SERVICE_NAME={SERVICE}",
        "-e", f"OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:{receiver.server_port}",
        "-e", "OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf",
        "-e", "OTEL_METRIC_EXPORT_INTERVAL=1000", "-e", "OTEL_BSP_SCHEDULE_DELAY=1000",
        "-e", "OTEL_EBPF_ENFORCE_SYS_CAPS=true", "-e", "OTEL_EBPF_JAVAAGENT_ENABLED=false",
    ]
    if args.image:
        command.append(args.image)
    else:
        command.extend(["-v", f"{args.binary.resolve()}:/opt/obi:ro", IMAGE, "/opt/obi"])
    agent = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(45):
            if agent.poll() is not None:
                raise RuntimeError(f"OBI exited with {agent.returncode}; see {args.output / 'obi.log'}")
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/beacon-obi-acceptance", timeout=3) as response:
                assert response.status == 200
            time.sleep(1)
        subprocess.run(["docker", "stop", "--time", "15", container], check=True, stdout=subprocess.DEVNULL)
        agent.wait(timeout=20)
        time.sleep(2)
    finally:
        if agent.poll() is None:
            subprocess.run(["docker", "stop", "--time", "5", container], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            agent.wait(timeout=15)
        app.terminate()
        app.wait(timeout=5)
        receiver.shutdown()
        log.close()

    def service(resource):
        return any(a.key == "service.name" and a.value.string_value == SERVICE for a in resource.attributes)

    spans = [s for request in traces for resource in request.resource_spans if service(resource.resource)
             for scope in resource.scope_spans for s in scope.spans]
    server_spans = [s for s in spans if s.kind == 2 and len(s.trace_id) == 16 and any(s.trace_id)
                    and len(s.span_id) == 8 and any(s.span_id)
                    and any(a.key == "http.response.status_code" and a.value.int_value == 200 for a in s.attributes)]
    received_metrics = [m for request in metrics for resource in request.resource_metrics if service(resource.resource)
                        for scope in resource.scope_metrics for m in scope.metrics]
    names = sorted({m.name for m in received_metrics})
    duration_count = max((point.count for metric in received_metrics if metric.name == "http.server.request.duration"
                          for point in (list(metric.histogram.data_points) + list(metric.exponential_histogram.data_points))), default=0)
    result = {"kernel": platform.release(), "architecture": platform.machine(), "service": SERVICE,
              "python": platform.python_version(), "binary_sha256": hashlib.sha256(args.binary.read_bytes()).hexdigest(),
              "binary_version": subprocess.check_output([str(args.binary.resolve()), "--version"], text=True).strip(),
              "server_spans": len(server_spans), "metric_names": names,
              "http_server_duration_max_count": duration_count,
              "trace_export_requests": len(traces), "metric_export_requests": len(metrics),
              "agent_exit_code": agent.returncode}
    (args.output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    assert server_spans, "No HTTP server spans with valid trace identity and status 200"
    assert "http.server.request.duration" in names, "No HTTP server duration metric"
    assert duration_count > 0, "No HTTP server request-duration observations"
    assert agent.returncode == 0, "OBI did not shut down cleanly"


if __name__ == "__main__":
    main()
