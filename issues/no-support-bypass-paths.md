---
categories: [authorization-access-control]
domains: [backend]
---

# No Support Bypass Paths

**MUST NOT** let support, impersonation, or convenience features skip authorization, MFA, or audit logging; treat every such path as privileged.

**Why:** A support backdoor is a documented attack primitive, and 'temporary' bypasses outlive the incident that justified them.

**Detect:** grep `impersonat`, `login_as`, `sudo`, `skip_auth`, `as_user`, and support-role branches that sit above the policy check. Also check: [staff-data-access-oversight] grep support, admin, and impersonation handlers for `is_staff` and `is_superuser` branches that query customer models with no approval, expiry, or audit call nearby; check whether admin list and detail views emit a...

**References:** Saltzer & Schroeder, The Protection of Information in Computer Systems, https://web.mit.edu/Saltzer/www/publications/protection/
