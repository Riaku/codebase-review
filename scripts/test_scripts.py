#!/usr/bin/env python3
"""Unit tests for codebase-review orchestration scripts (stdlib unittest only)."""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import category_slugs
import gen_artifacts
import merge_findings
import prescan
import triage


class TestGenArtifacts(unittest.TestCase):
    def test_compact_body_strips_why_and_references(self) -> None:
        body = (
            "# CI Action Pinning\n\n"
            "**MUST** pin actions to full commit SHAs.\n\n"
            "**Why:** Mutable tags can be hijacked.\n"
            "**Detect:** Grep `.github/workflows/*.yml` for `uses:`.\n"
            "**References:** CWE-829, SLSA\n"
        )
        compact = gen_artifacts.compact_body(body, slug="ci-action-pinning")
        self.assertIn("# CI Action Pinning (`ci-action-pinning`)", compact)
        self.assertIn("**MUST** pin actions to full commit SHAs.", compact)
        self.assertIn("**Detect:** Grep `.github/workflows/*.yml` for `uses:`.", compact)
        self.assertNotIn("**Why:**", compact)
        self.assertNotIn("**References:**", compact)

    def test_dispatch_mode_dedupe_chunking_and_exclude(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            prescan = tmp_path / "prescan.jsonl"
            prescan.write_text(
                json.dumps({"slug": "ci-action-pinning", "verdict": "pass"}) + "\n",
                encoding="utf-8",
            )
            out_dir = tmp_path / "out"
            rc = gen_artifacts.main([
                "--categories", "cicd-pipeline-security,supply-chain",
                "--depth", "quick",
                "--compact",
                "--dedupe",
                "--max-items", "15",
                "--exclude-jsonl", str(prescan),
                "--out", str(out_dir),
            ])
            self.assertEqual(rc, 0)
            manifest_path = out_dir / "dispatch-plan.json"
            self.assertTrue(manifest_path.exists())
            plan = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(plan["depth"], "quick")
            self.assertTrue(plan["compact"])
            self.assertTrue(plan["dedupe"])
            all_slugs: list[str] = []
            for chunk in plan["chunks"]:
                self.assertLessEqual(len(chunk["slugs"]), 15)
                self.assertTrue(pathlib.Path(chunk["bundle_path"]).exists())
                all_slugs.extend(chunk["slugs"])
            # Dedupe guarantees no slug appears in two chunks.
            self.assertEqual(len(all_slugs), len(set(all_slugs)))
            # Excluded slug must not appear in any chunk.
            self.assertNotIn("ci-action-pinning", all_slugs)


class TestCategorySlugs(unittest.TestCase):
    def test_manifest_chunk_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            out_dir = tmp_path / "out"
            gen_artifacts.main([
                "--categories", "caching",
                "--compact",
                "--out", str(out_dir),
            ])
            manifest = out_dir / "dispatch-plan.json"
            plan = json.loads(manifest.read_text(encoding="utf-8"))
            slugs = plan["chunks"][0]["slugs"]
            findings = tmp_path / "findings.jsonl"
            findings.write_text(
                "\n".join(json.dumps({"slug": s, "verdict": "pass"}) for s in slugs)
                + "\n",
                encoding="utf-8",
            )
            rc = category_slugs.main([
                "--manifest", str(manifest),
                "--chunk", "caching",
                "--check", str(findings),
            ])
            self.assertEqual(rc, 0)


class TestMergeFindings(unittest.TestCase):
    def test_dedupe_severity_conflict_missing_and_verdict(self) -> None:
        scope = {
            "idor": "authorization-access-control",
            "missing-auth-middleware": "authorization-access-control",
            "sql-injection": "web-api-security",
            "csrf-protection": "web-api-security",
        }
        records = [
            {
                "slug": "idor",
                "verdict": "fail",
                "severity": "high",
                "evidence": "src/api.py:42 — missing owner check",
                "recommendation": "MUST verify resource ownership.",
            },
            {
                "slug": "missing-auth-middleware",
                "verdict": "fail",
                "severity": "medium",
                "evidence": "src/api.py:42 — route lacks auth decorator",
                "recommendation": "MUST attach auth middleware.",
            },
            {"slug": "sql-injection", "verdict": "pass"},
            {"slug": "bogus-slug", "verdict": "fail", "severity": "critical",
             "evidence": "x.py:1 — nope", "recommendation": "drop me"},
        ]
        merged = merge_findings.merge_records(records, scope)
        # Same file:line merged into one finding, higher severity wins.
        self.assertEqual(len(merged["fails"]), 1)
        self.assertEqual(merged["fails"][0]["severity"], "high")
        self.assertEqual(merged["fails"][0]["related_slugs"], ["missing-auth-middleware"])
        self.assertEqual(merged["fails"][0]["severity_conflict"], ["high", "medium"])
        # Missing slug becomes needs-human; unknown slug dropped.
        self.assertEqual(merged["missing_slugs"], ["csrf-protection"])
        self.assertEqual(merged["unknown_slugs"], ["bogus-slug"])
        self.assertEqual(merged["verdict"], "SHIP-WITH-CONDITIONS")

        report = merge_findings.render_report(
            merged,
            repo_name="demo",
            domains="backend",
            categories=["authorization-access-control", "web-api-security"],
            depth="quick",
            date_str="2026-12-20",
        )
        self.assertIn("## Verdict: SHIP-WITH-CONDITIONS", report)
        self.assertIn("Severity conflict: high vs medium", report)
        self.assertIn("**csrf-protection**", report)
        self.assertIn("`bogus-slug`", report)


class TestTriageAndPrescan(unittest.TestCase):
    def test_triage_detects_domains_and_categories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            (repo / "package.json").write_text(
                '{"dependencies": {"express": "4.0.0", "react": "18.0.0"}}',
                encoding="utf-8",
            )
            wf_dir = repo / ".github" / "workflows"
            wf_dir.mkdir(parents=True)
            (wf_dir / "ci.yml").write_text("name: ci\n", encoding="utf-8")
            (repo / "Dockerfile").write_text("FROM node:20\nUSER node\n", encoding="utf-8")

            res = triage.triage_repo(repo)
            self.assertIn("backend", res["domains"])
            self.assertIn("frontend", res["domains"])
            self.assertIn("infrastructure", res["domains"])
            self.assertIn("cicd-pipeline-security", res["categories"])
            self.assertIn("containers-k8s", res["categories"])
            self.assertIn("available", res["tools"])

    def test_prescan_stdlib_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            wf_dir = repo / ".github" / "workflows"
            wf_dir.mkdir(parents=True)
            (wf_dir / "ci.yml").write_text(
                "jobs:\n  test:\n    steps:\n      - uses: actions/checkout@v4\n",
                encoding="utf-8",
            )
            (repo / "Dockerfile").write_text(
                "FROM python:latest\nCMD [\"python3\"]\n",
                encoding="utf-8",
            )
            (repo / "package.json").write_text('{"name": "demo"}', encoding="utf-8")

            records = prescan.run_prescan(repo, tools_arg="none", include_stdlib=True)
            by_slug = {r["slug"]: r for r in records}
            self.assertEqual(by_slug["ci-action-pinning"]["verdict"], "fail")
            self.assertEqual(by_slug["mutable-image-tag-pinning"]["verdict"], "fail")
            self.assertEqual(by_slug["non-root-containers"]["verdict"], "fail")
            self.assertEqual(by_slug["lockfiles"]["verdict"], "fail")


if __name__ == "__main__":
    unittest.main()
