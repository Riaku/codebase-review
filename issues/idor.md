---
categories: [web-api-security]
domains: [backend]
---

# IDOR

**MUST** Verify the authenticated principal may access every object referenced by a request identifier.

**Why:** Trusting client-supplied IDs lets anyone alter a number to read others' records.

**Detect:** `params['id']` in queries with no ownership filter or policy check; `get_object` without permissions. Also check: [object-authz-beyond-spec] list endpoints declared in the spec, then grep their handlers for an ownership or policy check on the referenced object.; [complete-mediation-chokepoint] grep handlers that fetch a record (`findById(`, `get_object_or_404(`, raw `SELECT`) with no `authorize(`, `can(`, or policy call in the same function.

**References:** OWASP API1:2023 Broken Object Level Authorization, OWASP A01:2021, CWE-639, OWASP Testing Guide IDOR
