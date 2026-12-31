# DevAid

<p align="center">
  <img src="https://img.shields.io/badge/DevAid-v0.5.0-7257ff?style=for-the-badge&logo=python&logoColor=white" alt="DevAid v0.5.0" />
  <img src="https://img.shields.io/badge/Local--first-Privacy--minded-16a34a?style=for-the-badge" alt="Local first" />
</p>

<p align="center">
  <strong>Build better. Debug smarter. Ship confidently.</strong>
  <br />
  A free, open-source developer toolkit for project diagnostics, security hygiene, and everyday workflows.
</p>

<p align="center">
  <a href="https://github.com/11kzpk-1906/DevAid/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/11kzpk-1906/DevAid?display_name=tag&label=latest%20release" /></a>
  <a href="https://github.com/11kzpk-1906/DevAid/blob/main/LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-blue.svg" /></a>
  <a href="https://github.com/11kzpk-1906/DevAid/actions/workflows/cli-tests.yml"><img alt="CLI tests" src="https://github.com/11kzpk-1906/DevAid/actions/workflows/cli-tests.yml/badge.svg" /></a>
  <a href="https://github.com/11kzpk-1906/DevAid/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/11kzpk-1906/DevAid?style=flat" /></a>
  <a href="https://github.com/11kzpk-1906/DevAid/issues"><img alt="GitHub issues" src="https://img.shields.io/github/issues/11kzpk-1906/DevAid" /></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" />
</p>

<p align="center">
  <a href="#get-started">Get started</a> ·
  <a href="#what-you-can-do">Features</a> ·
  <a href="#available-cli-commands">CLI reference</a> ·
  <a href="#browser-tools">Browser tools</a> ·
  <a href="#privacy-and-security">Privacy</a> ·
  <a href="#contributing">Contribute</a>
</p>

---

## What is DevAid?

**DevAid is a practical toolkit that helps developers inspect, understand, and improve software projects — without requiring a paid cloud service or AI API.**

It combines a Python command-line interface with lightweight browser utilities. Use the CLI for local project analysis, diagnostics, security checks, backups, snapshots, and reports. Use the browser tools for quick tasks such as inspecting JSON, comparing text, reviewing workflow files, and understanding Git commands.

DevAid is designed around three principles:

- **Local-first:** analyze project files on your machine by default.
- **Useful without AI:** core tools work without an AI model, subscription, or paid API.
- **Transparent:** network-dependent behavior is limited to features that explicitly need it, and diagnostic findings explain their limitations.

## What you can do

| Area | What DevAid helps with |
| --- | --- |
| **Project health** | Inspect project structure, languages, frameworks, dependencies, configuration, documentation, and environment setup. |
| **Security hygiene** | Find likely exposed secrets, review risky source patterns, inspect CI/container settings, and calculate a security posture score. |
| **Testing & delivery** | Detect common Python, JavaScript/TypeScript, Go, and Rust test files; check test readiness, review release metadata, inspect deployment configuration, validate Markdown links and changelog structure, and inspect OpenAPI contracts. |
| **Project safety nets** | Create and verify ZIP backups, restore into a new directory, and compare file-hash snapshots. |
| **Developer utilities** | Explore Git state, inspect APIs, generate SBOMs, review licenses, and export SARIF. |
| **Browser toolkit** | Use static utilities for JSON, YAML, regex, text diffs, Docker, GitHub workflows, README quality, and more. |

## Get started

### Download the latest release

**Current project version: DevAid v0.5.0.** The v0.5.0 release is being prepared; the tagged release workflow will publish standalone archives and SHA-256 checksums on the [GitHub Releases page](https://github.com/11kzpk-1906/DevAid/releases).

Download the archive that matches both your operating system and CPU architecture:

| Platform | Download | Architecture |
| --- | --- | --- |
| Windows | `devaid-windows-x64.zip` | x64 |
| Linux | `devaid-linux-x64.zip` | x64 |
| macOS | `devaid-macos-arm64.zip` | Apple Silicon (ARM64) |

[Browse all releases and checksums](https://github.com/11kzpk-1906/DevAid/releases).

### Run the standalone CLI

For a complete walkthrough covering downloads, checksums, extraction, PATH setup, and troubleshooting, see the [standalone installation guide](docs/standalone-installation.md).

1. Download the ZIP for your operating system from the release page.
2. Extract the ZIP to a folder.
3. Open a terminal in the extracted folder.
4. Run the executable:

**Windows (PowerShell):**
```powershell
.\devaid.exe --help
.\devaid.exe version
.\devaid.exe doctor .
```

**Linux:**
```bash
chmod +x ./devaid
./devaid --help
./devaid version
./devaid doctor .
```

**macOS (Apple Silicon):**
```bash
chmod +x ./devaid
./devaid --help
./devaid version
./devaid doctor .
```

If your shell cannot find the executable, run it from the extracted directory using the relative path shown above. You can optionally add that directory to your PATH.

### Verify release downloads

New automated releases include a `SHA256SUMS.txt` file alongside the ZIP archives. Download it into the same folder as the archive you want to verify.

**Linux:**
```bash
sha256sum --check SHA256SUMS.txt
```

**macOS:**
```bash
shasum -a 256 -c SHA256SUMS.txt
```

**Windows (PowerShell):** compare the hash printed by this command with the entry for your downloaded ZIP in `SHA256SUMS.txt`:
```powershell
Get-FileHash .\\devaid-windows-x64.zip -Algorithm SHA256
```

A matching SHA-256 value confirms the downloaded file matches the published checksum. It does not by itself prove who built the file or that the software is vulnerability-free.


> **Platform note:** the latest release publishes binaries for Windows x64, Linux x64, and macOS ARM64 (Apple Silicon). The CLI test workflow covers Windows, Ubuntu Linux, and macOS on Python 3.11. See the [platform support matrix](docs/platform-support.md) for verified coverage and untested combinations.

## Available CLI commands

Run `devaid --help` to see the commands available in your installed version. Commands that accept a project path generally use the current directory when you pass `.`. Network-dependent checks are opt-in and documented below.

| Command | Purpose |
| --- | --- |
| `devaid version` | Display the installed version. |
| `devaid welcome` (or `devaid welcome --path PATH`) | Open a guided first-run menu for common tasks. |
| `devaid update-check` | Check GitHub for the latest stable release without installing it. |

`devaid update-check` is read-only. If GitHub is unreachable, times out, rate-limits the request, or returns an unexpected response, the command prints an actionable message and exits with status `0`; update checks are informational and never block other CLI work or modify local files.

| `devaid backup --path PATH --output FILE` | Create a local ZIP project backup, excluding common secrets and generated folders. |
| `devaid backup-verify ARCHIVE` | Verify the backup manifest and file checksums. |
| `devaid restore ARCHIVE --destination PATH` | Restore a verified backup into a new directory without overwriting existing files. |
| `devaid snapshot --path PATH --output FILE` | Capture a local project snapshot with file sizes and SHA-256 hashes. |
| `devaid snapshot-compare BEFORE AFTER` | Compare snapshots and list added, modified, deleted, and unchanged files. |
| `devaid explain` | Explain supported programming errors and suggest troubleshooting steps. |
| `devaid analyze PATH` | Identify a broad range of project languages, frameworks, and package managers. |
| `devaid deps PATH` | Inspect dependency manifests offline. |
| `devaid deps-outdated PATH` | Review unpinned or unbounded dependency declarations. |
| `devaid deps-unused PATH` | Heuristically identify potentially unused dependencies. |
| `devaid deps-graph PATH` | Display direct dependency inventory and ecosystem relationships. |
| `devaid deps-health PATH` | Generate an offline dependency health score. |
| `devaid code analyze PATH` | Analyze complexity, duplication, TODO debt, large files, and maintainability. |
| `devaid code complexity PATH` | List highly complex Python functions. |
| `devaid code dead PATH` | Find potentially unused private module-level Python definitions. |
| `devaid code duplicates PATH` | Identify potentially duplicated source files. |
| `devaid code maintainability PATH` | Print an estimated maintainability score. |
| `devaid architecture analyze PATH` | Identify entry points and module relationships. |
| `devaid architecture map PATH` | Display static module import relationships. |
| `devaid architecture report --output FILE` | Export architecture findings as JSON. |
| `devaid license scan PATH` | Inventory dependency licenses. |
| `devaid license report --output FILE` | Export license findings as JSON. |
| `devaid license check PATH` | Check licenses against a `.devaid.toml` policy. |
| `devaid intelligence PATH --format table\|json` | Run the unified software intelligence analysis. |
| `devaid doctor PATH` | Run the full set of diagnostics against a local project directory. |
| `devaid doctor https://github.com/OWNER/REPOSITORY.git` | Clone a public HTTPS Git repository into a temporary directory and run the same project diagnostics. |
| `devaid suggest PATH` | Recommend practical project setup improvements. |
| `devaid test-doctor PATH` | Check test and CI readiness without running the test suite. |
| `devaid git PATH` | Review Git repository state without changing it. |
| `devaid release PATH` | Check release metadata and readiness. |
| `devaid performance PATH` | Run static performance-hygiene checks. |
| `devaid accessibility PATH` | Inspect HTML for common accessibility issues. |
| `devaid deploy PATH` | Review common deployment configuration files offline. |
| `devaid health PATH` | Generate a project health report. |
| `devaid config PATH` | Check common configuration and ignore-file hygiene. |
| `devaid env` | Report local development environment information. |
| `devaid api URL` | Send a read-only HTTP GET and inspect the response. |
| `devaid docs PATH` | Check documentation file and section completeness. |
| `devaid links PATH` | Check local Markdown links, file targets, and heading anchors without network access. |
| `devaid changelog-check PATH` | Validate Unreleased sections, dated release headings, duplicate versions, and escaped newlines. |
| `devaid openapi PATH` | Structurally validate discovered OpenAPI 3.x / Swagger 2.0 JSON documents. |
| `devaid env-template PATH` | Compare source-code environment-variable references with a template without reading `.env` values. |
| `devaid security PATH` | Scan local project files for common secret and security hygiene issues. |
| `devaid security-code PATH` | Scan Python and JavaScript/TypeScript source for selected risky coding patterns. |
| `devaid security-score PATH` | Calculate a weighted, local security posture score with actionable findings. |
| `devaid workflow-doctor PATH` | Review GitHub Actions permissions, action pinning, and checkout credential settings. |
| `devaid docker-doctor PATH` | Review Dockerfiles and Compose files for common security and reliability issues. |
| `devaid package-doctor PATH` | Check Python and Node.js manifests and lockfile consistency. |
| `devaid python-doctor PATH` | Review Python project structure and requirements hygiene. |
| `devaid javascript-doctor PATH` | Review Node.js metadata and project hygiene. |
| `devaid report PATH` | Export supported findings as Markdown or JSON. |
| `devaid sbom --path PATH` | Generate CycloneDX or SPDX dependency inventory. |
| `devaid secret-scan --path PATH` | Scan for selected credential patterns with redacted findings. |
| `devaid sarif --path PATH` | Export supported findings as SARIF 2.1.0. |
| `devaid licenses --path PATH` | Inventory declared dependency licenses without guessing. |
| `devaid git-review --path PATH` | Review staged and unstaged Git changes read-only. |
| `devaid coverage --path PATH` | Read existing coverage reports; `--run-tests` opts into executing pytest under coverage.py. |
| `devaid history --path PATH` / `history-compare BEFORE AFTER` | Save and compare local health scores, metadata-only findings, and recognized test-file metrics. |
| `devaid explore --path PATH` | Display a bounded project tree. |
| `devaid audit PATH` | Find common developer problems and show practical solutions. |
| `devaid plugins` | List installed analyzer plugins without importing plugin code. |
| `devaid plugin-run NAME PATH` | Explicitly load and run one installed analyzer plugin. |
| `devaid dashboard PATH` | Interactive menu for project intelligence, code analysis, audit, architecture, security, reports, migration, and plugins. |
| `devaid config-init PATH` | Create a starter `.devaid.toml` diagnostic profile. |

Snapshots are stored as local JSON files and contain relative paths, file sizes, and SHA-256 hashes, not file contents. Common secret files (such as `.env`, private keys, and credential files), version-control folders, virtual environments, caches, and dependency directories are excluded by default. Review the archive before sharing it. Restore requires a destination that does not already exist; DevAid never overwrites an existing project directory.

Remote Doctor requires Git to be installed and available on PATH. It currently accepts credential-free HTTPS clone URLs for public repositories. The clone is shallow, stored in a temporary directory, and removed after the report. Remote checks are static and read-only: DevAid does not run repository scripts, install dependencies, or upload source code. Machine-specific Environment diagnostics are omitted for remote scans.

Example:

```bash
devaid doctor https://github.com/owner/repository.git
```

Use `devaid COMMAND --help` for command-specific options.

## Install and run from source

For contributors or users who prefer running DevAid from Python:

**Requirements:** Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/11kzpk-1906/DevAid.git
cd DevAid
uv sync --extra dev
uv run devaid --help
uv run devaid doctor .
```

Run the development checks:

```bash
uv run ruff check .
uv run pytest
```

## Browser tools

The static browser-tools MVP in `web/` includes:

- JSON Inspector and Regex Tester
- URL Encoder / Decoder and line-based Text Diff
- YAML Validator
- Docker Compose Checker and Dockerfile Analyzer
- GitHub Actions Workflow Checker
- GitHub Repository Health Checker, Topics Analyzer, and Repository Scorecard
- README Analyzer and Markdown Previewer
- Git Command Explainer and `.gitignore` Generator
- Changelog Generator and Commit Message Assistant
- License Notes Guide
- Dependency Manifest Checker
- Environment Template Doctor
- API Response Inspector

Most tools process input in the browser tab. No backend is required, and project source files are not uploaded by these tools. The Repository Health Checker makes read-only requests to GitHub's public API. YAML parsing uses the open-source js-yaml parser loaded from jsDelivr, so an internet connection is needed for that tool.

**Limitations:** the Dependency Manifest Checker is not a vulnerability scanner; the License Notes Guide is not legal advice; the API Response Inspector does not send requests; and Dockerfile / Compose checks are heuristic rather than authoritative validators. The browser MVP does not execute the Python CLI or inspect local project folders.

To use the browser tools, open the files in the repository's `web/` directory. The tools and documentation can be hosted as static files.

## Security diagnostics

The CLI includes local, read-only security checks:

- `devaid security .` checks for likely exposed credentials and environment-file hygiene.
- `devaid security-code .` checks selected Python and JavaScript/TypeScript patterns, including dynamic evaluation, unsafe deserialization, shell execution, weak hashes, and potentially unsafe SQL construction.
- `devaid security-score .` scores local security controls and reports actionable gaps. Unassessed checks are excluded from the score denominator. The optional project path is accepted as a CLI string and validated by the command.
- `devaid workflow-doctor .` and `devaid docker-doctor .` review common CI and container configuration risks.

These checks are heuristic, do not execute project code, and may produce false positives or miss vulnerabilities. They are not a complete security audit. See [Security Diagnostics](docs/security.md).

## Technology

- **CLI:** Python and Typer
- **Terminal output:** Rich
- **Packaging:** Hatchling
- **Development tooling:** uv, Ruff, and pytest
- **Browser utilities:** HTML, CSS, and JavaScript

The CLI detects a broad range of programming, scripting, query, markup, infrastructure, scientific, hardware-description, and legacy language files using manifests and source-file extensions. Mixed-language repositories are reported as such. This is language and ecosystem identification, not a promise of a dedicated deep static analyzer or compiler for every language; language-specific diagnostics remain explicitly scoped in each command.

## Custom diagnostic configuration

Run `devaid config-init .` to create a `.devaid.toml` starter profile without overwriting an existing file.

Example:

```toml
[doctor]
skip = ["accessibility", "performance"]
```

The full doctor validates the configuration before running. Supported skip keys include health, dependencies, configuration, deployment, documentation, security, tests, Git, release, performance, accessibility, workflows, Docker, packages, Python, JavaScript, environment, links, changelog, openapi, and env-template. Skipping a report does not change the underlying diagnostic rules.

## Analyzer plugins

DevAid supports optional Python analyzer plugins through the `devaid.analyzers` entry-point group.

Example package metadata:

```toml
[project.entry-points."devaid.analyzers"]
my-check = "my_package.devaid_plugin:analyze"
```

The plugin callback accepts a project path. Use `devaid plugins` to list installed plugin names and `devaid plugin-run my-check .` to run one explicitly. Listing plugins reads entry-point metadata only; a plugin module is imported only when selected.

> Third-party plugins are executable Python code. Install plugins only from sources you trust.

## Zero-cost principles

DevAid aims to keep core development and usage free:

- No required paid AI API.
- No required paid hosting or database.
- No subscription for core local tools.
- Prefer free and open-source dependencies.
- Avoid infrastructure when a local implementation is sufficient.

Third-party services may have their own limits or change their free offerings. Essential local functionality should not depend on a paid service.

## Privacy and security

Developer projects may contain credentials, private source code, customer data, and other sensitive information. DevAid is designed to favor local analysis and make network activity understandable.

- Avoid printing or transmitting secrets unnecessarily.
- Redact sensitive values from diagnostic output where feasible.
- Make network access explicit.
- Ask for informed consent before sending project data to an external service.
- Treat findings as guidance to verify, not as a guarantee that a project is secure.

Please do not include real credentials, access tokens, private keys, or confidential project data in issues or discussions.

## DevAid Module

The companion [DevAid Module](https://github.com/11kzpk-1906/devaid-module) is the reusable Python package behind a growing set of developer diagnostics. It is maintained separately from this standalone CLI project and has its own versioning and release cycle.

- **Package:** `devaid-module`
- **Import / command:** `devaid`
- **Python:** 3.11+
- **Platforms:** Windows, macOS, and Linux
- **Design:** local-first project inspection, with no project-code execution in the supported inspection API

The module's source is prepared for **v0.2.0**. Its GitHub release and PyPI publication are separate from DevAid CLI releases; check the [module releases](https://github.com/11kzpk-1906/devaid-module/releases) and [PyPI project page](https://pypi.org/project/devaid-module/) for the published version before installing.

See the [DevAid Module README](https://github.com/11kzpk-1906/devaid-module#readme) for installation, API documentation, supported diagnostics, and release status.

## Roadmap

DevAid is being developed incrementally. Completed work includes:

- [x] Python CLI foundation and command interface.
- [x] Local project analysis and supported error explanations.
- [x] Dependency, configuration, environment, documentation, and project-health diagnostics.
- [x] Deployment, security, Git, release, test-readiness, and performance diagnostics.
- [x] HTML accessibility hygiene checks.
- [x] GitHub Actions workflow and Docker / Compose hygiene checks.
- [x] Python, JavaScript, package-manager, and multi-language project detection.
- [x] Markdown and JSON diagnostic report export.
- [x] Offline Markdown link, changelog consistency, OpenAPI JSON structure, and environment-template checks.
- [x] Interactive CLI dashboard, custom diagnostic profiles, and analyzer plugin extension points.
- [x] Static browser utilities for common developer workflows.
- [x] Cross-platform binary build workflow and v0.1.0 release.
- [x] Guided onboarding, update checks, local backup and restore, and project snapshots (v0.2.0).
- [x] Static source security checks, security posture scoring, OSV dependency vulnerability checks, and release checksum validation (v0.3.0 development line).

The next development cycle will focus on deeper ecosystem coverage, interactive navigation, and richer analyzer integrations. See [Roadmap command reference](docs/roadmap-command-reference.md) for current implementation scope and limitations.

## Contributing

Contributions are welcome, including bug reports, documentation improvements, tests, and new tools.

Before opening a pull request:

1. Check existing issues for related reports.
2. Explain the problem your change solves.
3. Add tests for new behavior where practical.
4. Update documentation when commands or behavior change.
5. Keep changes focused and avoid unnecessary dependencies.

Please be respectful and constructive when interacting with other contributors. See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance.

## Community and support

- **Bug reports and feature ideas:** [GitHub Issues](https://github.com/11kzpk-1906/DevAid/issues)
- **Code contributions:** [Open a Pull Request](https://github.com/11kzpk-1906/DevAid/pulls)
- **Releases and downloads:** [GitHub Releases](https://github.com/11kzpk-1906/DevAid/releases)

## License

DevAid is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made for developers, by the open-source community.
  <br />
  <strong>Build better. Debug smarter. Ship confidently.</strong>
</p>

## Working with diagnostic findings

DevAid is designed to help you investigate a project, not make unreviewed changes on your behalf. Treat diagnostic results as starting points:

1. Read the finding and its explanation.
2. Open the referenced file or configuration in your editor.
3. Confirm whether the recommendation applies to your project.
4. Make and test changes yourself, then rerun the relevant check.

A clean report is not a guarantee that a project is bug-free or secure. DevAid's checks have documented scope and limitations; use specialist tools and human review where a project requires deeper assurance.

