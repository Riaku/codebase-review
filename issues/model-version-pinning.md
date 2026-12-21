---
categories: [ai-llm, supply-chain]
domains: [governance]
---

# Model Version Pinning

**MUST** pin exact model versions or digests rather than floating aliases like gpt-4 or latest in production configs.

**Why:** Silent upstream model swaps change safety behavior and data-handling guarantees without any code review.

**Detect:** grep model: "latest", model: gpt-4 without dated suffix; missing digest/revision fields in inference config. Also check: [ai-third-party-components] grep for unpinned model and dataset loads (`from_pretrained(`, `hf_hub_download`, dataset URLs, plugin registries) and check each appears in the component inventory with a digest.

**References:** OWASP LLM03:2025, CWE-1104, NIST AI RMF MANAGE
