#!/usr/bin/env python3
"""Triage a target repository to recommend domains, categories, and installed tools.

Read-only inspection of a target codebase's manifests, directories, and files to
produce a concrete starting set of ``domains/`` and ``categories/``, plus an
inventory of which optional scanners from ``references/tooling.md`` are already
installed on ``PATH``. Never modifies the target repo and never installs tools.

Example:
    python3 scripts/triage.py /path/to/repo
    python3 scripts/triage.py /path/to/repo --json
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATEGORIES_DIR = ROOT / "categories"
DOMAINS_DIR = ROOT / "domains"

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", "target",
    ".venv", "venv", "__pycache__", ".next", ".nuxt", ".terraform",
}

# Curated optional scanners referenced in references/tooling.md.
OPTIONAL_TOOLS: list[tuple[str, str, str]] = [
    ("rg", "search", "Fast pattern pre-filtering across source files"),
    ("gitleaks", "secrets", "Secret scanning (working tree & git history)"),
    ("trivy", "deps/iac", "Dependency, container, and IaC vulnerability scan"),
    ("semgrep", "sast", "Polyglot static analysis rules"),
    ("hadolint", "container", "Dockerfile linting"),
    ("checkov", "iac", "Terraform/K8s/CloudFormation misconfiguration scan"),
    ("bandit", "sast", "Python security linter"),
    ("gosec", "sast", "Go security linter"),
    ("npm", "deps", "Node dependency audit (npm audit)"),
    ("pip-audit", "deps", "Python dependency vulnerability audit"),
    ("cargo", "deps", "Rust dependency audit (cargo audit if installed)"),
]

# Base categories per domain (subset of each domain's Stack quick-map).
DOMAIN_BASE_CATEGORIES: dict[str, list[str]] = {
    "backend": [
        "web-api-security",
        "authentication",
        "authorization-access-control",
        "secrets-crypto",
        "api-design",
        "correctness-pitfalls",
        "testing-strategy",
        "security-practices",
    ],
    "frontend": [
        "web-client-security",
        "secrets-crypto",
        "seo-web-quality",
        "compliance-privacy",
    ],
    "infrastructure": [
        "cicd-pipeline-security",
        "cloud-network",
        "containers-k8s",
        "deployment-release",
        "supply-chain",
        "secrets-crypto",
    ],
    "data": [
        "database",
        "data-pipelines",
        "messaging-async",
        "compliance-privacy",
    ],
    "reliability": [
        "observability",
        "resilience",
        "scaling-capacity",
        "sre-incidents",
    ],
    "mobile": [
        "mobile",
        "authentication",
        "secrets-crypto",
        "compliance-privacy",
    ],
    "iot-embedded": [
        "iot-embedded",
        "authentication",
        "secrets-crypto",
        "supply-chain",
    ],
    "governance": [
        "compliance-privacy",
        "security-practices",
        "supply-chain",
    ],
    "government-compliance": [
        "regulatory-frameworks",
        "hardening-benchmarks",
        "compliance-privacy",
    ],
}


def _walk_repo(repo: pathlib.Path, max_files: int = 5000) -> list[pathlib.Path]:
    """Collect relative paths inside `repo`, skipping vendor/build directories."""
    found: list[pathlib.Path] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = pathlib.Path(dirpath).relative_to(repo)
        for name in sorted(filenames):
            found.append(rel_dir / name)
            if len(found) >= max_files:
                return found
    return found


def detect_tools() -> dict[str, list[dict[str, str]]]:
    """Probe PATH for optional scanners from references/tooling.md."""
    available: list[dict[str, str]] = []
    missing: list[dict[str, str]] = []
    for cmd, kind, purpose in OPTIONAL_TOOLS:
        path = shutil.which(cmd)
        entry = {"tool": cmd, "class": kind, "purpose": purpose}
        if path:
            entry["path"] = path
            available.append(entry)
        else:
            missing.append(entry)
    return {"available": available, "missing": missing}


def triage_repo(repo: pathlib.Path) -> dict[str, object]:
    """Inspect `repo` and return detected signals, domains, categories, tools."""
    rel_paths = _walk_repo(repo)
    rel_strs = [str(p).replace("\\", "/") for p in rel_paths]
    names = {p.name for p in rel_paths}
    suffixes = {p.suffix.lower() for p in rel_paths}

    known_cats = {p.stem for p in CATEGORIES_DIR.glob("*.md")}
    known_doms = {p.stem for p in DOMAINS_DIR.glob("*.md")}

    signals: list[str] = []
    domains: set[str] = set()
    extra_cats: set[str] = set()

    # Backend signals
    backend_manifests = {"pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml",
                         "pom.xml", "build.gradle", "Gemfile", "composer.json"}
    if names & backend_manifests or any(
        s.endswith((".py", ".go", ".rs", ".java", ".kt", ".rb", ".cs")) for s in rel_strs
    ):
        domains.add("backend")
        signals.append("server-side source or manifest detected")

    # Package.json inspection (frontend vs backend vs both)
    pkg_path = repo / "package.json"
    if pkg_path.exists():
        try:
            pkg_text = pkg_path.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            pkg_text = ""
        if any(k in pkg_text for k in ("react", "vue", "svelte", "next", "vite", "angular", "astro")):
            domains.add("frontend")
            signals.append("frontend framework in package.json")
        if any(k in pkg_text for k in ("express", "fastify", "koa", "nestjs", "hono", "apollo-server")):
            domains.add("backend")
            signals.append("Node backend framework in package.json")
        if any(k in pkg_text for k in ("react-native", "expo", "capacitor")):
            domains.add("mobile")
            signals.append("mobile framework in package.json")
        if not (domains & {"frontend", "backend", "mobile"}):
            domains.add("backend")
            signals.append("package.json present")

    # Frontend static signals
    if any(n in names for n in ("index.html", "vite.config.ts", "vite.config.js", "next.config.js", "next.config.mjs")):
        domains.add("frontend")
        signals.append("web frontend entrypoint/config detected")

    # Infrastructure / CI / IaC / Containers
    has_workflows = any(s.startswith(".github/workflows/") for s in rel_strs)
    has_docker = any(p.name == "Dockerfile" or p.name.startswith("Dockerfile.") or p.name in ("docker-compose.yml", "docker-compose.yaml", "compose.yml") for p in rel_paths)
    has_tf = ".tf" in suffixes
    has_k8s = any("k8s" in s or "helm" in s or p.name == "Chart.yaml" for s, p in zip(rel_strs, rel_paths))
    if has_workflows or has_docker or has_tf or has_k8s:
        domains.add("infrastructure")
        if has_workflows:
            signals.append("GitHub Actions workflows detected")
            extra_cats.add("cicd-pipeline-security")
        if has_docker or has_k8s:
            signals.append("container/Kubernetes artifacts detected")
            extra_cats.add("containers-k8s")
        if has_tf:
            signals.append("Terraform IaC detected")
            extra_cats.add("cloud-network")

    # Data / DB / migrations
    if ".sql" in suffixes or any("migrations" in s or "prisma" in s or "alembic" in s for s in rel_strs):
        domains.add("data")
        extra_cats.add("database")
        signals.append("SQL/database migration files detected")

    # Mobile native signals
    if any(n in names for n in ("AndroidManifest.xml", "Info.plist", "pubspec.yaml")):
        domains.add("mobile")
        signals.append("native/Flutter mobile manifest detected")

    # Embedded / IoT signals
    if any(n in names for n in ("platformio.ini", "sdkconfig", "Kconfig")) or any(
        s.endswith((".ino", ".ld")) for s in rel_strs
    ):
        domains.add("iot-embedded")
        signals.append("embedded/firmware build files detected")

    # Targeted category triggers from manifest/repo filenames
    if any(re.search(r"(openai|anthropic|langchain|llama|prompt|agent)", s, re.I) for s in rel_strs):
        extra_cats.add("ai-llm")
        signals.append("AI/LLM filenames detected")
    if any(re.search(r"(stripe|billing|payment|checkout|invoice)", s, re.I) for s in rel_strs):
        extra_cats.add("payments-fraud")
        signals.append("payment/billing files detected")
    if any(re.search(r"(redis|cache|memcached)", s, re.I) for s in rel_strs):
        extra_cats.add("caching")
        domains.add("reliability")
        signals.append("caching files detected")
    if any(n in names for n in ("README.md", "CONTRIBUTING.md", "CHANGELOG.md")):
        extra_cats.add("documentation-quality")

    # Fallback if nothing specific matched (e.g., docs/markdown-only repo)
    if not domains:
        domains.add("governance")
        signals.append("no stack-specific manifests detected; defaulting to governance")

    selected_domains = sorted(d for d in domains if d in known_doms)
    selected_cats: set[str] = set()
    for dom in selected_domains:
        selected_cats.update(DOMAIN_BASE_CATEGORIES.get(dom, []))
    selected_cats.update(extra_cats)
    ordered_cats = sorted(c for c in selected_cats if c in known_cats)

    tools = detect_tools()
    return {
        "repo": str(repo.resolve()),
        "files_scanned": len(rel_paths),
        "signals": signals,
        "domains": selected_domains,
        "categories": ordered_cats,
        "tools": tools,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Triage a target repository for codebase-review."
    )
    parser.add_argument("repo", type=pathlib.Path, help="Path to target repository")
    parser.add_argument("--json", action="store_true", dest="as_json",
                        help="Emit machine-readable JSON")
    args = parser.parse_args(argv)

    if not args.repo.exists() or not args.repo.is_dir():
        print(f"error: target repo directory not found: {args.repo}", file=sys.stderr)
        return 1

    result = triage_repo(args.repo)
    if args.as_json:
        print(json.dumps(result, indent=2))
        return 0

    print(f"Target:     {result['repo']} ({result['files_scanned']} files scanned)")
    print(f"Domains:    {', '.join(result['domains'])}")  # type: ignore[arg-type]
    print(f"Categories: {', '.join(result['categories'])}")  # type: ignore[arg-type]
    if result["signals"]:
        print("Signals:")
        for sig in result["signals"]:  # type: ignore[attr-defined]
            print(f"  - {sig}")
    tools = result["tools"]  # type: ignore[assignment]
    avail = [t["tool"] for t in tools["available"]]
    miss = [t["tool"] for t in tools["missing"]]
    print(f"Tools available: {', '.join(avail) if avail else 'none'}")
    print(f"Tools missing:   {', '.join(miss) if miss else 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
