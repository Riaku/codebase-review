#!/usr/bin/env python3
"""List the slugs a category or dispatch chunk owns, and check a sub-agent's return.

An item's frontmatter is the only membership record, and `gen_artifacts.read_item`
is the only reader of it, so this script and the generator cannot disagree about
who belongs where:

    python3 scripts/category_slugs.py web-api-security
    python3 scripts/category_slugs.py web-api-security --check findings.jsonl
    python3 scripts/category_slugs.py --manifest bundles/dispatch-plan.json \\
        --chunk web-api-security.part1 --check findings.jsonl

``--check`` reads one finding object per line (JSONL, the sub-agent output
contract — including compact pass/not-applicable objects) and compares the slugs
it reports with the slugs the category or chunk owns. A partial return is the
failure mode that matters: a sub-agent that reports 28 of 34 items produces a
clean parse and a plausible report, and the six it dropped would otherwise look
reviewed.

Exit codes:
  0  every owned slug was reported (or listing succeeded without --check)
  1  no such category/chunk, empty ownership, or slugs are missing
  2  the findings file has no parseable objects
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gen_artifacts import (CATEGORIES_DIR, ISSUES_DIR, BuildError, md_files,
                           read_item)


def owned_slugs(category: str) -> list[str]:
    """Every slug whose frontmatter `categories:` list names `category`."""
    slugs = []
    for path in md_files(ISSUES_DIR):
        try:
            meta, _ = read_item(path)
        except BuildError:
            # A malformed item is the gate's finding, not this script's; skip it
            # rather than fail a coverage check for an unrelated reason.
            continue
        if category in meta["categories"]:
            slugs.append(path.stem)
    return slugs


def manifest_slugs(manifest_path: pathlib.Path,
                   chunk_id: str | None = None) -> tuple[str, list[str]]:
    """Return ``(label, slugs)`` from a ``dispatch-plan.json`` manifest."""
    if not manifest_path.exists():
        raise ValueError(f"manifest not found: {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    chunks = data.get("chunks", [])
    if chunk_id is not None:
        for chunk in chunks:
            if chunk.get("id") == chunk_id:
                return chunk_id, list(chunk.get("slugs", []))
        raise ValueError(f"chunk {chunk_id!r} not found in {manifest_path}")
    all_slugs: list[str] = []
    seen: set[str] = set()
    for chunk in chunks:
        for slug in chunk.get("slugs", []):
            if slug not in seen:
                seen.add(slug)
                all_slugs.append(slug)
    return manifest_path.name, all_slugs


def reported_slugs(findings: pathlib.Path) -> set[str]:
    """Slugs from a JSONL findings file; tolerates prose and fences around it."""
    found: set[str] = set()
    for line in findings.read_text(encoding="utf-8").splitlines():
        line = line.strip().rstrip(",")
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        slug = obj.get("slug") if isinstance(obj, dict) else None
        if isinstance(slug, str) and slug.strip():
            found.add(slug.strip())
    return found


def _flag_value(argv: list[str], flag: str) -> str | None:
    if flag not in argv:
        return None
    idx = argv.index(flag)
    if idx + 1 >= len(argv):
        raise ValueError(f"{flag} needs a value")
    return argv[idx + 1]


def main(argv: list[str]) -> int:
    if not argv or "-h" in argv or "--help" in argv:
        print(
            "usage: category_slugs.py <category> [--check findings.jsonl]\n"
            "       category_slugs.py --manifest dispatch-plan.json "
            "[--chunk id] [--check findings.jsonl]",
            file=sys.stderr,
        )
        return 1

    try:
        manifest_arg = _flag_value(argv, "--manifest")
        chunk_arg = _flag_value(argv, "--chunk")
        check_arg = _flag_value(argv, "--check")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if manifest_arg is not None:
        try:
            label, owned = manifest_slugs(pathlib.Path(manifest_arg), chunk_arg)
        except (ValueError, json.JSONDecodeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        if not owned:
            print(f"error: {label} owns no slugs", file=sys.stderr)
            return 1
    else:
        if argv[0].startswith("-"):
            print("usage: category_slugs.py <category> [--check findings.jsonl]",
                  file=sys.stderr)
            return 1
        label = argv[0]
        if not (CATEGORIES_DIR / f"{label}.md").exists():
            print(f"error: categories/{label}.md does not exist", file=sys.stderr)
            return 1
        owned = owned_slugs(label)
        if not owned:
            print(f"error: no item declares {label!r} — the manifest is orphaned",
                  file=sys.stderr)
            return 1

    if check_arg is None:
        print("\n".join(owned))
        return 0

    findings = pathlib.Path(check_arg)
    if not findings.exists():
        print(f"error: findings file not found: {findings}", file=sys.stderr)
        return 1
    reported = reported_slugs(findings)
    if not reported:
        print(f"error: no parseable finding objects in {findings}", file=sys.stderr)
        return 2

    missing = [slug for slug in owned if slug not in reported]
    extra = sorted(reported - set(owned))
    print(f"{label}: {len(owned)} owned, {len(reported & set(owned))} reported, "
          f"{len(missing)} missing")
    for slug in missing:
        print(f"  MISSING  {slug}")
    for slug in extra:
        print(f"  UNKNOWN  {slug}  (not in {label})")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
