---
name: codebase-review
description: >-
  Systematic review of a codebase for security, correctness, performance, cost
  and operational readiness using a checklist of items grouped into categories
  and domains, fanned out to parallel sub-agents. Use when asked to review a
  project for security issues, production readiness, deployment concerns,
  performance or spend, compliance posture, or a security audit.
license: MIT
metadata:
  author: codebase-review contributors
  spec: https://agentskills.io/specification
  attribution: "Full source list in SOURCES.md. Seed: 250-item list by @ghumare64 (https://x.com/ghumare64/status/2111332908657148356); system-design content from Arjay McCandless's Cheat Sheet and Ultimate System Design Playbook; expanded from OWASP/NIST/MITRE/SLSA and vendor platform guides."
---

# Codebase Review

Reviews a codebase and its deployment against the full item checklist. Each item
is a small reference file with a normative statement written in BCP 14 keywords
(**MUST / MUST NOT / SHOULD / SHOULD NOT / MAY**). Items are grouped into
categories, and categories into domains so a reviewer only loads what matches
the target's stack — a Rust backend is never shown frontend rules.

## When to Use

- "Review this repo for security issues" / "Is this production-ready?"
- Pre-launch or pre-deployment audit of a service, app, or infrastructure repo
- Periodic reliability / compliance posture check
- Don't use for: fixing one specific known vulnerability (just read that one
  [`issues/<slug>.md`](issues/) file directly), or reviewing code style alone.

## Workflow

Execute the phases below as an autonomous tree traversal — see
[`references/tree-traversal.md`](references/tree-traversal.md) for the
frontier/rounds mental model (same tree-walking shape as the `grilling` skill,
minus the interview: the frontier is evaluated against the code, not asked to a
human).

### Phase 1 — Triage

If Python 3 is available, start with a read-only triage pass to detect stack
signals, recommended domains/categories, and which optional scanners from
[`references/tooling.md`](references/tooling.md) are already on `PATH`:

```bash
python3 scripts/triage.py <repo_path>
```

Otherwise, inspect the target repo directly (manifests, frameworks, IaC,
migrations, queue/LLM/payment code), check each domain's `Detection signals` in
[`domains/`](domains/), and use its `Stack quick-map` to resolve the concrete
category list. Quick-maps are pointers, not whitelists: an item may declare a
category its domain's quick-map does not name, so also honour each selected
domain's detection signals for adjacent domains. A line reading
`+ backend categories` means every category routed by the backend domain's
quick-map.

Choose a **depth profile** (default `standard`):
- `quick` — `MUST` / `MUST NOT` items only (fast pre-merge or smoke review)
- `standard` — `MUST` / `MUST NOT` / `SHOULD` / `SHOULD NOT`
- `deep` — full corpus including `MAY`

State the selected domains, categories, depth profile, and available tools to
the user and accept overrides before dispatch.

### Phase 2 — Dispatch

Optionally run deterministic pre-checks first (zero-dependency stdlib config
checks, plus `--tools auto` to invoke already-installed read-only scanners such
as `gitleaks` or `trivy` without ever installing anything):

```bash
python3 scripts/prescan.py <repo_path> --tools auto --out bundles/prescan.jsonl
```

Then build compact, pre-deduped, chunked bundles once (gitignored, never
shipped):

```bash
python3 scripts/gen_artifacts.py \
  --categories <c1,c2,...> --depth <quick|standard|deep> \
  --compact --dedupe --max-items 30 \
  --exclude-jsonl bundles/prescan.jsonl   # omit if prescan was skipped
```

This writes `bundles/dispatch-plan.json` (mapping each chunk to its bundle path,
category manifest, and owned slugs), strips `Why:`/`References:` from bundles,
assigns multi-category items to one owner category, and splits large categories
into <=30-item chunks so sub-agents do one small read instead of forty to
ninety. (Bare `python3 scripts/gen_artifacts.py` still builds full bundles.)

For each chunk in `bundles/dispatch-plan.json`, spawn one sub-agent via your
harness's parallel-task facility (e.g. Hermes `delegate_task`, Claude Code Task
tool; sequential fallback if none). Fill
[`templates/subagent-prompt.md`](templates/subagent-prompt.md) with:
- `{category}` — the chunk's category name
- `{bundle_path}` — absolute path to the chunk's bundle file
- `{manifest_path}` — absolute path to [`categories/<category>.md`](categories/):
  the category's scope, and what a finding in it looks like
- `{repo_path}` — absolute path to the target repo

If `python3` is unavailable where the skill is installed, pass `{issues_dir}`
instead and let each sub-agent select items by frontmatter.

Launch all chunks concurrently where the harness allows.

### Phase 3 — Merge

Each sub-agent returns one JSON object per line (full object for `fail` and
`needs-human`; compact `{"slug":"...","verdict":"pass|not-applicable"}` for
non-findings). Where Python 3 is available, validate and merge deterministically:

```bash
python3 scripts/category_slugs.py --manifest bundles/dispatch-plan.json \
  --chunk <chunk-id> --check <chunk-findings.jsonl>

python3 scripts/merge_findings.py <findings/*.jsonl> bundles/prescan.jsonl \
  --manifest bundles/dispatch-plan.json \
  --repo-name <repo_name> --domains <domains> --out review-report.md
```

`merge_findings.py` enforces every rule below automatically (if Python is
unavailable, apply them by hand and render
[`templates/review-report.md`](templates/review-report.md)):

- **Coverage:** any expected slug missing from all returns MUST become a
  `needs-human` finding reading `"not reported by sub-agent"`, never a silent
  gap. Any unknown slug MUST be dropped and noted.
- **Cross-category dedupe:** when two findings cite the same `file:line`, merge
  them — keep the highest-severity / most specific slug, list the others as
  related so provenance is never lost, and count ONCE in the summary.
- **Severity conflicts:** when merged findings disagree on severity, the higher
  severity wins and the report flags the disagreement.
- **Needs-human:** include the needs-human section verbatim — never silently
  drop findings.

The findings JSONL is a transport format between agent/scripts and caller. It
MUST NOT be written into this repository or shipped with a report; the report
is Markdown.

### Phase 4 — Verdict

- Render the verdict gate (see
  [`references/severity-rubric.md`](references/severity-rubric.md)):
  **BLOCK** (any critical open) / **SHIP-WITH-CONDITIONS** (highs present
  or unresolved needs-human on critical paths) / **SHIP** (clean).

## Category Index

Each category is loaded by every domain listed — a review
selecting that domain picks the category up through its stack quick-map.

| Category | Routed by |
|---|---|
| [ai-llm](categories/ai-llm.md) | [backend](domains/backend.md), [data](domains/data.md), [governance](domains/governance.md) |
| [api-design](categories/api-design.md) | [backend](domains/backend.md) |
| [authentication](categories/authentication.md) | [backend](domains/backend.md), [governance](domains/governance.md), [iot-embedded](domains/iot-embedded.md), [mobile](domains/mobile.md) |
| [authorization-access-control](categories/authorization-access-control.md) | [backend](domains/backend.md), [governance](domains/governance.md), [infrastructure](domains/infrastructure.md) |
| [cloud-network](categories/cloud-network.md) | [backend](domains/backend.md), [infrastructure](domains/infrastructure.md) |
| [compliance-privacy](categories/compliance-privacy.md) | [backend](domains/backend.md), [data](domains/data.md), [frontend](domains/frontend.md), [governance](domains/governance.md), [government-compliance](domains/government-compliance.md), [mobile](domains/mobile.md) |
| [correctness-pitfalls](categories/correctness-pitfalls.md) | [backend](domains/backend.md) |
| [documentation-quality](categories/documentation-quality.md) | [backend](domains/backend.md) |
| [email-security](categories/email-security.md) | [backend](domains/backend.md), [governance](domains/governance.md) |
| [multi-tenancy](categories/multi-tenancy.md) | [backend](domains/backend.md), [infrastructure](domains/infrastructure.md) |
| [observability](categories/observability.md) | [backend](domains/backend.md), [infrastructure](domains/infrastructure.md), [reliability](domains/reliability.md) |
| [payments-fraud](categories/payments-fraud.md) | [backend](domains/backend.md), [governance](domains/governance.md) |
| [resilience](categories/resilience.md) | [backend](domains/backend.md), [reliability](domains/reliability.md) |
| [scaling-capacity](categories/scaling-capacity.md) | [backend](domains/backend.md), [reliability](domains/reliability.md) |
| [secrets-crypto](categories/secrets-crypto.md) | [backend](domains/backend.md), [frontend](domains/frontend.md), [governance](domains/governance.md), [infrastructure](domains/infrastructure.md), [iot-embedded](domains/iot-embedded.md), [mobile](domains/mobile.md) |
| [security-practices](categories/security-practices.md) | [backend](domains/backend.md), [governance](domains/governance.md) |
| [supply-chain](categories/supply-chain.md) | [backend](domains/backend.md), [governance](domains/governance.md), [infrastructure](domains/infrastructure.md), [iot-embedded](domains/iot-embedded.md) |
| [testing-strategy](categories/testing-strategy.md) | [backend](domains/backend.md), [data](domains/data.md), [governance](domains/governance.md), [infrastructure](domains/infrastructure.md) |
| [third-party-integrations](categories/third-party-integrations.md) | [backend](domains/backend.md), [governance](domains/governance.md) |
| [web-api-security](categories/web-api-security.md) | [backend](domains/backend.md), [frontend](domains/frontend.md), [infrastructure](domains/infrastructure.md) |
| [web-client-security](categories/web-client-security.md) | [backend](domains/backend.md), [frontend](domains/frontend.md) |
| [data-pipelines](categories/data-pipelines.md) | [data](domains/data.md) |
| [database](categories/database.md) | [data](domains/data.md) |
| [distributed-systems](categories/distributed-systems.md) | [data](domains/data.md) |
| [messaging-async](categories/messaging-async.md) | [data](domains/data.md) |
| [seo-web-quality](categories/seo-web-quality.md) | [frontend](domains/frontend.md) |
| [regulatory-frameworks](categories/regulatory-frameworks.md) | [governance](domains/governance.md), [government-compliance](domains/government-compliance.md) |
| [hardening-benchmarks](categories/hardening-benchmarks.md) | [government-compliance](domains/government-compliance.md), [infrastructure](domains/infrastructure.md) |
| [cicd-pipeline-security](categories/cicd-pipeline-security.md) | [infrastructure](domains/infrastructure.md) |
| [containers-k8s](categories/containers-k8s.md) | [infrastructure](domains/infrastructure.md), [reliability](domains/reliability.md) |
| [deployment-release](categories/deployment-release.md) | [infrastructure](domains/infrastructure.md), [reliability](domains/reliability.md) |
| [sre-incidents](categories/sre-incidents.md) | [infrastructure](domains/infrastructure.md), [reliability](domains/reliability.md) |
| [iot-embedded](categories/iot-embedded.md) | [iot-embedded](domains/iot-embedded.md) |
| [mobile](categories/mobile.md) | [mobile](domains/mobile.md) |
| [caching](categories/caching.md) | [reliability](domains/reliability.md) |

Other references: [`references/tooling.md`](references/tooling.md) (scanner
catalog), [`references/mitre-attack.md`](references/mitre-attack.md) (ATT&CK
tactic→slug mapping), [`references/platform-hosting.md`](references/platform-hosting.md)
(per-platform review surfaces; read the matching section when triage detects the
platform) and [`references/owasp-top10-map.md`](references/owasp-top10-map.md)
(which items carry each OWASP web, API, and LLM Top 10 control, and where the
gaps are).

## Pitfalls

- Never load every item into one context — triage first; that is the whole
  point of the domain layer.
- Triage wrong is recoverable: the user can add/remove domains before dispatch.
- Findings are advisory. A `pass` verdict means "no violation found in the code
  read", not "guaranteed safe". Ground every finding in a file:line you read.
- Sub-agents must not modify the target repo. Enforce read-only in the prompt.
- If a category returns zero findings, still report it as reviewed — silence is
  not the same as coverage.

## Verification

Run [`python3 scripts/check_generated.py`](scripts/check_generated.py) — the
whole gate. It runs the generator into a throw-away directory, so a malformed
item fails there with the offending file named, and it fails if any bundle has
been re-added to git, since generated files in the index are exactly what makes
the skill expensive to install. Its last line names the counts it saw; read that
line for the numbers, never a figure remembered from a previous session.
