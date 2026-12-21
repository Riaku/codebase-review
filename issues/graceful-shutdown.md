---
categories: [sre-incidents]
domains: [reliability]
---

# Graceful Shutdown

**MUST** trap SIGTERM, stop accepting new work, finish in-flight requests, then exit before the kill deadline.

**Why:** Hard-killed workers drop committed-but-unsent transactions and half-written jobs, producing data loss users blame on the service.

**Detect:** `terminationGracePeriodSeconds`, `SIGTERM` handler absent, `preStop` hook missing, `kill -9` in stop scripts. Also check: [connection-draining] `drain_timeout`, `idle_timeout` on Envoy/HAProxy, `notReadyBeforeDrainDelay`, missing `connectionDraining` in cloud LB config.

**References:** Kubernetes termination docs, CWE-404, Google SRE Book
