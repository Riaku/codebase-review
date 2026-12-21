---
categories: [compliance-privacy]
domains: [governance]
---

# Data Classification & Labeling (PII/confidential tagged at rest and in pipelines)

**SHOULD** tag PII and confidential data at creation and carry labels through storage and ETL so downstream controls act on them.

**Why:** Ungoverned data spreads into logs, analytics, and backups unnoticed, turning a small leak into a regulatory breach.

**Detect:** grep `data_classification`, `pii_tagging`, Macie sensitive-data jobs, dbt `pii: true` tags. Also check: [personal-data-inventory] grep schema, migrations, and integration clients for personal-data columns (`email`, `phone`, `address`, `dob`, `ip_address`, national ids) and for outbound processors; compare each against the inventory artifact...; [pii-propagation-warehouse-lineage] review lineage tooling (OpenLineage, dbt lineage, DataHub/Collibra) for PII-tagged datasets; sample staging/mart tables for unclassified columns containing emails/ids; check export destinations inherit classification.

**References:** NIST SP 800-122, GDPR Art. 4/32
