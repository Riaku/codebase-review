# Platform hosting guides

Vendor security documentation per hosting platform and the configuration
surfaces to inspect on each. Re-verify vendor URLs before citing them in
external documentation.

## Cloudflare
- [Cloudflare security fundamentals](https://developers.cloudflare.com/fundamentals/)
- [Cloudflare WAF and managed rulesets](https://developers.cloudflare.com/waf/)
- [Cloudflare Zero Trust access](https://developers.cloudflare.com/cloudflare-one/)
- [Cloudflare Pages](https://developers.cloudflare.com/pages/)
- **Review surfaces:** `_headers` and `_redirects` files, WAF rule exceptions,
  Bot Fight Mode, Turnstile keys, TLS mode (Full versus Full (strict) versus
  Flexible), cache rules bypassing authentication paths, Pages production and
  preview branch controls, and DNS records for takeover.

## Vercel
- [Vercel security documentation](https://vercel.com/docs/security)
- **Review surfaces:** environment variable scoping (production versus
  preview — the `VERCEL_PROTECTION_BYPASS_*` leak class), Deployment
  Protection and Vercel Authentication, `x-vercel-protection-bypass` header
  handling, preview URL exposure of staging environment variables, firewall
  rules, and team role grants.

## GitHub Pages
- [GitHub Pages hardening guide](https://docs.github.com/en/pages/getting-started-with-github-pages)
- [GitHub code security documentation](https://docs.github.com/en/code-security)
- **Review surfaces:** custom-domain DNS takeover of deleted repositories,
  `enforce_https`, Actions deploy permissions (`GITHUB_TOKEN` scopes),
  Pages source repository visibility versus published content, and secrets in
  Actions workflows that deploy Pages.

## Fly.io
- [Fly.io security documentation](https://fly.io/docs/security/)
- **Review surfaces:** private-network-only backends versus public services,
  `internal_port` exposure, secrets via `fly secrets` versus environment
  variables in `fly.toml`, machine restart policy, and 6PN design assumptions.

## Azure
- [Azure security fundamentals](https://learn.microsoft.com/en-us/azure/security/fundamentals/overview)
- [Azure Well-Architected security pillar](https://learn.microsoft.com/en-us/azure/well-architected/security/)
- **Review surfaces:** NSG rules versus private endpoints, Managed Identity
  versus connection strings, Key Vault access policies, App Service
  authentication versus application-level authentication, and Entra ID role
  assignments.

## Google Cloud
- [Google Cloud Architecture Framework security pillar](https://cloud.google.com/architecture/framework/security)
- **Review surfaces:** IAM principal versus service-account sprawl, VPC Service
  Controls perimeters, Cloud Run `--allow-unauthenticated`, Secret Manager
  versus environment variable literals, firewall rule inheritance, and
  Organization Policy constraints.

## AWS
- [AWS Well-Architected security pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html)
- [AWS security documentation](https://docs.aws.amazon.com/security/)
- **Review surfaces:** Inspect these alongside the
  [cloud-network](../categories/cloud-network.md) category and the
  [cloud-iam-privilege-escalation](../issues/cloud-iam-privilege-escalation.md)
  and
  [management-plane-activity-alerting](../issues/management-plane-activity-alerting.md)
  items.

## Usage in reviews
When triage detects a hosting platform (for example, CNAME or DNS records,
`vercel.json`, `fly.toml`, `_headers`, or workflow deploy steps), inspect those
configuration files and consult the matching section of this guide alongside
the existing [cloud-network](../categories/cloud-network.md),
[deployment-release](../categories/deployment-release.md), and
[cicd-pipeline-security](../categories/cicd-pipeline-security.md) categories.
