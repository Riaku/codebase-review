# Sources & Attribution

The principal sources behind this corpus, and what each contributed. This list
is deliberately **not** exhaustive: every item carries its own `References:`
line, and those per-item citations are the authoritative record of what
supports a specific rule — together they reach more sources than are listed
here. Credit for the seed list and the taxonomy's shape comes first.

## Sources

| Source | Contributed |
|---|---|
| Original 250-item checklist by **@ghumare64 (Sahil Ghumare)** — https://x.com/ghumare64/status/2111332908657148356 | Seed list; the taxonomy's foundation |
| **Arjay McCandless — System Design Cheat Sheet** (ArjayTheDev) | CQRS, reliability patterns, long-running jobs, real-time data, write-scaling items |
| **Arjay McCandless — The Ultimate System Design Playbook** — https://www.arjaythedev.com/pdfs/system-design-guide.pdf | v11: sticky sessions, priority queues/HOL blocking, durability ack policy |
| https://github.com/100Psycho007/awesome-cybersecurity-for-developers | v7 mining pass |
| https://docs.github.com/en/code-security | v7: push protection (in `secret-scanning`), SARIF standardization (in `linting-static-analysis`), malware alerts (in `dependency-vulnerabilities`) |
| https://github.com/jassics/security-study-plan | v7 mining pass |
| https://www.okta.com (Auth0) — Essential Practices for Securing AI-Generated Code whitepaper | AI-generated-code review posture; full-stack and CI/CD security checklist alignment |
| OWASP Secure Product Design Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/Secure_Product_Design_Cheat_Sheet.html | v12: fail-secure configuration |
| MITRE ATT&CK — https://attack.mitre.org/ (Cloud matrix: https://attack.mitre.org/matrices/enterprise/cloud/) | `references/mitre-attack.md`: tactic→issue mapping for detection tagging and coverage review |
| https://github.com/dronezzzko/software-development-best-practices | Cross-references confirming guide coverage (API/security/language guides cited across SOURCES) |

## Guide/framework sources

| Source | Contributed |
|---|---|
| OWASP ASVS | app-sec item wording |
| OWASP Top 10 (2021) — https://owasp.org/Top10/ | web control anchors; per-control carriers in `references/owasp-top10-map.md` |
| OWASP API Security Top 10 (2023) — https://owasp.org/API-Security/editions/2023/en/0x11-t10/ | API-specific control anchors |
| OWASP Top 10 for LLM Applications (2025) — https://genai.owasp.org/llm-top-10/ | LLM, RAG and agent control anchors |
| OWASP Top 10 for Agentic Applications & AI Agent Security Cheat Sheet — https://genai.owasp.org/ | agentic tool authz, memory isolation, loop bounds, HITL approval |
| OWASP Top 10 CI/CD Security Risks — https://owasp.org/www-project-top-10-ci-cd-security-risks/ | pipeline flow control, workflow token permissions, credential scoping, artifact integrity |
| OWASP Non-Human Identities (NHI) Top 10 — https://owasp.org/www-project-non-human-identities-top-10/ | workload identity federation, service-account scoping, credential lifecycle |
| OWASP Kubernetes Top 10 & NSA/CISA Kubernetes Hardening Guide — https://owasp.org/www-project-kubernetes-top-ten/ | K8s pod security, RBAC, admission policies, secrets, network segmentation |
| OWASP MASVS & MASTG — https://mas.owasp.org/ | mobile storage, backup exclusion, crypto, auth, IPC, and tamper-resilience rules |
| OWASP WSTG | detect-methodology; conf/athz items |
| OWASP Cheat Sheet Series | prescriptive wording across items |
| MITRE CWE — https://cwe.mitre.org/ | weakness taxonomy; per-item CWE references |
| NIST SP 800-53 Rev 5 — https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final | control references for access control, audit, integrity and crypto items |
| NIST SP 800-63B (Digital Identity Guidelines) — https://pages.nist.gov/800-63-3/sp800-63b.html | password blocklists, MFA, session lifetime, and recovery rules |
| NIST SP 800-218 (SSDF) — https://csrc.nist.gov/Projects/ssdf | secure build, review, testing, and supply-chain practices |
| NIST SP 800-161r1 | supply-chain risk management |
| IETF RFC 9700 (OAuth 2.0 Security Best Current Practice) — https://datatracker.ietf.org/doc/html/rfc9700 | PKCE for all clients, exact redirect URIs, mix-up defense, token rotation |
| Mozilla Web Security Guidelines & Server-Side TLS — https://infosec.mozilla.org/guidelines/web_security | TLS profiles, HSTS, headers, cookies, and plaintext refusal |
| SEI CERT Coding Standards (C, C++, Java) — https://wiki.sei.cmu.edu/confluence/display/seccode | memory safety, integer overflow, concurrency, format strings, and FFI rules |
| CIS Benchmarks / CIS Controls — https://www.cisecurity.org/cis-benchmarks | host and platform hardening baselines |
| PCI DSS v4.0 — https://www.pcisecuritystandards.org/ | payment-card scope, storage and transmission rules |
| GDPR — https://gdpr-info.eu/ | privacy items: purpose limitation, data minimisation, retention |
| SANS Top 25 Most Dangerous Software Errors | correctness-pitfalls severity weighting |
| SLSA (slsa.dev) | build provenance, hermetic builds |
| OpenSSF (Scorecard & Concise Guide for Developing More Secure Software) — https://openssf.org/ | repo-hygiene, dependency, and build-security items |
| MITRE ATT&CK (incl. Cloud matrix) | container escape, cloud/Kubernetes privilege escalation, runtime threat detection |
| AWS Well-Architected Security Pillar | cloud-network / deployment items |
| Google SRE Book & SRE Workbook — https://sre.google/books/ | reliability, overload/backpressure, probes, SLOs, and safe rollouts |
| Salesforce policy_sentry | IAM least-privilege, dangerous-policy items |
| Prowler | CSPM detect patterns |
| open-guides/og-aws | backup/ops gotchas |
| danluu post-mortem collection (github.com/danluu/post-mortems) | incident-review items |
| CNCF Cloud Native Security Whitepaper (cncf/tag-security) | lifecycle-domain framing |
| Google Search Central + web.dev (CWV, Lighthouse docs) | seo-web-quality category |
| Vendor platform docs (Cloudflare, Vercel, GitHub Pages, Fly.io, Azure, GCP) | `references/platform-hosting.md` surfaces |

## Pattern sources

| Source | Contributed |
|---|---|
| Matt Pocock's `grilling` skill — https://github.com/mattpocock/skills (skills/productivity/grilling) | `references/tree-traversal.md` frontier/rounds model |
| Agent Skills specification — https://agentskills.io/specification | repo structure, progressive disclosure |
| QA of Code guidance (Best Practice and Impact) — https://best-practice-and-impact.github.io/qa-of-code-guidance/ | v14: notebook/session leakage, data versioning, raw-data immutability, config-example drift, test determinism, self-generated goldens |
| Google developer documentation style guide — https://developers.google.com/style | documentation-quality category: README content (`runnable-readme`) |
| RFC 2119 / RFC 8174 (BCP 14) — https://www.rfc-editor.org/rfc/rfc2119.txt, https://www.rfc-editor.org/rfc/rfc8174.txt | the skill's own normative wording standard |
| Anthropic Claude Code best practices — https://www.anthropic.com/engineering/claude-code-best-practices | v15: hooks-vs-advisory, instruction-file bloat |
| Cursor docs (rules / agent security / Bugbot / cloud agents) — https://cursor.com/docs | v15: sandbox/run-modes, neutral-status trap, base-branch review config, .cursorignore |
| GitHub Copilot docs (code review / custom instructions / agent risks / rubber-duck) — https://docs.github.com/en/copilot | v15: automations governance, instruction-file guidance |
| DeepSeek harness docs — https://deepseek-harness.github.io/deepseek-harness/en/guide/github-review | v15: webhook trust separation, repo-cannot-set-proxy fail-closed pattern |
| Gemini Code Assist style guide & docs — https://cloud.google.com/gemini/docs/code-review/style-guide | review-category framing; .aiexclude exclusion pattern |
| OpenAI Codex security docs — https://developers.openai.com/codex/agent-approvals-security.md | v15: sandbox×approval matrix, egress domain rules |
| Amazon Q Developer docs (code reviews / severity / MCP security) — https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/code-reviews.md | six review classes; CVSS×access×effort severity matrix; MCP trust principles |
| 12-Factor App — https://12factor.net/ | v16: twelve-factor-apps, build-release-run-separation, logs-as-event-streams |
| Martin Fowler — Microservices (Decentralized Data Management) — https://martinfowler.com/articles/microservices.html | v16: database-per-service |
| Catio — Architecture as Code — https://www.catio.tech/blog/architecture-as-code | v16: module-boundary-integrity (architecture fitness functions per Ford/Parsons/Kua, Building Evolutionary Architectures) |
| aquasecurity/trivy-checks — https://github.com/aquasecurity/trivy-checks | v17: management-plane-activity-alerting, object-level-data-access-logging, dedicated-service-accounts, secrets-in-launch-payloads (mined from 1,103 Rego checks / 995 AVD docs; bulk of remaining checks mapped to existing generic items) |
| ImLunaHey/project-standards — https://github.com/ImLunaHey/project-standards | v22: client-bundle secret exposure, pinned toolchain versions, coverage-exclusion gaming (the portable slice of a stack-opinionated standards repo; stack preferences rejected) |
