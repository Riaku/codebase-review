# OWASP coverage map

This map records which checklist items cover each control across the OWASP lists
this skill tracks, and at what keyword strength. Judge coverage by
**obligation** — what an item's statement requires — rather than by citation
strings in its `**References:**` line, which can drift across imports or attach
to the wrong item. A control has coverage when at least one item states an
obligation that prevents it, and stronger coverage when multiple items span the
rule, the test that proves it, and the detection that catches it in production.

Versions tracked: **OWASP Top 10 (2021)**, **OWASP API Security Top 10 (2023)**,
and **OWASP Top 10 for LLM Applications (2025)**.

## OWASP Top 10 (2021)

### A01:2021 Broken Access Control — MUST

`authorization-default-deny` · `idor` · `api-gateway-missing-authorizers` · `composed-path-tenant-isolation` · `csrf`

### A02:2021 Cryptographic Failures — MUST

`encryption-at-rest` · `jwt-algorithm-confusion` · `bcrypt-argon2` · `hsts`

### A03:2021 Injection — MUST

`sql-injection` · `xss` · `os-command-injection` · `path-traversal` · `server-side-template-injection` · `nosql-injection` · `ldap-injection` · `crlf-header-injection` · `log-injection`

### A04:2021 Insecure Design — MUST

`fail-secure-configuration` · `business-logic-bypass`

Code-level items enforce fail-secure defaults and business-logic invariants; process-only design activities (such as threat modeling and abuse cases) sit outside static codebase scope.

### A05:2021 Security Misconfiguration — MUST

`sensitive-endpoint-exposure` · `security-headers` · `cors` · `content-security-policy` · `open-directory-listing`

### A06:2021 Vulnerable and Outdated Components — MUST

`dependency-vulnerabilities` · `lockfiles` · `image-scanning` · `sbom-generation` · `patch-management-sla` · `end-of-support-components`

### A07:2021 Identification and Authentication Failures — MUST

`account-enumeration` · `brute-force-protection` · `breached-password-blocklist` · `account-recovery-security` · `jwt-audience-issuer-validation`

### A08:2021 Software and Data Integrity Failures — MUST

`insecure-deserialization` · `dependency-confusion` · `artifact-integrity-verification` · `build-provenance-attestation` · `ci-action-pinning` · `subresource-integrity`

These items cover both application-layer integrity (deserialization and dependency confusion) and build or artifact integrity (provenance, signing, action pinning, and subresource integrity).

### A09:2021 Security Logging and Monitoring Failures — MUST

`audit-logs` · `k8s-api-audit-logging` · `management-plane-activity-alerting` · `runtime-threat-detection` · `object-level-data-access-logging`

These items cover primary security logging, cluster audit trails, management-plane alerting, runtime threat detection, and object-level data access logging.

### A10:2021 Server-Side Request Forgery — MUST

`ssrf` · `egress-control` · `metadata-endpoint-credential-theft` · `dns-rebinding`

## OWASP API Security Top 10 (2023)

### API1:2023 Broken Object Level Authorization — MUST

`idor` · `spec-derived-bola-tests` · `tenant-id-spoofing-api-boundary`

### API2:2023 Broken Authentication — MUST

`mfa` · `brute-force-protection` · `jwt-expiry` · `session-fixation` · `account-enumeration`

Coverage spans the JWT, session, and credential items rather than sitting in a single authentication rule.

### API3:2023 Broken Object Property Level Authorization — MUST

`excessive-data-exposure` · `mass-assignment`

### API4:2023 Unrestricted Resource Consumption — MUST

`rate-limiting` · `cost-based-rate-limiting` · `request-size-limits` · `per-request-resource-budgets` · `parser-resource-limits` · `cursor-based-pagination`

### API5:2023 Broken Function Level Authorization — MUST

`api-gateway-missing-authorizers` · `rbac` · `http-method-semantics`

Route-level default-deny enforcement in `api-gateway-missing-authorizers`, together with RBAC and HTTP method semantics, enforces this control.

### API6:2023 Unrestricted Access to Sensitive Business Flows — MUST

`business-logic-bypass` · `bot-protection` · `push-bombing-defense`

### API7:2023 Server Side Request Forgery — MUST

`ssrf` · `dns-rebinding` · `metadata-endpoint-credential-theft`

### API8:2023 Security Misconfiguration — MUST

`cors` · `security-headers` · `sensitive-endpoint-exposure` · `generic-error-responses`

### API9:2023 Improper Inventory Management — MUST

`openapi-specs` · `contract-testing`

### API10:2023 Unsafe Consumption of APIs — MUST

`third-party-response-validation` · `webhook-signature-verification`

## OWASP Top 10 for LLM Applications (2025)

### LLM01:2025 Prompt Injection — MUST

`prompt-injection` · `tool-argument-injection` · `evals`

### LLM02:2025 Sensitive Information Disclosure — MUST

`llm-api-pii-redaction` · `training-data-trust-boundary` · `embedding-inversion-vector-stores`

### LLM03:2025 Supply Chain — MUST

`model-artifact-integrity` · `mcp-plugin-trust` · `model-version-pinning`

Artifact integrity and version pinning cover substitution and tampering, rather than a dedicated rule for backdoored model weights.

### LLM04:2025 Data and Model Poisoning — MUST

`training-data-trust-boundary` · `rag-poisoning`

### LLM05:2025 Improper Output Handling — MUST

`llm-output-untrusted`

### LLM06:2025 Excessive Agency — MUST

`agent-tool-authorization` · `agent-hitl-approval` · `unattended-agent-automation-governance`

### LLM07:2025 System Prompt Leakage — SHOULD

`system-prompt-extraction`

Currently covered only at SHOULD strength: `system-prompt-extraction` governs what you can place in a prompt, not whether the system treats the prompt itself as confidential.

### LLM08:2025 Vector and Embedding Weaknesses — MUST

`vector-retrieval-authorization` · `embedding-inversion-vector-stores` · `rag-poisoning`

These items pair retrieval-time authorization (`vector-retrieval-authorization`) with embedding-inversion and RAG-poisoning defenses.

### LLM09:2025 Misinformation — MUST

`llm-answer-grounding`

`llm-answer-grounding` requires withholding ungrounded user-facing claims; `agent-hitl-approval` separately covers human sign-off before irreversible agent actions.

### LLM10:2025 Unbounded Consumption — MUST

`llm-denial-of-wallet` · `context-windows`

These items enforce spend and context limits in code; inference-API model extraction throttling is an operational gateway control outside static codebase scope.

## Soft spots

- **A06 fixed versions.** `dependency-vulnerabilities` requires scanning and
  `patch-management-sla` bounds time to fix, but no item binds a resolved
  lockfile version to an advisory's `Fixed in` field or forbids pinning a
  below-fix version of a known-vulnerable package.
- **LLM07 system prompt confidentiality.** Currently covered only at SHOULD
  strength via `system-prompt-extraction`, which governs prompt contents. If a
  deployment treats the system prompt as a sensitive asset (routing rules, guard
  logic, or tenant configuration), no item requires it to survive disclosure.
- **LLM03 weights.** Provenance and pinning catch substitution, but only
  evaluation catches a backdoored first-party fine-tune, and no item requires
  adversarial evaluation of a model before promotion.
- **API inventory.** `openapi-specs` and `contract-testing` cover the declared
  surface; no item in the catalog enumerates shadow endpoints omitted from a
  specification.

## Maintaining this map

When you add, rename, or split an item, update its control line here in the same
change — a stale slug breaks this map, and `scripts/check_generated.py` does not
check it. Re-audit a list by reading each item's statement against the control
definition; do not audit by grepping `References`, because inherited or
misattached citations do not guarantee obligation coverage.
