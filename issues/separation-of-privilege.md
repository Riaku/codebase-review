---
categories: [authorization-access-control]
domains: [backend]
---

# Separation of Privilege

**MUST** require two independent conditions, such as a permission plus a second approval or factor, before any destructive or high-value operation.

**Why:** A single check that is buggy, phished, or over-granted hands over the whole operation; independent conditions fail independently.

**Detect:** grep destructive handlers (`delete`, `transfer`, `refund`, `role`, `key`) guarded only by one `is_admin`/`has_role` call, with no approval or step-up call nearby. Also check: [dual-approval-irreversible] trace the approval workflow and confirm no single identity can complete both the request and the release step.; [dual-control-high-impact-ops] List destructive operations (data deletion, payouts, production deploy, key rotation) and check each demands a second approver distinct from the requester.; [irreversible-action-conditions] judgment: the authorization flow for the destructive action — count the independent conditions and their sources; [duty-conflict-matrix] dump each role's permission set — `kubectl get clusterrole -o yaml`, an IAM policy JSON, `role_table_grants` in PostgreSQL — and flag any role holding both halves of a pair: `payment:create` with `payment:approve`,...

**References:** Saltzer & Schroeder, The Protection of Information in Computer Systems (1975), https://web.archive.org/web/2023/https://dl.acm.org/doi/10.1145/359545.359563
