---
categories: [distributed-systems]
domains: [data]
---

# Change Data Capture

**MUST** authenticate and encrypt every CDC connector stream (debezium, binlog, WAL slot) with least-privilege read-only database credentials.

**Why:** Unprotected replication feeds expose entire database contents, including PII, to anyone who can reach the connector port.

**Detect:** grep `debezium.properties` and connector JSON/YAML for `sslmode=disable`, hardcoded `database.password`, superuser replication roles, or unauthenticated Kafka Connect REST ports (`8083`/`8081`).

**References:** OWASP A02 Cryptographic Failures, CWE-319, OWASP Data Validation Cheat Sheet
