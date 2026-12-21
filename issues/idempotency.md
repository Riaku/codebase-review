---
categories: [messaging-async, payments-fraud, resilience]
domains: [data, governance, reliability]
---

# Idempotency (idempotency keys)

**MUST** accept a client-supplied idempotency key on non-idempotent operations and deduplicate replays before executing side effects.

**Why:** A retried charge or webhook without deduplication bills the customer twice and corrupts state no rollback cleanly undoes; retried requests, network timeouts, and scripted replays trigger refund cascades that erode customer trust.

**Detect:** Check POST endpoints for `Idempotency-Key` handling, `idempotency_key` unique constraint, dedupe cache; grep payment API routes and migration files for `dedupe`. Also check: [at-least-once-delivery] grep for `ack` after processing, `auto_ack=True`, missing idempotency keys, `at_least_once`, unguarded side effects in consumers.; [exactly-once-semantics] grep for `exactly_once`, `isolation.level=read_committed`, `transactional.id`, then verify no non-transactional side effects (HTTP calls, DB writes) inside the transaction.

**References:** Stripe Idempotent Requests, draft-ietf-httpapi-idempotency-key-header, CWE-837, AWS REL11-BP08
