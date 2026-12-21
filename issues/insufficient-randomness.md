---
categories: [authentication, secrets-crypto]
domains: [backend]
---

# Insufficient Randomness for Tokens and IDs

**MUST** generate session tokens, password resets, API keys, and invite codes from a cryptographically secure RNG (`secrets`, `crypto.randomBytes`, `SecureRandom`), never `random`/`Math.random`/sequential IDs.

**Why:** Predictable randomness lets attackers guess reset links and session tokens, taking over accounts without ever touching the password.

**Detect:** `Math.random()`, Python `random.` for tokens, `uuid1`/sequential IDs in auth flows, `rand()` in token generation code. Also check: [token-entropy-lifetime-budget] grep token generation and its TTL side by side (`secrets.token_hex(8)`, `uuid1`, `random`) against `expires_in`, `max_age`, and session timeout config.

**References:** OWASP ASVS V3.2.2, CWE-330, NIST SP 800-90A
