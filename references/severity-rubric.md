# Severity rubric

Assign severity using the criteria below. Apply them consistently across
categories; when two factors disagree, the higher severity wins. Severity
reflects the *finding in this codebase*, not the abstract issue.

## Critical
Actively exploitable as written, or guarantees catastrophic loss.
- Unauthenticated remote code execution, authentication bypass, or admin
  takeover
- Live secret exposed in a public repository or artifact (verified reachable)
- Direct money movement or data destruction without authorization
- Payment integrity broken (for example, client-controlled amounts accepted)

Summary: an exploit exists or is trivially buildable from the code you read.

## High
Serious exposure that requires some precondition (valid account, user
interaction, or internal network position) but has large blast radius.
- SQL injection, SSRF, or IDOR on authenticated-but-underprotected endpoints
- Privilege escalation between roles or tenants
- Missing authorization on bulk-data or admin routes
- Weak cryptography protecting real data (MD5 passwords, ECB, or no salt)

Summary: requires a precondition and creates wide impact.

## Medium
Real weakness with contained blast radius, or defense-in-depth failure where
another control currently limits impact.
- Missing rate limit on a sensitive-but-narrow endpoint
- CSRF on state-changing forms (same-site cookies partially mitigate)
- Verbose errors leaking internals useful for attack planning
- Missing security headers with a concrete, reachable abuse case

Summary: contained impact, or currently mitigated by another control.

## Low
Hygiene and hardening gaps with no direct exploit path identified.
- Missing best-practice configuration with no demonstrated abuse
- Theoretical timing side channels on non-secret comparisons
- Stale dependencies with no reachable vulnerable code path

Summary: no exploit path identified, but the gap is real.

## Modifiers
- **Keyword level raises, never lowers:** a violated `MUST` floors at high
  unless the concern is contained (then medium). A violated `SHOULD` caps at
  medium unless it independently meets Critical or High criteria.
- **Data sensitivity raises one level** when the affected data is PII,
  credentials, payment, or health data.
- **Exposure raises one level** when the surface is internet-facing rather than
  internal-only.
- **Evidence gates severity:** without `file:line` evidence, record the finding
  as `needs-human` instead of guessing a severity.
- `not-applicable` and `pass` carry no severity.

## Verdict gates

Map the finding set to a release verdict in the report:

- **BLOCK** — any `critical` finding open.
- **SHIP-WITH-CONDITIONS** — any `high` finding open, or `needs-human` on
  authentication, authorization, payments, secrets, or database paths.
  Conditions MUST be explicit, owned, and dated.
- **SHIP** — no open critical or high findings; remaining medium and low
  findings are listed as backlog items.

The verdict is advisory for the reviewer's process, not an automated merge
gate — but the report MUST state one so the review produces a decision, not
just a list.
