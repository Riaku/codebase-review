# MITRE ATT&CK reference

Framework: [MITRE ATT&CK](https://attack.mitre.org/) (Enterprise matrix and
[Cloud matrix](https://attack.mitre.org/matrices/enterprise/cloud/)).

This skill uses ATT&CK as its adversary-behavior backbone. Detection and
threat-hunting items map findings to tactic IDs for SIEM correlation and
coverage review.

## Tactic-to-item mapping

| ATT&CK tactic | Checklist issues |
|---|---|
| Initial Access (TA0001) | [firewalls](../issues/firewalls.md), [dependency-vulnerabilities](../issues/dependency-vulnerabilities.md), [default-credentials](../issues/default-credentials.md) |
| Execution (TA0002) | [ci-workflow-script-injection](../issues/ci-workflow-script-injection.md), [os-command-injection](../issues/os-command-injection.md), [dynamic-code-evaluation](../issues/dynamic-code-evaluation.md), [tool-argument-injection](../issues/tool-argument-injection.md) |
| Persistence (TA0003) | [k8s-rbac-escalation-verbs](../issues/k8s-rbac-escalation-verbs.md), [automount-serviceaccount-token](../issues/automount-serviceaccount-token.md), [k8s-rbac-networkpolicies](../issues/k8s-rbac-networkpolicies.md) |
| Privilege Escalation (TA0004) | [server-side-authorization](../issues/server-side-authorization.md), [pod-security-standards](../issues/pod-security-standards.md), [k8s-exec-attach-root-equivalent](../issues/k8s-exec-attach-root-equivalent.md), [cloud-iam-privilege-escalation](../issues/cloud-iam-privilege-escalation.md) |
| Defense Evasion (TA0005) | [log-levels](../issues/log-levels.md), [secret-scanning](../issues/secret-scanning.md) |
| Credential Access (TA0006) | [metadata-endpoint-credential-theft](../issues/metadata-endpoint-credential-theft.md), [secrets-in-ci-logs](../issues/secrets-in-ci-logs.md), [brute-force-protection](../issues/brute-force-protection.md) |
| Discovery (TA0007) | [sensitive-endpoint-exposure](../issues/sensitive-endpoint-exposure.md), [admin-plane-separation](../issues/admin-plane-separation.md) |
| Lateral Movement (TA0008) | [cross-account-role-confused-deputy](../issues/cross-account-role-confused-deputy.md), [ssh-hardening](../issues/ssh-hardening.md) |
| Collection (TA0009) | [pii-secrets-in-app-logs](../issues/pii-secrets-in-app-logs.md), [excessive-data-exposure](../issues/excessive-data-exposure.md) |
| Command & Control (TA0011) | [egress-control](../issues/egress-control.md) |
| Exfiltration (TA0010) | [egress-control](../issues/egress-control.md) |
| Impact (TA0040) | [backups](../issues/backups.md), [dead-letter-queues](../issues/dead-letter-queues.md) |

## Usage in reviews

- Tag each detection-type finding with the technique ID it maps to
  (for example, `T1552.005 — credentials in cloud storage`) when the target
  organization runs ATT&CK-mapped SIEM content.
- Run a coverage review after each audit by counting which tactics have zero
  items exercised in the target's telemetry; use that gap list as a
  detection-roadmap artifact.
- Walk relevant tactics from the Cloud matrix during threat modeling for
  internet-facing systems.
