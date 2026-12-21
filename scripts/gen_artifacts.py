#!/usr/bin/env python3
"""Generate bundles from the items' frontmatter, and plan compact review dispatch.

An item declares where it belongs in its own YAML frontmatter:

    issues/<slug>.md
        ---
        categories: [a, b]
        domains: [c]
        ---

        # Title
        ...authored body...

``bundles/<category>.md`` is the only generated artifact in this repository: a
header (title, item count, the category manifest's overview line, an
attribution line), then the body of every item whose frontmatter names that
category, in slug order. Nothing is written into ``issues/``, ``categories/``
or ``domains/``: those documents are authored end to end.

``bundles/`` is gitignored, not committed: it is built on demand by a reviewer
who wants whole categories in one read, and generating it must never dirty the
working tree. Pass ``--out DIR`` to write somewhere else (the gate does, into a
temporary directory).

Dispatch options (all optional; bare invocation remains unchanged for the gate):

  --categories a,b   render only the named categories (comma-separated)
  --depth LEVEL      quick (MUST/MUST NOT), standard (+SHOULD), deep (all)
  --compact          strip Why:/References: and annotate each H1 with its slug
  --dedupe           assign multi-category items to one owner category
  --max-items N      split categories with >N items into <cat>.partK.md chunks
  --exclude-jsonl F  skip slugs already resolved (fail/pass/not-applicable) in F
  --manifest PATH    write dispatch-plan.json (default: <out>/dispatch-plan.json
                     whenever any dispatch option is active)

This script is also the format gate. It refuses to write anything, exiting 1
with the offending file named, when:

  - an item has no frontmatter, or one that does not parse, or that is missing
    ``categories:`` or ``domains:``, declares either list twice, or contains a
    line that is neither
  - a frontmatter list is empty, repeats a name, or is not sorted
  - an item names a category or domain with no file in ``categories/`` or
    ``domains/``
  - an item body does not open with an H1 title
  - a category manifest has no overview line, or no item declares it
  - ``bundles/`` holds a file with no ``categories/<name>.md`` to regenerate it
    from — a bundle left behind by a renamed or deleted category (full mode)
  - ``SKILL.md`` is missing

Nothing is written until every bundle has been rendered in memory, so a problem
found late cannot leave an earlier bundle half-updated.

Generation is deterministic: a second run rewrites byte-identical files.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_FILE = ROOT / "SKILL.md"
ISSUES_DIR = ROOT / "issues"
CATEGORIES_DIR = ROOT / "categories"
DOMAINS_DIR = ROOT / "domains"
BUNDLES_DIR = ROOT / "bundles"

LIST_LINE_RE = re.compile(r"^(categories|domains):\s*\[(?P<names>.*?)\]\s*$")
META_BLOCK_RE = re.compile(r"\A---\n(?P<body>.*?)\n---\n(?P<rest>.*)\Z", re.S)
FOOTER_RE = re.compile(r"\n*-{3,}\n+\*\*Part of:\*\*[^\n]*\n*\Z", re.S)
BCP14_RE = re.compile(r"\*\*(MUST NOT|MUST|SHOULD NOT|SHOULD|MAY)\*\*")

DEPTH_KEYWORDS: dict[str, set[str]] = {
    "quick": {"MUST", "MUST NOT"},
    "standard": {"MUST", "MUST NOT", "SHOULD", "SHOULD NOT"},
    "deep": {"MUST", "MUST NOT", "SHOULD", "SHOULD NOT", "MAY"},
}

RESOLVED_VERDICTS = {"fail", "pass", "not-applicable"}


class BuildError(Exception):
    """A condition this script refuses to generate through (exit 1)."""


def _rel(path: pathlib.Path) -> str:
    return str(path.relative_to(ROOT))


def md_files(directory: pathlib.Path) -> list[pathlib.Path]:
    """Sorted ``*.md`` files directly inside `directory`."""
    return sorted(p for p in directory.glob("*.md") if p.is_file())


def read_item(path: pathlib.Path) -> tuple[dict[str, list[str]], str]:
    """``(frontmatter, body)`` for one item file; raises BuildError if malformed."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise BuildError(f"{_rel(path)}: cannot be read as UTF-8 ({exc})") from exc
    match = META_BLOCK_RE.match(text)
    if match is None:
        raise BuildError(
            f"{_rel(path)}: no YAML frontmatter — every item must open with a "
            f"'---' block declaring 'categories:' and 'domains:'")
    meta: dict[str, list[str]] = {}
    for line in match.group("body").splitlines():
        if not line.strip():
            continue
        line_match = LIST_LINE_RE.match(line)
        if line_match is None:
            raise BuildError(
                f"{_rel(path)}: frontmatter line {line.strip()!r} is neither "
                f"'categories: [...]' nor 'domains: [...]'")
        key = line_match.group(1)
        if key in meta:
            raise BuildError(
                f"{_rel(path)}: '{key}:' appears twice — one declaration per list")
        names = [n.strip() for n in line_match.group("names").split(",") if n.strip()]
        if not names:
            raise BuildError(f"{_rel(path)}: '{key}:' lists nothing")
        if len(set(names)) != len(names):
            raise BuildError(f"{_rel(path)}: '{key}:' repeats a name — {names}")
        if names != sorted(names):
            raise BuildError(f"{_rel(path)}: '{key}:' is not sorted — {names}")
        meta[key] = names
    for key in ("categories", "domains"):
        if key not in meta:
            raise BuildError(f"{_rel(path)}: frontmatter is missing '{key}:'")
    body = FOOTER_RE.sub("", match.group("rest")).strip("\n")
    if not body.startswith("# "):
        raise BuildError(f"{_rel(path)}: body does not open with an H1 title")
    return meta, body


def item_keyword(body: str) -> str:
    """Return the first bolded BCP 14 keyword in an item body, or empty string."""
    match = BCP14_RE.search(body)
    return match.group(1) if match else ""


def item_in_depth(body: str, depth: str) -> bool:
    """Whether an item's BCP 14 keyword qualifies for `depth`."""
    if depth == "deep":
        return True
    kw = item_keyword(body)
    return kw in DEPTH_KEYWORDS[depth]


def compact_body(body: str, slug: str | None = None) -> str:
    """Strip Why:/References: prose for detection bundles; annotate H1 with slug."""
    out: list[str] = []
    skipping = False
    for idx, line in enumerate(body.splitlines()):
        stripped = line.strip()
        if idx == 0 and slug and line.startswith("# "):
            out.append(f"{line} (`{slug}`)")
            continue
        if stripped.startswith("**Why:**") or stripped.startswith("**References:**"):
            skipping = True
            continue
        if stripped.startswith("**Detect:**") or stripped.startswith("# "):
            skipping = False
        if not skipping:
            out.append(line)
    collapsed: list[str] = []
    for line in out:
        if not line.strip() and (not collapsed or not collapsed[-1].strip()):
            continue
        collapsed.append(line)
    return "\n".join(collapsed).strip()


def read_excluded_slugs(paths: list[pathlib.Path]) -> set[str]:
    """Slugs with a definitive verdict in pre-scan JSONL files."""
    excluded: set[str] = set()
    for path in paths:
        if not path.exists():
            raise BuildError(f"--exclude-jsonl file not found: {path}")
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip().rstrip(",")
            if not line.startswith("{"):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            slug = obj.get("slug")
            verdict = obj.get("verdict")
            if (isinstance(slug, str) and slug.strip()
                    and isinstance(verdict, str)
                    and verdict.strip() in RESOLVED_VERDICTS):
                excluded.add(slug.strip())
    return excluded


def overview_of(path: pathlib.Path) -> str:
    """The authored overview line under a category manifest's H1."""
    seen_h1 = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not seen_h1:
            seen_h1 = line.startswith("# ")
            continue
        if line.strip():
            return line.strip()
    raise BuildError(
        f"{_rel(path)}: no overview line under the H1 — every category manifest "
        f"needs one, and each bundle quotes it")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate category bundles from issues/*.md frontmatter.")
    parser.add_argument("--out", type=pathlib.Path, default=None,
                        help="Output directory (default: bundles/)")
    parser.add_argument("--categories", type=str, default=None,
                        help="Comma-separated list of categories to render")
    parser.add_argument("--depth", choices=("quick", "standard", "deep"),
                        default="deep",
                        help="Filter by BCP 14 keyword level (default: deep)")
    parser.add_argument("--compact", action="store_true",
                        help="Strip Why:/References: and tag H1 with slug")
    parser.add_argument("--dedupe", action="store_true",
                        help="Assign each multi-category item to one category")
    parser.add_argument("--max-items", type=int, default=0,
                        help="Split categories with more than N items into parts")
    parser.add_argument("--exclude-jsonl", type=pathlib.Path, action="append",
                        default=[],
                        help="Skip slugs already resolved in this JSONL file")
    parser.add_argument("--manifest", type=pathlib.Path, default=None,
                        help="Write dispatch-plan JSON to this path")
    args = parser.parse_args(argv)
    if args.max_items < 0:
        raise BuildError("--max-items must be >= 0")
    return args


def _render_bundle(cat: str, manifest_path: pathlib.Path, slugs: list[str],
                   items: dict[str, tuple[dict[str, list[str]], str]],
                   compact: bool, part_label: str = "") -> str:
    suffix = f", {part_label}" if part_label else ""
    mode = "compact checklist" if compact else "full checklist"
    parts = [
        f"# {cat} — {mode} ({len(slugs)} items{suffix})",
        "",
        overview_of(manifest_path),
        "",
        "> Generated artifact — edit the issue files, not this one. "
        f"Manifest: [categories/{cat}.md](../categories/{cat}.md) · "
        f"Index: [SKILL.md](../SKILL.md)",
        "",
    ]
    for slug in slugs:
        body = items[slug][1]
        parts += [compact_body(body, slug) if compact else body, ""]
    return "\n".join(parts) + "\n"


def main(argv: list[str]) -> int:
    if not SKILL_FILE.exists():
        raise BuildError("SKILL.md not found at the repo root")

    args = parse_args(argv)
    out_dir = args.out.resolve() if args.out else BUNDLES_DIR

    dispatch_mode = bool(
        args.categories is not None
        or args.depth != "deep"
        or args.compact
        or args.dedupe
        or args.max_items > 0
        or args.exclude_jsonl
        or args.manifest is not None
    )

    manifests = {p.stem: p for p in md_files(CATEGORIES_DIR)}
    known_doms = {p.stem for p in md_files(DOMAINS_DIR)}

    items: dict[str, tuple[dict[str, list[str]], str]] = {}
    for path in md_files(ISSUES_DIR):
        meta, body = read_item(path)
        for cat in meta["categories"]:
            if cat not in manifests:
                raise BuildError(
                    f"{_rel(path)}: names category {cat!r}, but "
                    f"categories/{cat}.md does not exist")
        for dom in meta["domains"]:
            if dom not in known_doms:
                raise BuildError(
                    f"{_rel(path)}: names domain {dom!r}, but "
                    f"domains/{dom}.md does not exist")
        items[path.stem] = (meta, body)

    by_cat: dict[str, list[str]] = {cat: [] for cat in manifests}
    for slug, (meta, _) in items.items():
        for cat in meta["categories"]:
            by_cat[cat].append(slug)

    for cat in sorted(manifests):
        if not by_cat[cat]:
            raise BuildError(
                f"categories/{cat}.md exists but no item declares it — name the "
                f"category in an item's frontmatter, or delete the manifest")

    if args.categories is not None:
        selected = [c.strip() for c in args.categories.split(",") if c.strip()]
        if not selected:
            raise BuildError("--categories listed no category names")
        unknown = [c for c in selected if c not in manifests]
        if unknown:
            raise BuildError(
                f"--categories names unknown category(s): {', '.join(unknown)}")
        # Preserve caller order while removing duplicates.
        selected = list(dict.fromkeys(selected))
    else:
        selected = sorted(manifests)

    excluded = read_excluded_slugs(args.exclude_jsonl)
    claimed: set[str] = set()

    # Render every bundle before writing any of them, so a problem found in a
    # later category cannot leave an earlier bundle half-updated.
    rendered_files: dict[str, str] = {}
    chunks: list[dict[str, object]] = []

    for cat in selected:
        slugs = sorted(by_cat[cat])
        if dispatch_mode:
            slugs = [
                s for s in slugs
                if s not in excluded
                and item_in_depth(items[s][1], args.depth)
                and (not args.dedupe or s not in claimed)
            ]
            if args.dedupe:
                claimed.update(slugs)
            if not slugs:
                continue

        if args.max_items > 0 and len(slugs) > args.max_items:
            total_parts = (len(slugs) + args.max_items - 1) // args.max_items
            for part_idx in range(total_parts):
                chunk_slugs = slugs[part_idx * args.max_items:
                                    (part_idx + 1) * args.max_items]
                chunk_id = f"{cat}.part{part_idx + 1}"
                filename = f"{chunk_id}.md"
                rendered_files[filename] = _render_bundle(
                    cat, manifests[cat], chunk_slugs, items, args.compact,
                    part_label=f"part {part_idx + 1}/{total_parts}")
                chunks.append({
                    "id": chunk_id,
                    "category": cat,
                    "bundle_path": str(out_dir / filename),
                    "manifest_path": str(manifests[cat]),
                    "slugs": chunk_slugs,
                })
        else:
            filename = f"{cat}.md"
            rendered_files[filename] = _render_bundle(
                cat, manifests[cat], slugs, items, args.compact)
            chunks.append({
                "id": cat,
                "category": cat,
                "bundle_path": str(out_dir / filename),
                "manifest_path": str(manifests[cat]),
                "slugs": slugs,
            })

    out_dir.mkdir(parents=True, exist_ok=True)
    if not dispatch_mode:
        orphans = sorted(p.name for p in md_files(out_dir)
                         if p.stem not in manifests)
        if orphans:
            raise BuildError(
                f"{out_dir.name}/ holds file(s) no category regenerates — a "
                f"renamed or deleted category left them behind; delete them: "
                f"{', '.join(orphans)}")

    for filename, text in rendered_files.items():
        (out_dir / filename).write_text(text, encoding="utf-8")

    if dispatch_mode:
        manifest_out = (args.manifest.resolve() if args.manifest
                        else out_dir / "dispatch-plan.json")
        manifest_out.parent.mkdir(parents=True, exist_ok=True)
        plan = {
            "depth": args.depth,
            "compact": args.compact,
            "dedupe": args.dedupe,
            "max_items": args.max_items,
            "categories": selected,
            "excluded_slugs": sorted(excluded),
            "chunks": chunks,
        }
        manifest_out.write_text(json.dumps(plan, indent=2) + "\n",
                                encoding="utf-8")
        total_slugs = sum(len(c["slugs"]) for c in chunks)
        print(f"wrote {len(chunks)} chunk(s) covering {total_slugs} item(s) "
              f"across {len(selected)} category(s) (depth={args.depth}, "
              f"compact={args.compact}, dedupe={args.dedupe}); "
              f"manifest: {manifest_out}")
    else:
        print(f"wrote {len(manifests)} bundles from {len(items)} items "
              f"({len(manifests)} categories, {len(known_doms)} domains)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
