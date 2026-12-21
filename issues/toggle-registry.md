---
categories: [deployment-release]
domains: [infrastructure]
---

# Toggle Registry

**MUST** declare every flippable setting in one registry that names its key, its default, and its owner.

**Why:** A toggle that exists only at its call site cannot be found, audited, or retired, so the flip surface grows until nobody can answer what this deploy is allowed to change.

**Detect:** diff the feature-flag registry against flag-SDK call sites (`isEnabled(`, `variation(`, `getBooleanValue(`, `featureFlag`, `FEATURE_`/`FF_` keys); report any flag key read in code but absent from the registry, any registry entry with no reader, and any hardcoded fallback default outside the registry. Also check: [stale-flag-expiry-policy] grep flag definitions for expiry/owner metadata; count flags older than N months without cleanup; check flag service (LaunchDarkly/Unleash) for stale-flag reports and kill dates.

**References:** Feature toggles (Fowler), https://martinfowler.com/articles/feature-toggles.html, OpenFeature specification, https://openfeature.dev/docs/reference/intro, The Twelve-Factor App, config, https://12factor.net/config
