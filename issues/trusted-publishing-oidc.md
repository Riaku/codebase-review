---
categories: [supply-chain]
domains: [infrastructure]
---

# Tokenless Artifact Publishing

**SHOULD** publish artifacts through short-lived federated identity instead of long-lived registry API tokens stored in CI.

**Why:** A publish token is stealable, rarely rotated, and usually scoped wider than one release; a federated identity exists only for the job.

**Detect:** grep NPM_TOKEN, PYPI_API_TOKEN, or CARGO_REGISTRY_TOKEN secrets in publish workflows; expect id-token: write instead. Also check: [publishing-credential-protection] grep CI and repository config for `NPM_TOKEN`, `TWINE_PASSWORD`, `CARGO_REGISTRY_TOKEN`, and long-lived registry tokens; check that publishing runs from a protected environment with short-lived or trusted-publisher...

**References:** zizmor, https://github.com/zizmorcore/zizmor
