---
categories: [authentication]
domains: [backend]
---

# Brute Force Protection

**MUST** rate-limit repeated failed authentication attempts per credential and source (IP/device) with exponential backoff, without disabling a known account on username alone.

**Why:** Without throttling, automated credential-stuffing and dictionary attacks can try millions of passwords unimpeded; account-only lockout hands attackers a denial-of-service switch against known users.

**Detect:** grep login and OTP endpoints for missing `rate_limit`, `attempt_count`, or backoff on 401 responses, or account-lock logic keyed on `username`/`email` alone. Also check: [device-scoped-rate-limiting] Login and OTP handlers that lock or disable the account after N failures, keyed on `username`/`email` alone.

**References:** OWASP API2:2023 Broken Authentication, OWASP A07:2021, CWE-307, NIST SP 800-63B §5.2.2, CIS Control 6.2
