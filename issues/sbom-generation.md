---
categories: [supply-chain]
domains: [infrastructure]
---

# SBOM Generation & Retention (CycloneDX/SPDX per build, kept for incident response)

**MUST** generate a CycloneDX or SPDX SBOM per build and retain it long enough to answer "were we affected?" in incidents.

**Why:** Without per-build inventories, Log4Shell-style emergencies become weeks of guesswork instead of minutes of lookup.

**Detect:** grep `bom-*.json`, `cyclonedx`, `spdx`, `syft`, `cdxgen` in CI pipelines and artifact repos. Also check: [sbom-minimum-elements] grep each components[] entry for supplier, version, purl and dependencies, and for a declared scope or completeness field; [binary-composition-verification] Run `syft <image-or-binary>` and diff its package list against the SBOM generated at build time.

**References:** NTIA SBOM minimum elements, NIST SP 800-161, OWASP CycloneDX, CWE-1357
