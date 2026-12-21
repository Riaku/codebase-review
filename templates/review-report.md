# Security, quality, and deployment review — {repo_name}

**Date:** {date} · **Skill:** codebase-review
**Domains reviewed:** {domains}
**Categories dispatched:** {categories} · **Items covered:** {item_count}
**Depth profile:** {quick | standard | deep}

## Verdict: {BLOCK | SHIP-WITH-CONDITIONS | SHIP}

{one-line justification per the verdict gates in references/severity-rubric.md}

## Summary

| Severity | Count |
|---|---|
| Critical | {critical_count} |
| High | {high_count} |
| Medium | {medium_count} |
| Low | {low_count} |
| Needs-human | {needs_human_count} |

Reviewed {item_count} item(s): {finding_count} finding(s), {needs_human_count} needs-human, {pass_count} pass, {not_applicable_count} not-applicable.

{one-paragraph executive summary: the dominant risks and the single most important
action}

## Findings

### Critical
- **{slug}** ({category}[; by: {producers}]) — `{file}:{line}`
  [Evidence: {evidence}]
  {recommendation citing the issue's normative wording}
  [Related slugs: `{related_slug}`]
  [Severity conflict: {sev1} vs {sev2} (kept `{kept_sev}`)]
  → details: `issues/{slug}.md`

### High
_None._

### Medium
_None._

### Low
_None._

## Needs-human verification

Findings the reviewer could not decide from code alone (runtime configuration,
organizational process, or cloud console state). Each needs a human check before
sign-off:

- **{slug}** ({category}) — {what to check and where}[ — {verification step}]

## Not applicable

Categories or items structurally absent from this stack (listed for coverage
completeness): {na_summary}

## Dropped unknown slugs

(Optional — emitted when inputs contain slugs outside the dispatched scope.)
Reported slugs not owned by the dispatched scope (dropped): {unknown_slugs}.

---
Findings are advisory: a `pass` means the reviewer found no violation in the code
read, not a guarantee. Attribution: original list by @ghumare64; see SOURCES.md.
