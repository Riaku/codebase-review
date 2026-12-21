# government-compliance

Hardening baselines and regulatory regimes (such as CIS, STIG, FedRAMP, and NIST).

## Detection signals

- `compliance/` directory or FedRAMP, STIG, CIS, ITAR, or CUI mentions in docs
- kube-bench, Lynis, Trivy misconfiguration checks, SCAP tooling configurations
- Government or defense customer contracts, or data marked CUI or ITAR

## Stack quick-map

- Any of the above → hardening-benchmarks, regulatory-frameworks
- Federal cloud intent → regulatory-frameworks (FedRAMP, NIST 800-53)
- Health data → regulatory-frameworks (HIPAA), compliance-privacy
