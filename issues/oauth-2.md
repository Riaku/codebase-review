---
categories: [authentication]
domains: [backend]
---

# OAuth 2.0

**MUST** validate the `state` parameter on every authorization callback and require PKCE (`S256`, never `plain`) for all clients, including confidential clients.

**Why:** Missing state/PKCE enables CSRF and authorization-code injection/interception, letting an attacker bind a victim's code to their own session.

**Detect:** grep callback handlers for absent `state` checks, `response_type=token`, `code_challenge_method=plain`, or missing `code_verifier`/`code_challenge` in auth URL construction.

**References:** OWASP A01:2021, CWE-352, RFC 6749 §10.12, RFC 9700 §2.1/§4.7
