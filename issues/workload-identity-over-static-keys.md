---
categories: [cicd-pipeline-security, secrets-crypto]
domains: [infrastructure]
---

# Workload Identity Over Static Keys

**MUST** authenticate cloud workloads and CI deploy jobs with short-lived workload identity federation (OIDC, IRSA, Managed Identity) instead of static IAM or service-account keys.

**Why:** Long-lived cloud access keys and JSON keyfiles routinely leak via logs, CI artifacts, or developer laptops and stay valid until manually rotated.

**Detect:** Grep Terraform/IaC for `aws_iam_access_key`, `google_service_account_key`, `azuread_service_principal_password`, or `azuread_application_password`; grep `.github/workflows/*.yml` and CI configs for `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, or `GOOGLE_CREDENTIALS` where OIDC (`id-token: write`, `role-to-assume`, `workload_identity_provider`) is supported.

**References:** OWASP Non-Human Identities Top 10 (NHI6, NHI7), OWASP Top 10 CI/CD Security Risks (CICD-SEC-6), CWE-798
