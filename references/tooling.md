# Tooling reference: scanners and security tools

Curated map of widely used tools referenced by checklist items. Tool names in
`Detect:` lines point here: each item names the tools that check it in its own
`Detect:` line, so there is no central tool-to-issue index to keep in step.
This list is advisory, not exhaustive; presence of a tool does not imply
endorsement, and you can substitute any tool with an equivalent from the same
class.

## Tooling requirements and auto-detection

| Layer | Requirement | Behavior |
|---|---|---|
| Core checklist (`SKILL.md`, `issues/`) | None | Works by hand or in any agent harness with zero scripts. |
| Orchestration (`scripts/triage.py`, `gen_artifacts.py`, `category_slugs.py`, `merge_findings.py`) | Python 3.10+ stdlib | Zero third-party packages required. |
| Optional pre-scan (`scripts/prescan.py`) | Python 3.10+ stdlib (plus pre-existing scanners on `PATH`) | Opt-in. Runs high-confidence stdlib configuration checks (such as `ci-action-pinning`, `env-in-gitignore`, `mutable-image-tag-pinning`, `non-root-containers`, and `lockfiles`; see `scripts/prescan.py`) and, when `--tools auto` is passed, invokes already-installed `gitleaks` or `trivy` in read-only mode. Never installs packages or downloads binaries; any tool not on `PATH` is skipped and those items remain in the LLM sub-agent bundles. |

Run `python3 scripts/triage.py <repo>` to check which tools from its curated
probe subset (including `rg` for fast pattern pre-filtering, `hadolint`, and
key scanners below) are already available on `PATH` in the current environment.

## Static analysis (SAST)

| Tool | Class | What it checks |
|---|---|---|
| Semgrep | SAST, polyglot, rule-driven | Custom and community security rules across many languages |
| CodeQL | SAST, query engine (GitHub) | Dataflow and taint analysis, deep vulnerability queries |
| SonarQube / SonarCloud | SAST and quality gate | Bugs, code smells, security hotspots, coverage |
| Bandit | SAST (Python) | Python-specific insecure patterns |
| Brakeman | SAST (Rails) | Rails application vulnerabilities |
| gosec | SAST (Go) | Go security problems |
| Staticcheck | Static (Go) | Correctness and performance lints (complements gosec) |
| Clippy | Static (Rust) | Rust lints including safety patterns |
| ESLint security plugins | Static (JS/TS) | `eslint-plugin-security`, `eslint-plugin-react` XSS rules |
| SpotBugs + Find Security Rules | SAST (JVM) | Java and Kotlin security bugs |
| Megalinter | Meta-linter | Orchestrates many linters and scanners in one CI job |
| pre-commit | Meta-hook runner | Runs linters and scanners pre-commit |

## Dead code and architecture boundaries

| Tool | Class | What it checks |
|---|---|---|
| Vulture | Dead code (Python) | Unused functions, variables, imports, attributes |
| Knip | Dead code (JS/TS) | Unused files, exports, types, dependencies |
| deadcode | Dead code (Go) | Unreachable functions from the call graph |
| Staticcheck U1000 | Dead code (Go) | Unused unexported identifiers |
| deptry | Unused dependencies (Python) | Declared-but-unused and used-but-undeclared dependencies |
| import-linter | Architecture boundary (Python) | Import cycles, layer and independence contracts |
| dependency-cruiser | Architecture boundary (JS/TS) | Forbidden and circular dependencies, layer rules |
| ArchUnit | Architecture boundary (JVM) | Layering, cycles, and dependency direction as tests |
| madge | Cycle detection (JS/TS) | Circular dependency report |

## Code complexity and performance gates

| Tool | Class | What it checks |
|---|---|---|
| Radon | Cyclomatic complexity, maintainability index (Python) | Per-function rank, blocks, average complexity |
| Ruff C901 / mccabe | Cyclomatic complexity (Python) | Functions above a configured `max-complexity` |
| ESLint complexity rules | Complexity, depth, size (JS/TS) | `complexity`, `max-depth`, `max-lines-per-function`, `max-statements` |
| gocyclo / golangci-lint cyclop | Cyclomatic complexity (Go) | Functions over threshold, package averages |
| PMD / Checkstyle CyclomaticComplexity | Complexity (JVM) | Method and class complexity, NPath, nesting depth |
| SonarQube cognitive complexity | Cognitive complexity (multi-language) | Nesting-weighted complexity, duplication, function size |
| pytest-benchmark | Micro-benchmark runner (Python) | Timing distributions with saved JSON baseline |
| criterion | Benchmark runner (Rust) | Statistical comparison against previous run |
| benchstat | Benchmark comparison (Go) | Significance-tested deltas between `go test -bench` runs |
| k6 | Load and threshold testing | p95/p99 and error-rate thresholds as pass/fail gates |
| github-action-benchmark | Benchmark regression gate (CI) | Fails PRs whose benchmark delta exceeds a set threshold |

## Secret scanning

| Tool | Class | What it checks |
|---|---|---|
| Gitleaks | Secret scanner (git history and working tree) | API keys, tokens, private keys by regex and entropy |
| TruffleHog | Secret scanner | Credentials and verified live-key detection |
| detect-secrets (Yelp) | Secret scanner and baseline | Pre-commit secret detection with baseline file |
| git-secrets | Git hook scanner | Blocks secrets at commit |
| GitHub Push Protection | Platform-side | Blocks secrets at push, organization-wide |

## Dependency and supply-chain scanning

| Tool | Class | What it checks |
|---|---|---|
| Trivy | Unified scanner | Dependencies, containers, IaC, secrets, misconfigurations |
| Grype | Container and filesystem vulnerability scanner | Image layers versus vulnerability databases |
| osv-scanner | OSV.dev-backed scanner | Ecosystem-agnostic dependency CVEs |
| OWASP Dependency-Check | Java-focused dependency scanner | Maven, Gradle, and NuGet CVE matching |
| npm audit / pnpm audit | Node dependency scanner | package-lock vulnerabilities |
| pip-audit | Python dependency scanner | PyPI vulnerabilities |
| cargo audit / cargo deny | Rust dependency scanner | RustSec advisory database, license policy |
| Snyk | SaaS SAST and dependencies | Dependencies, containers, IaC, code |
| Renovate / Dependabot | Update automation | Keeps dependencies patched (a control, not a scanner) |

## SBOM, signing, and provenance

| Tool | Class | What it checks |
|---|---|---|
| Syft | SBOM generator | Container and filesystem inventory (CycloneDX/SPDX) |
| cosign | Artifact signing | Container and image signing and verification (Sigstore) |
| Sigstore / Fulcio / Rekor | PKI and transparency | Keyless signing, public audit log |
| in-toto | Supply-chain attestation | Step and attestation framework (SLSA substrate) |
| SLSA provenance generators | Provenance | Build-level provenance (GitHub Actions, BuildKit) |

## IaC and cloud configuration scanning

| Tool | Class | What it checks |
|---|---|---|
| Checkov | IaC scanner | Terraform, CloudFormation, Kubernetes, and Helm misconfigurations |
| tfsec | IaC scanner (Terraform; merged into Trivy) | Terraform security risks |
| terrascan | IaC scanner | Multi-provider policy checks |
| hadolint | Container linter | Dockerfile best-practice and security checks |
| kube-score / kube-linter (Datadog) | Kubernetes manifest linting | Hardening best practices |
| kubesec | Kubernetes risk scoring | Security risk analysis on manifests |
| Prowler | CSPM | AWS, Azure, GCP, and Kubernetes versus CIS, FedRAMP, and PCI |
| ScoutSuite | Multi-cloud audit | Cloud posture reporting |
| CloudSploit | Cloud posture | AWS, Azure, and GCP misconfigurations |
| IAM Access Analyzer (AWS) | IAM analysis | Resource-policy reachability |
| policy_sentry | IAM design | Least-privilege policy builder, dangerous-policy lint |
| driftctl / Terraform drift plans | Drift detection | Live cloud versus IaC diff |

## Dynamic testing (DAST) and web assessment

| Tool | Class | What it checks |
|---|---|---|
| OWASP ZAP | DAST | Automated web application scanning, CI integration |
| Burp Suite (Pro/Community) | DAST and manual proxy | Web request interception, scanner |
| Nuclei | Template-based scanner | CVE and pattern checks at scale (also recon) |
| Nikto | Legacy web scanner | Server misconfigurations, dangerous files |
| Arachni | DAST framework | Crawler and scanner (maintenance paused) |
| sqlmap | Specialized DAST | SQL injection verification |
| dalfox | Specialized DAST | XSS scanner (reflected and DOM) |
| ffuf / wfuzz | Fuzzers (content and API) | Directory and parameter fuzzing |
| httpx / katana | Crawlers | HTTP probing, URL discovery |

## Runtime and container detection

| Tool | Class | What it checks |
|---|---|---|
| Falco | Runtime threat detection (eBPF) | Syscall anomalies, reverse shells, file changes |
| Tetragon (Cilium) | eBPF enforcement | Network and process observability and enforcement |
| Sysdig Secure / OSS sysdig | Runtime and forensics | Container syscalls, drift, policies |
| Tracee (Aqua) | eBPF runtime | Host and container attack signatures |
| Docker Bench for Security | Host check | CIS Docker benchmark runner |
| kube-bench | Node check | CIS Kubernetes benchmark runner |
| Lynis | Host audit | Linux host hardening scan |
| Panther / Sysdig Cloud SIEM | Cloud SIEM | Log-based detection (class) |

## Fuzzing

| Tool | Class | What it checks |
|---|---|---|
| AFL++ | Coverage-guided fuzzer | Binaries and parsers, file and network formats |
| libFuzzer | In-process fuzzer (C/C++) | Library entry points |
| go-fuzz / native go fuzz | Fuzzer (Go) | Go functions |
| Jazzer | Fuzzer (JVM) | Java code, OSS-Fuzz integration |
| cargo-fuzz / honggfuzz-rs | Fuzzer (Rust) | Rust functions |
| Atheris | Fuzzer (Python) | Python code (libFuzzer-backed) |

## Recon and external attack surface

| Tool | Class | What it checks |
|---|---|---|
| Amass | Subdomain enumeration | Attack-surface discovery |
| Subfinder | Subdomain enumeration | Passive and active subdomain discovery |
| Shodan / Censys | Internet-wide scan | Exposed services fingerprinting |
| ProjectDiscovery suite (httpx, nuclei, naabu) | Recon and scan | Live hosts, ports, templates |
| CloudBrute | Cloud bucket hunting | Exposed storage and buckets |

## Cost and capacity

| Tool | Class | What it checks |
|---|---|---|
| AWS Cost Allocation Tags | Spend attribution | Which tag keys are activated as billing dimensions |
| GCP labels and billing export | Spend attribution | Label keys on resources, per-label cost in BigQuery export |
| Azure tags and Cost Management | Spend attribution | Tag inheritance, cost by tag or resource group |
| Infracost | IaC cost diff | Monthly cost delta on a pull request before merge |
| metrics-server / `kubectl top` | Utilization | Live CPU and memory use per pod and node |
| Vertical Pod Autoscaler | Right-sizing | Recommended requests from observed history |
| Goldilocks | Right-sizing | VPA recommendations across every namespace in a cluster |
| KEDA ScaledObject | Idle reclamation | Scale to zero on a queue or request signal |
| Karpenter consolidation | Idle reclamation | Whether under-used nodes are removed automatically |

## Usage notes for reviewers

- Prefer running 2–3 complementary classes (SAST, secret scanning, and
  dependency scanning) over one "everything" tool; each class misses what
  others catch.
- Tool output is input to findings, not the finding itself: ground every
  finding in `file:line` you read, per the skill's verification rule.
- Pin scanner versions and rule bundles in CI for reproducibility
  (see [ci-action-pinning](../issues/ci-action-pinning.md)).
- False-positive triage is part of the review; record suppressed findings with
  justification rather than deleting them.
