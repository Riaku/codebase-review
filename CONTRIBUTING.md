# Contributing

Content corrections and new items are the point of this repo — most useful PRs
are one item added, one item made sharper, or one bad citation replaced.

`AGENTS.md` holds the full rules (written for AI agents and humans alike). The
key words "MUST", "MUST NOT", "SHOULD", "SHOULD NOT", and "MAY" in this document
are to be interpreted as described in BCP 14 (RFC 2119, RFC 8174) when, and
only when, they appear in all capitals, as shown here.

The short version:

## Adding or changing an item

1. One file per item: `issues/<slug>.md`. The YAML frontmatter (`categories:`,
   `domains:`, both sorted) is the **only** place membership is recorded — there
   is no index to update.
2. Keep the house shape: H1 title of five words or fewer, then one statement in
   a single BCP 14 keyword, then `**Why:**`, `**Detect:**` and `**References:**`.
   The statement is one obligation, not two — if the Detect line checks two
   different things, split it into two items.
3. Keep it language-neutral. A source MAY be about Rust, Rails, or a specific
   vendor; the item MUST read as a rule for any stack. Reviewers reject
   over-specific rules.
4. `**Detect:**` is one of three kinds, and MUST name an artifact a reviewer can
   inspect: a grep pattern, a named command, or a judgment (rare, and state what
   it reads). "Check for good security" is not a Detect line.
5. References: at most four, and each MUST actually support the rule. Fetch the
   URL before submitting — moved and invented links are the most common defect
   in contributed items.

## Before opening a PR

```bash
python3 scripts/check_generated.py   # the whole gate — exits 0 on success
```

Its last line reads `items-valid: … ; no generated or installed artifacts
tracked; routing: 0 orphans, 0 dead routes, 0/0 stranded-pair budget`. The check
validates `SKILL.md` YAML frontmatter, runs the generator into a throw-away
directory to validate every item's frontmatter without writing into the tree,
verifies routing coverage, and fails if anything under `bundles/` or `.agents/`,
or `skills-lock.json`, is tracked by git.

`bundles/` is **generated on demand and gitignored**, so a fresh clone or install
has none. Run `python3 scripts/gen_artifacts.py` if you want the bulk category
files locally — it writes into the ignored `bundles/` and never dirties the tree.
Committing them fails the gate, because they duplicate the items and roughly
double what a user downloads to install the skill.

Then:

- branch per change (`content/<category>`, `fix/<slug>`, `docs/<slug>`,
  `feat/<slug>`, `chore/<slug>`); `main` is protected and takes squash-merged
  PRs only
- Conventional Commit subject, 50 characters or fewer, imperative
- PR body with a Summary, a Test plan quoting the real generator output, and any
  Deferred items

## License

This repository accepts contributions under the [MIT license](LICENSE.md):
inbound equals outbound. Do not paste text you do not have the right to license
this way — paraphrase the rule and cite the source instead, which is what the
items do already.

Inbound is enforced, not just stated: **you MUST sign off every commit**
(`git commit -s`), which is what the Developer Certificate of Origin means — you
are asserting you have the right to submit the change under this license. CI
checks each PR commit for a `Signed-off-by` trailer matching the author, and
fails without one. Configure it once per clone so you cannot forget:

```bash
git config format.signOff true
```

## Security

Do not open a public issue for a workflow, script or supply-chain vulnerability.
Use private reporting as described in [SECURITY.md](SECURITY.md).
