---
categories: [observability]
domains: [reliability]
---

# Distributed Tracing

**MUST** propagate trace context across all service and queue boundaries so a single request is followable end to end.

**Why:** Without continuous traces, cross-service attacks (request tampering, lateral calls) fragment into unrelated spans nobody connects.

**Detect:** grep for `traceparent` / `tracestate` header propagation in HTTP clients and message producers; check tracer init covers every framework middleware. Also check: [correlation-ids] grep middleware for `X-Request-ID` / `request_id` generation and propagation; verify log schema includes the field on every line.; [opentelemetry] grep for `opentelemetry-sdk`, `otlp`, `OTEL_EXPORTER_` env vars; flag services with no instrumentation or single-vendor-only agents.

**References:** W3C Trace Context, OpenTelemetry documentation
