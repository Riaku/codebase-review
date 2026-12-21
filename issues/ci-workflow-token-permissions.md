---
categories: [cicd-pipeline-security]
domains: [infrastructure]
---

# CI Workflow Token Permissions

**MUST** declare minimal, job-scoped CI workflow token permissions (top-level `permissions: {}` or `read-all`, never `write-all`) and restrict `CI_JOB_TOKEN` scope.

**Why:** Ambient write permissions on `GITHUB_TOKEN` or `CI_JOB_TOKEN` let any compromised build step or third-party action push commits, forge releases, or publish packages.

**Detect:** Inspect `.github/workflows/*.yml` for missing top-level `permissions:` blocks, `permissions: write-all`, or workflow-wide `contents: write` / `packages: write` / `id-token: write` that belong on a single job; check `.gitlab-ci.yml` for unrestricted `CI_JOB_TOKEN` access.

**References:** OWASP Top 10 CI/CD Security Risks (CICD-SEC-2, CICD-SEC-5), OpenSSF Scorecard Token-Permissions, zizmor excessive-permissions, CWE-250
