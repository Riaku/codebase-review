---
categories: [messaging-async]
domains: [data]
---

# Dead Letter Queues

**MUST** route messages that exhaust retries to a monitored dead letter queue instead of silently discarding them.

**Why:** Dropped messages mean lost transactions, audit gaps, and undetected data corruption between services.

**Detect:** grep for `dead_letter`, `DLQ`, `x-dead-letter-exchange`, `maxReceiveCount`, `redrive`, `purge` in queue configs and consumer handlers. Also check: [poison-messages] grep consumer code for bare `except:` around handlers, missing `max_retries`, unbounded `while True: receive_message`, absent quarantine paths.

**References:** OWASP ASVS 7.4, CWE-390, NIST SP 800-53 AU-9
