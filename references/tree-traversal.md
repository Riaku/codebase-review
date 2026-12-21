# Tree traversal: autonomous "what is met" evaluation

Adapted from the frontier-round pattern in Matt Pocock's `grilling` skill,
with the question-asking removed: the frontier is *evaluated* against the
codebase instead of *asked* of a human. Use this as the mental model for
Phases 1–3.

## The tree

- **Root** — the target repository.
- **Domain nodes** — one per `domains/*.md`, settled by its detection signals.
  A domain is *settled* when you have inspected the repository and recorded
  applies or not-applies (with the signal that decided it).
- **Category nodes** — one per `categories/*.md`, settled by the domain's stack
  quick-map.
  A category is *unblocked* when at least one applying domain lists it.
- **Leaf nodes** — each `issues/<slug>.md` is a leaf hanging off its category.
  A leaf is *evaluable* when its category is unblocked.

## Work in rounds, not one giant pass

The **frontier** is every leaf whose category is unblocked right now. Before
dispatching a round, you can optionally run deterministic pre-checks with
`python3 scripts/prescan.py <repo_path> --tools auto --out bundles/prescan.jsonl`,
then build compact, pre-deduped, chunked bundles with:

```bash
python3 scripts/gen_artifacts.py \
  --categories <c1,c2,...> --depth <quick|standard|deep> \
  --compact --dedupe --max-items 30 \
  --exclude-jsonl bundles/prescan.jsonl
```

Omit `--exclude-jsonl` if you skipped `scripts/prescan.py`. Evaluate the whole
frontier in one round — dispatch each chunk in `bundles/dispatch-plan.json` to
a sub-agent (or read `bundles/<category>.md` directly as a fallback), rather
than serially when the harness allows parallelism. Cap concurrency (≤2 heavy
sub-agents is a safe default on modest hardware).

Each round's verdicts reshape the tree:

- A verdict (`pass`, `fail`, or `not-applicable`) **settles** the leaf.
  Nothing downstream re-opens it.
- A `needs-human` verdict is an **unsettled node**: record it without guessing;
  downstream summaries MUST NOT treat it as settled.
- Cross-cutting discoveries mid-round (for example, "this repository also has a
  mobile app") are **new facts that unblock new branches**: settle the new
  domain, recompute the frontier, and fold the newly unblocked categories into
  the next round.

Recompute the frontier after every round. A leaf whose category only
becomes unblocked mid-review belongs to a *later* round, not this one.

## Repo shapes (Phase 1 classification)

Classify the target before dispatching — the shape changes the strategy:

- **App repo** (code and manifests): standard traversal.
- **Infra-only** (pure Terraform, Helm, or kustomize, no app code): dispatch
  infrastructure and compliance categories only; you MUST NOT fire backend app
  categories on a stray Dockerfile.
- **Docs-only or empty**: report "nothing to review" explicitly; you MUST NOT
  fabricate coverage.
- **Monorepo** (many packages): scope per top-level package or per
  changed area; run triage once per package, then traverse each with its
  own frontier. Never fan every category over millions of files
  undifferentiated.
- **Generated-code-only**: review the generator and its templates, not
  the output.
- **Changed-files-scoped (PR review)**: map changed files to categories
  via the domain detection signals, dispatch only those, and evaluate
  only changed lines (plus the direct callers of changed functions).

## Review depth profiles (time-boxed reviews)

When the review is time-boxed, declare the profile up front and report
coverage honestly under it:

- **Quick** (`--depth quick`, roughly 30 min or pre-merge): `MUST` and
  `MUST NOT` items only, prioritizing internet-facing surfaces (authentication
  and authorization, secrets, injection, exposed endpoints, and CI security).
- **Standard** (`--depth standard`, default): `MUST`, `MUST NOT`, `SHOULD`, and
  `SHOULD NOT` items across the full frontier for selected domains.
- **Deep** (`--depth deep`, audit): full corpus including `MAY` items across
  the full frontier, plus tool runs (see `references/tooling.md`) and
  `needs-human` chase-down.

A quick review MUST list what it did not cover; a profile shortcut MUST NOT
masquerade as a full pass.

## Sub-agent failure recovery

Sub-agents return one JSON object per line, so a damaged reply is usually a
damaged line, not a damaged document.

- **Unparseable line**: drop it and continue. The coverage check below catches
  the missing slug, so one bad line cannot hide an item.
- **Zero lines**: treat as a failed dispatch (every leaf owes a verdict), retry
  once, then record `needs-human` per leaf.
- **Partial return**: run
  `python3 scripts/category_slugs.py --manifest bundles/dispatch-plan.json --chunk <chunk-id> --check <chunk-findings.jsonl>`
  (or `python3 scripts/category_slugs.py <category> --check <findings.jsonl>`
  when dispatching full category bundles), which compares reported slugs with
  the ones the chunk or category owns. Retry the chunk once; if slugs are still
  missing, record each as `needs-human` — "not reported by sub-agent". A
  partial return parses cleanly, so this check is the only thing that catches
  it. Then run `python3 scripts/merge_findings.py` to enforce coverage,
  deduplicate cross-category `file:line` findings, and render the Markdown
  report.
- **Timeout or crash**: retry once; if it fails again, record the whole chunk
  or category as `needs-human` with reason "dispatch failed" — you MUST NOT
  silently drop it.
- The report MUST show dispatched versus settled counts per category so any
  gap is visible, not hidden.

## Facts are the agent's job, never the user's

Never ask the human for anything you can read, grep, or scan yourself.
Dispatch exploration (sub-agents, greps, tool runs from
`references/tooling.md`) and keep evaluating the rest of the frontier
while it runs — only questions downstream of a running exploration wait.
The only legitimate human input is the Phase 1 override (selected domains,
categories, and depth profile) and the final `needs-human` list.

## Done when the frontier is empty

Every leaf visited: each has a verdict or is explicitly `needs-human`.
Nothing silently assumed — a category that was never dispatched is a bug
in the traversal, not a clean result. Then render the report; the review
is a shared-understanding artifact, not an action order: you MUST NOT modify
the target repository unless the user asks.
