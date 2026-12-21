#!/usr/bin/env python3
"""Deterministically merge sub-agent and pre-scan JSONL into a Markdown report.

Reads one or more JSONL files (sub-agent returns and optional prescan.jsonl),
verifies slug coverage against a dispatch manifest or category list, dedupes
findings sharing a ``file:line`` location, resolves severity conflicts (higher
severity wins, disagreement flagged), applies the verdict gate from
``references/severity-rubric.md``, and renders Markdown matching
``templates/review-report.md``.

Example:
    python3 scripts/merge_findings.py results/*.jsonl \\
        --manifest bundles/dispatch-plan.json \\
        --repo-name my-service --domains backend,data \\
        --out review-report.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from category_slugs import owned_slugs
from gen_artifacts import CATEGORIES_DIR, ISSUES_DIR, BuildError, read_item

SEVERITY_ORDER = ("critical", "high", "medium", "low")
SEVERITY_RANK = {sev: idx for idx, sev in enumerate(SEVERITY_ORDER)}
CRITICAL_PATH_CATEGORIES = {
    "authentication",
    "authorization-access-control",
    "payments-fraud",
    "secrets-crypto",
    "database",
}
FILE_LINE_RE = re.compile(r"(?P<loc>[A-Za-z0-9_./@+-]+:[0-9]+)")


def parse_jsonl_file(path: pathlib.Path) -> list[dict[str, object]]:
    """Parse JSONL finding objects from `path`; tolerates prose and fences."""
    records: list[dict[str, object]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip().rstrip(",")
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("slug"), str):
            slug = obj["slug"].strip()
            if slug:
                obj = dict(obj)
                obj["slug"] = slug
                records.append(obj)
    return records


def extract_file_line(evidence: str) -> str | None:
    """Extract normalized ``path:line`` from an evidence string, if present."""
    match = FILE_LINE_RE.search(evidence or "")
    if not match:
        return None
    loc = match.group("loc").lstrip("./")
    return loc


def _item_primary_category(slug: str) -> str:
    path = ISSUES_DIR / f"{slug}.md"
    if not path.exists():
        return "unknown"
    try:
        meta, _ = read_item(path)
        return meta["categories"][0] if meta.get("categories") else "unknown"
    except BuildError:
        return "unknown"


def load_expected_scope(
    manifest_path: pathlib.Path | None,
    categories_arg: str | None,
) -> tuple[dict[str, str], list[str], str | None]:
    """Return ``(slug_to_category, categories_list, manifest_depth)``."""
    slug_to_cat: dict[str, str] = {}
    categories: list[str] = []
    manifest_depth: str | None = None

    if manifest_path is not None:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_depth = data.get("depth")
        categories = list(data.get("categories", []))
        for chunk in data.get("chunks", []):
            cat = str(chunk.get("category", "unknown"))
            if cat not in categories:
                categories.append(cat)
            for slug in chunk.get("slugs", []):
                slug_to_cat.setdefault(slug, cat)
        for slug in data.get("excluded_slugs", []):
            slug_to_cat.setdefault(slug, _item_primary_category(slug))
        return slug_to_cat, categories, manifest_depth

    if categories_arg:
        categories = [c.strip() for c in categories_arg.split(",") if c.strip()]
        for cat in categories:
            if not (CATEGORIES_DIR / f"{cat}.md").exists():
                raise ValueError(f"unknown category: {cat}")
            for slug in owned_slugs(cat):
                slug_to_cat.setdefault(slug, cat)
        return slug_to_cat, categories, None

    return slug_to_cat, categories, None


def _norm_severity(raw: object) -> str:
    val = str(raw or "").strip().lower()
    return val if val in SEVERITY_RANK else "medium"


def merge_records(
    records: list[dict[str, object]],
    expected_slug_to_cat: dict[str, str],
) -> dict[str, object]:
    """Validate coverage, dedupe fails by file:line, and compute verdict gate."""
    has_scope = bool(expected_slug_to_cat)
    unknown_slugs: set[str] = set()
    reported_slugs: set[str] = set()

    raw_fails: list[dict[str, object]] = []
    needs_human: list[dict[str, object]] = []
    passed: set[str] = set()
    not_applicable: set[str] = set()

    for rec in records:
        slug = str(rec["slug"])
        if has_scope and slug not in expected_slug_to_cat:
            unknown_slugs.add(slug)
            continue
        reported_slugs.add(slug)
        cat = expected_slug_to_cat.get(slug) or _item_primary_category(slug)
        verdict = str(rec.get("verdict", "")).strip().lower()
        evidence = str(rec.get("evidence", "")).strip()
        recommendation = str(rec.get("recommendation", "")).strip()
        producer = str(rec.get("by", "")).strip()

        if verdict == "pass":
            passed.add(slug)
        elif verdict == "not-applicable":
            not_applicable.add(slug)
        elif verdict == "fail":
            if not evidence or evidence.lower() == "no instances found":
                needs_human.append({
                    "slug": slug,
                    "category": cat,
                    "evidence": "Reported as fail without grounded evidence",
                    "recommendation": recommendation or "Inspect code directly.",
                    "by": producer,
                })
            else:
                raw_fails.append({
                    "slug": slug,
                    "category": cat,
                    "severity": _norm_severity(rec.get("severity")),
                    "evidence": evidence,
                    "location": extract_file_line(evidence),
                    "recommendation": recommendation,
                    "by": producer,
                })
        else:
            needs_human.append({
                "slug": slug,
                "category": cat,
                "evidence": evidence or "Requires human verification",
                "recommendation": recommendation,
                "by": producer,
            })

    # Any expected slug missing from all inputs MUST become needs-human.
    missing_slugs = sorted(
        slug for slug in expected_slug_to_cat if slug not in reported_slugs
    )
    for slug in missing_slugs:
        needs_human.append({
            "slug": slug,
            "category": expected_slug_to_cat[slug],
            "evidence": "not reported by sub-agent",
            "recommendation": "Review manually — omitted from sub-agent output.",
            "by": "",
        })

    # Dedupe fail findings by file:line, preserving provenance and flagging
    # severity disagreements.
    merged_fails: list[dict[str, object]] = []
    by_loc: dict[str, list[dict[str, object]]] = {}
    no_loc: list[dict[str, object]] = []

    for f in raw_fails:
        loc = f["location"]
        if loc:
            by_loc.setdefault(str(loc), []).append(f)
        else:
            no_loc.append(f)

    for loc, group in sorted(by_loc.items()):
        # Sort so highest severity wins; tie-break by slug for determinism.
        group.sort(key=lambda x: (SEVERITY_RANK[str(x["severity"])], str(x["slug"])))
        primary = dict(group[0])
        severities = sorted(
            {str(item["severity"]) for item in group},
            key=lambda s: SEVERITY_RANK[s],
        )
        related = sorted({str(item["slug"]) for item in group} - {str(primary["slug"])})
        producers = sorted({str(item["by"]) for item in group if item.get("by")})
        primary["related_slugs"] = related
        primary["severity_conflict"] = severities if len(severities) > 1 else []
        primary["producers"] = producers
        merged_fails.append(primary)

    for f in no_loc:
        item = dict(f)
        item["related_slugs"] = []
        item["severity_conflict"] = []
        item["producers"] = [str(f["by"])] if f.get("by") else []
        merged_fails.append(item)

    merged_fails.sort(
        key=lambda x: (
            SEVERITY_RANK[str(x["severity"])],
            str(x.get("location") or ""),
            str(x["slug"]),
        )
    )

    counts = {sev: 0 for sev in SEVERITY_ORDER}
    for f in merged_fails:
        counts[str(f["severity"])] += 1

    # Verdict gate per references/severity-rubric.md.
    critical_path_nh = [
        item for item in needs_human
        if item["category"] in CRITICAL_PATH_CATEGORIES
    ]
    if counts["critical"] > 0:
        verdict = "BLOCK"
        justification = (
            f"{counts['critical']} open critical finding(s) must be resolved "
            f"before shipping."
        )
    elif counts["high"] > 0 or critical_path_nh:
        reasons = []
        if counts["high"] > 0:
            reasons.append(f"{counts['high']} open high finding(s)")
        if critical_path_nh:
            reasons.append(
                f"{len(critical_path_nh)} unresolved needs-human item(s) on "
                f"critical paths"
            )
        verdict = "SHIP-WITH-CONDITIONS"
        justification = "; ".join(reasons).capitalize() + "."
    else:
        verdict = "SHIP"
        justification = (
            "No open critical/high findings or critical-path needs-human items."
        )

    total_items = (
        len(expected_slug_to_cat) if has_scope else len(reported_slugs)
    )
    return {
        "verdict": verdict,
        "justification": justification,
        "counts": counts,
        "fails": merged_fails,
        "needs_human": sorted(needs_human, key=lambda x: (str(x["category"]), str(x["slug"]))),
        "passed": sorted(passed),
        "not_applicable": sorted(not_applicable),
        "missing_slugs": missing_slugs,
        "unknown_slugs": sorted(unknown_slugs),
        "total_items": total_items,
    }


def render_report(
    merged: dict[str, object],
    repo_name: str,
    domains: str,
    categories: list[str],
    depth: str,
    date_str: str,
) -> str:
    """Render Markdown matching templates/review-report.md."""
    counts: dict[str, int] = merged["counts"]  # type: ignore[assignment]
    fails: list[dict[str, object]] = merged["fails"]  # type: ignore[assignment]
    needs_human: list[dict[str, object]] = merged["needs_human"]  # type: ignore[assignment]
    not_applicable: list[str] = merged["not_applicable"]  # type: ignore[assignment]
    unknown_slugs: list[str] = merged["unknown_slugs"]  # type: ignore[assignment]

    cats_label = ", ".join(categories) if categories else "unspecified"
    lines = [
        f"# Security, quality, and deployment review — {repo_name}",
        "",
        f"**Date:** {date_str} · **Skill:** codebase-review",
        f"**Domains reviewed:** {domains}",
        f"**Categories dispatched:** {cats_label} · **Items covered:** {merged['total_items']}",
        f"**Depth profile:** {depth}",
        "",
        f"## Verdict: {merged['verdict']}",
        "",
        str(merged["justification"]),
        "",
        "## Summary",
        "",
        "| Severity | Count |",
        "|---|---|",
        f"| Critical | {counts['critical']} |",
        f"| High | {counts['high']} |",
        f"| Medium | {counts['medium']} |",
        f"| Low | {counts['low']} |",
        f"| Needs-human | {len(needs_human)} |",
        "",
        f"Reviewed {merged['total_items']} item(s): {len(fails)} finding(s), "
        f"{len(needs_human)} needs-human, {len(merged['passed'])} pass, "  # type: ignore[arg-type]
        f"{len(not_applicable)} not-applicable.",
        "",
        "## Findings",
        "",
    ]

    for sev in SEVERITY_ORDER:
        lines.append(f"### {sev.capitalize()}")
        sev_items = [f for f in fails if f["severity"] == sev]
        if not sev_items:
            lines.append("_None._")
            lines.append("")
            continue
        for f in sev_items:
            loc = f.get("location") or f["evidence"]
            meta_bits = [str(f["category"])]
            if f.get("producers"):
                meta_bits.append("by: " + ", ".join(f["producers"]))  # type: ignore[arg-type]
            lines.append(f"- **{f['slug']}** ({'; '.join(meta_bits)}) — `{loc}`")
            if f.get("location") and str(f["evidence"]) != str(f["location"]):
                lines.append(f"  Evidence: {f['evidence']}")
            if f.get("recommendation"):
                lines.append(f"  {f['recommendation']}")
            if f.get("related_slugs"):
                lines.append(
                    "  Related slugs: "
                    + ", ".join(f"`{s}`" for s in f["related_slugs"])  # type: ignore[attr-defined]
                )
            if f.get("severity_conflict"):
                conflict = " vs ".join(f["severity_conflict"])  # type: ignore[arg-type]
                lines.append(
                    f"  Severity conflict: {conflict} (kept `{f['severity']}`)"
                )
            lines.append(f"  → details: `issues/{f['slug']}.md`")
        lines.append("")

    lines.extend([
        "## Needs-human verification",
        "",
        "Findings the reviewer could not decide from code alone (runtime configuration, "
        "organizational process, or cloud console state). Each needs a human check before sign-off:",
        "",
    ])
    if not needs_human:
        lines.append("_None._")
    else:
        for item in needs_human:
            rec = f" — {item['recommendation']}" if item.get("recommendation") else ""
            lines.append(
                f"- **{item['slug']}** ({item['category']}) — {item['evidence']}{rec}"
            )
    lines.append("")

    lines.extend([
        "## Not applicable",
        "",
        "Categories or items structurally absent from this stack (listed for coverage "
        "completeness): "
        + (", ".join(f"`{s}`" for s in not_applicable) if not_applicable else "none")
        + ".",
        "",
    ])

    if unknown_slugs:
        lines.extend([
            "## Dropped unknown slugs",
            "",
            "Reported slugs not owned by the dispatched scope (dropped): "
            + ", ".join(f"`{s}`" for s in unknown_slugs)
            + ".",
            "",
        ])

    lines.extend([
        "---",
        "Findings are advisory: a `pass` means the reviewer found no violation in the code "
        "read, not a guarantee. Attribution: original list by @ghumare64; see SOURCES.md.",
        "",
    ])
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge codebase-review JSONL files into a Markdown report."
    )
    parser.add_argument("inputs", nargs="+", type=pathlib.Path,
                        help="One or more JSONL findings files")
    parser.add_argument("--manifest", type=pathlib.Path, default=None,
                        help="dispatch-plan.json from gen_artifacts.py")
    parser.add_argument("--categories", type=str, default=None,
                        help="Comma-separated categories (if no --manifest)")
    parser.add_argument("--repo-name", default="target-repo",
                        help="Target repository name for report title")
    parser.add_argument("--domains", default="unspecified",
                        help="Comma-separated domains reviewed")
    parser.add_argument("--depth", choices=("quick", "standard", "deep"),
                        default=None, help="Depth profile label")
    parser.add_argument("--date", default=dt.date.today().isoformat(),
                        help="Review date (YYYY-MM-DD)")
    parser.add_argument("--out", type=pathlib.Path, default=None,
                        help="Write Markdown report to this path (default: stdout)")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    records: list[dict[str, object]] = []
    for path in args.inputs:
        if not path.exists():
            print(f"error: input file not found: {path}", file=sys.stderr)
            return 1
        records.extend(parse_jsonl_file(path))

    if not records:
        print("error: no parseable finding objects in inputs", file=sys.stderr)
        return 2

    try:
        slug_to_cat, categories, manifest_depth = load_expected_scope(
            args.manifest, args.categories
        )
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    depth = args.depth or manifest_depth or "standard"
    merged = merge_records(records, slug_to_cat)
    report = render_report(
        merged,
        repo_name=args.repo_name,
        domains=args.domains,
        categories=categories,
        depth=depth,
        date_str=args.date,
    )

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")
        print(
            f"wrote {args.out} — verdict={merged['verdict']} "
            f"(fails={len(merged['fails'])}, needs-human={len(merged['needs_human'])}, "  # type: ignore[arg-type]
            f"missing={len(merged['missing_slugs'])}, unknown={len(merged['unknown_slugs'])})"  # type: ignore[arg-type]
        )
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
