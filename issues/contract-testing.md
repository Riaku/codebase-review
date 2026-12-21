---
categories: [testing-strategy]
domains: [backend]
---

# Contract Testing

**MUST** verify service-to-service API contracts (request/response schemas, auth headers) so a producer change cannot silently break consumer security assumptions.

**Why:** Undeclared schema drift lets unauthenticated or malformed payloads cross trust boundaries without detection.

**Detect:** Pact consumer/provider specs, OpenAPI schema validation in CI (`schemathesis`, `dredd`), missing contract checks on internal REST/gRPC services. Also check: [openapi-implementation-drift-check] check CI for contract tests (Dredd, Schemathesis, Prism, schemathesis fuzz mode), response-middleware spec validation, or oasdiff between released spec versions.

**References:** OWASP API Security Top 10 API10:2023 (Unsafe Consumption of APIs), CWE-20, NIST SP 800-218 (SSDF)
