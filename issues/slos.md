---
categories: [sre-incidents]
domains: [reliability]
---

# SLOs

**MUST** define measurable service level indicators with explicit error targets, wired to live dashboards.

**Why:** An unmeasured SLO is a guess; teams cannot tell degradation from noise until customers file tickets.

**Detect:** `slo:`/`sli:` in config, burn-rate alerts in Prometheus rules, absence of latency/availability metrics, dashboard-less target docs. Also check: [error-budgets] `error_budget` in SLO config, multi-window multi-burn-rate alert thresholds, no freeze policy on exhaustion.

**References:** Google SRE Workbook (SLO chapter), Prometheus recording rules, ISO 20000
