---
categories: [messaging-async, observability]
domains: [data, reliability]
---

# Queue Depth and Consumer Lag Alerting

**MUST** page on queue depth and consumer lag thresholds so stalled processing is caught before data is lost or SLAs break.

**Why:** A stalled consumer (often from a poison message or credential expiry) silently accumulates backlog until the broker fills and producers block or messages drop.

**Detect:** grep alert rules for `rabbitmq_queue_messages_ready`, `kafka_consumergroup_lag`, `sqs ApproxAgeOfOldestMessage`; flag queues with no lag alert. Also check: [job-age-slo] grep dashboards/alerts for `oldest_job_age`, `job_age_seconds`, `head_of_line_blocking`; absence of max-age alerts alongside queue-depth alerts.

**References:** AWS SQS monitoring guide, RED/USE method, CWE-770, Google SRE Workbook
