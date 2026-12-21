#!/usr/bin/env python3
"""Optional deterministic pre-scan for codebase-review.

Runs a small, high-confidence set of zero-dependency stdlib checks plus any
already-installed external scanners (opt-in via ``--tools``) and emits findings
in the uniform codebase-review JSONL contract so ``gen_artifacts.py
--exclude-jsonl`` and ``merge_findings.py`` can consume them directly.

This script is strictly read-only and NEVER installs packages or downloads
binaries. Any tool not present on ``PATH`` is skipped so the corresponding
checklist items stay in the LLM sub-agent bundles.

Example:
    python3 scripts/prescan.py /path/to/repo --out bundles/prescan.jsonl
    python3 scripts/prescan.py /path/to/repo --tools auto --out bundles/prescan.jsonl
    python3 scripts/prescan.py /path/to/repo --tools none --out bundles/prescan.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", "target",
    ".venv", "venv", "__pycache__", ".next", ".terraform",
}

USES_TAG_RE = re.compile(
    r"^\s*-?\s*uses:\s*['\"]?(?P<action>[^@'\"\s#]+)@(?P<ref>[^'\"\s#]+)"
)
FULL_SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
DOCKER_FROM_RE = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(?P<image>\S+)", re.I)
DOCKER_USER_RE = re.compile(r"^\s*USER\s+(?P<user>\S+)", re.I)


def _rec(slug: str, verdict: str, severity: str = "", evidence: str = "",
         recommendation: str = "", by: str = "script") -> dict[str, object]:
    if verdict in ("pass", "not-applicable"):
        return {"slug": slug, "verdict": verdict, "by": by}
    return {
        "slug": slug,
        "verdict": verdict,
        "severity": severity,
        "evidence": evidence,
        "recommendation": recommendation,
        "by": by,
    }


def _find_files(repo: pathlib.Path) -> list[pathlib.Path]:
    found: list[pathlib.Path] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = pathlib.Path(dirpath).relative_to(repo)
        for name in sorted(filenames):
            found.append(rel_dir / name)
    return found


def check_ci_action_pinning(repo: pathlib.Path) -> list[dict[str, object]]:
    wf_dir = repo / ".github" / "workflows"
    if not wf_dir.is_dir():
        return [_rec("ci-action-pinning", "not-applicable")]
    workflows = sorted(
        list(wf_dir.glob("*.yml")) + list(wf_dir.glob("*.yaml"))
    )
    if not workflows:
        return [_rec("ci-action-pinning", "not-applicable")]

    findings: list[dict[str, object]] = []
    for wf in workflows:
        rel = str(wf.relative_to(repo)).replace("\\", "/")
        for lineno, line in enumerate(wf.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            match = USES_TAG_RE.match(line)
            if not match:
                continue
            action = match.group("action")
            ref = match.group("ref")
            if action.startswith("./") or action.startswith("docker://"):
                continue
            if not FULL_SHA_RE.match(ref):
                findings.append(_rec(
                    "ci-action-pinning",
                    "fail",
                    severity="high",
                    evidence=f"{rel}:{lineno} — uses: {action}@{ref} (mutable ref)",
                    recommendation="MUST reference third-party actions by full commit SHA, not a mutable tag.",
                ))
    return findings or [_rec("ci-action-pinning", "pass")]


def check_env_in_gitignore(repo: pathlib.Path, rel_files: list[pathlib.Path]) -> list[dict[str, object]]:
    tracked_env: list[str] = []
    if (repo / ".git").exists() and shutil.which("git"):
        res = subprocess.run(
            ["git", "ls-files"],
            cwd=repo, capture_output=True, text=True, check=False,
        )
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                name = pathlib.Path(line).name
                if name == ".env" or (name.startswith(".env.") and not name.endswith((".example", ".sample", ".template"))):
                    tracked_env.append(line)

    if tracked_env:
        return [
            _rec(
                "env-in-gitignore",
                "fail",
                severity="high",
                evidence=f"{p}:1 — dotenv file is tracked in git",
                recommendation="MUST remove tracked .env files and list .env in .gitignore.",
            )
            for p in sorted(tracked_env)
        ]

    gitignore = repo / ".gitignore"
    has_env_file = any(p.name == ".env" or p.name.startswith(".env.") for p in rel_files)
    if gitignore.exists():
        lines = [ln.strip() for ln in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines()]
        if any(ln in (".env", "/.env", ".env*", "*.env") for ln in lines):
            return [_rec("env-in-gitignore", "pass")]
        if has_env_file:
            return [_rec(
                "env-in-gitignore",
                "fail",
                severity="medium",
                evidence=".gitignore:1 — .env files present in workspace without a .gitignore entry",
                recommendation="MUST add .env to .gitignore so local secrets are never committed.",
            )]
    return []


def check_dockerfiles(repo: pathlib.Path, rel_files: list[pathlib.Path]) -> list[dict[str, object]]:
    dockerfiles = [
        p for p in rel_files
        if p.name == "Dockerfile" or p.name.startswith("Dockerfile.")
    ]
    if not dockerfiles:
        return [
            _rec("mutable-image-tag-pinning", "not-applicable"),
            _rec("non-root-containers", "not-applicable"),
        ]

    tag_findings: list[dict[str, object]] = []
    user_findings: list[dict[str, object]] = []

    for rel_p in dockerfiles:
        rel = str(rel_p).replace("\\", "/")
        text = (repo / rel_p).read_text(encoding="utf-8", errors="ignore")
        last_user: tuple[int, str] | None = None
        last_from_line = 1
        for lineno, line in enumerate(text.splitlines(), start=1):
            from_m = DOCKER_FROM_RE.match(line)
            if from_m:
                last_from_line = lineno
                image = from_m.group("image")
                if image.lower() != "scratch" and not image.startswith("$") and "@sha256:" not in image:
                    if ":" not in image or image.endswith(":latest"):
                        tag_findings.append(_rec(
                            "mutable-image-tag-pinning",
                            "fail",
                            severity="medium",
                            evidence=f"{rel}:{lineno} — FROM {image} uses mutable/unpinned tag",
                            recommendation="MUST pin container base images by immutable digest or explicit version tag, never :latest.",
                        ))
            user_m = DOCKER_USER_RE.match(line)
            if user_m:
                last_user = (lineno, user_m.group("user"))

        if last_user is None:
            user_findings.append(_rec(
                "non-root-containers",
                "fail",
                severity="medium",
                evidence=f"{rel}:{last_from_line} — Dockerfile sets no non-root USER",
                recommendation="MUST run container processes as a non-root USER.",
            ))
        elif last_user[1].split(":")[0].lower() in ("root", "0"):
            user_findings.append(_rec(
                "non-root-containers",
                "fail",
                severity="medium",
                evidence=f"{rel}:{last_user[0]} — final USER is {last_user[1]}",
                recommendation="MUST run container processes as a non-root USER.",
            ))

    results: list[dict[str, object]] = []
    results.extend(tag_findings or [_rec("mutable-image-tag-pinning", "pass")])
    results.extend(user_findings or [_rec("non-root-containers", "pass")])
    return results


def check_lockfiles(repo: pathlib.Path) -> list[dict[str, object]]:
    pairs = [
        ("package.json", ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock")),
        ("Cargo.toml", ("Cargo.lock",)),
        ("go.mod", ("go.sum",)),
        ("Gemfile", ("Gemfile.lock",)),
    ]
    checked = 0
    findings: list[dict[str, object]] = []
    for manifest, locks in pairs:
        if (repo / manifest).exists():
            checked += 1
            if not any((repo / lk).exists() for lk in locks):
                findings.append(_rec(
                    "lockfiles",
                    "fail",
                    severity="medium",
                    evidence=f"{manifest}:1 — present without a committed lockfile ({', '.join(locks)})",
                    recommendation="MUST commit a lockfile for deterministic, auditable dependency builds.",
                ))
    if checked == 0:
        return []
    return findings or [_rec("lockfiles", "pass")]


def run_gitleaks(repo: pathlib.Path) -> list[dict[str, object]]:
    if not shutil.which("gitleaks"):
        return []
    res = subprocess.run(
        ["gitleaks", "detect", "--source", str(repo), "--no-git",
         "--report-format", "json", "--report-path", "-"],
        capture_output=True, text=True, check=False,
    )
    if res.returncode == 0:
        return [_rec("secret-scanning", "pass", by="gitleaks")]
    try:
        items = json.loads(res.stdout or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(items, list) or not items:
        return []
    findings: list[dict[str, object]] = []
    for item in items[:50]:
        f = item.get("File", "unknown")
        ln = item.get("StartLine", 1)
        rule = item.get("RuleID", "secret")
        findings.append(_rec(
            "secret-scanning",
            "fail",
            severity="critical",
            evidence=f"{f}:{ln} — gitleaks rule `{rule}` matched",
            recommendation="MUST remove exposed credentials, rotate them, and enforce secret scanning.",
            by="gitleaks",
        ))
    return findings


def run_trivy(repo: pathlib.Path) -> list[dict[str, object]]:
    if not shutil.which("trivy"):
        return []
    res = subprocess.run(
        ["trivy", "fs", "--quiet", "--format", "json",
         "--severity", "CRITICAL,HIGH", str(repo)],
        capture_output=True, text=True, check=False,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return []
    try:
        data = json.loads(res.stdout)
    except json.JSONDecodeError:
        return []
    findings: list[dict[str, object]] = []
    for result in data.get("Results", []) or []:
        target = result.get("Target", "manifest")
        for vuln in (result.get("Vulnerabilities") or [])[:50]:
            sev = str(vuln.get("Severity", "HIGH")).lower()
            if sev not in ("critical", "high", "medium", "low"):
                sev = "high"
            vid = vuln.get("VulnerabilityID", "CVE")
            pkg = vuln.get("PkgName", "package")
            fixed = vuln.get("FixedVersion") or "upgrade"
            findings.append(_rec(
                "dependency-vulnerabilities",
                "fail",
                severity=sev,
                evidence=f"{target}:1 — {vid} in {pkg} (fixed: {fixed})",
                recommendation="MUST remediate high/critical dependency vulnerabilities.",
                by="trivy",
            ))
    return findings or [_rec("dependency-vulnerabilities", "pass", by="trivy")]


SCANNER_RUNNERS = {
    "gitleaks": run_gitleaks,
    "trivy": run_trivy,
}


def run_prescan(repo: pathlib.Path, tools_arg: str = "none",
                include_stdlib: bool = True) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    if include_stdlib:
        rel_files = _find_files(repo)
        records.extend(check_ci_action_pinning(repo))
        records.extend(check_env_in_gitignore(repo, rel_files))
        records.extend(check_dockerfiles(repo, rel_files))
        records.extend(check_lockfiles(repo))

    if tools_arg and tools_arg.lower() != "none":
        if tools_arg.lower() == "auto":
            selected_tools = list(SCANNER_RUNNERS)
        else:
            selected_tools = [t.strip() for t in tools_arg.split(",") if t.strip()]
        for tool in selected_tools:
            runner = SCANNER_RUNNERS.get(tool)
            if runner is not None:
                records.extend(runner(repo))
    return records


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Run optional deterministic pre-scan checks and emit JSONL."
    )
    parser.add_argument("repo", type=pathlib.Path, help="Path to target repository")
    parser.add_argument("--tools", default="none",
                        help="External scanners to run if on PATH: none (default), auto, or comma-separated (gitleaks,trivy)")
    parser.add_argument("--no-stdlib", action="store_true",
                        help="Skip built-in zero-dependency stdlib config checks")
    parser.add_argument("--out", type=pathlib.Path, default=None,
                        help="Write JSONL to this path (default: stdout)")
    args = parser.parse_args(argv)

    if not args.repo.exists() or not args.repo.is_dir():
        print(f"error: target repo directory not found: {args.repo}", file=sys.stderr)
        return 1

    records = run_prescan(
        args.repo,
        tools_arg=args.tools,
        include_stdlib=not args.no_stdlib,
    )
    payload = "\n".join(json.dumps(r) for r in records) + ("\n" if records else "")
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
        print(f"wrote {len(records)} pre-scan record(s) to {args.out}")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
