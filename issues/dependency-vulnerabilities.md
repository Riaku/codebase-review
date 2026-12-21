---
categories: [supply-chain]
domains: [infrastructure]
---

# Dependency Vulnerabilities

**MUST** scan third-party libraries against a current advisory database (OSV/GHSA) in CI and fail builds on critical or high findings.

**Why:** Unpatched library CVEs are the most common entry point for remote code execution and data breaches.

**Detect:** `requirements.txt`, `package-lock.json`, `go.mod`; run `pip-audit`, `npm audit`, `govulncheck`; grep `.github/workflows` for `osv-scanner`. Also check: [dependency-delta-gating] osv-scanner --lockfile=- <(git diff origin/main -- package-lock.json) or an equivalent scan of base versus head lockfiles in the PR job; [reachability-aware-dependency-alerts] `govulncheck ./...` or `osv-scanner --call-analysis=all` compared against a version-only scan.; [malware-alerts] Dependabot/Renovate security alerts enabled in repo settings; `npm audit --audit-level=moderate`; subscribed to GitHub security advisories for owned packages.

**References:** OWASP A06:2021, CWE-1104, OSV.dev
