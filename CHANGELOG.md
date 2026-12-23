## Unreleased

### Added
- Expanded project health test discovery to recognize Python, JavaScript/TypeScript, Go, and Rust test files while excluding common generated and dependency directories.
- Reused cross-ecosystem test discovery in diagnostic history so its test-presence check and test-file count match project health.
- Expanded the interactive dashboard with direct access to project intelligence, code analysis, project audit, architecture, report generation, migration review, and analyzer plugins.
- Added `devaid code dead` to identify potentially unused private, module-level Python definitions with explicit heuristic limitations.
- Expanded source-language recognition across mainstream, domain-specific, scientific, infrastructure, query, hardware-description, and legacy language ecosystems.
- Added language detection to the full `devaid doctor` report for both local and remote repository scans.
- Kept detection static and read-only; repositories are never executed.
- Added `devaid links` to check local Markdown targets and heading anchors without network requests.
- Added `devaid changelog-check` to validate Unreleased sections, release headings, duplicate versions, and escaped line breaks.
- Added `devaid openapi` for dependency-free structural checks of OpenAPI 3.x and Swagger 2.0 JSON specifications.
- Added `devaid env-template` to compare recognized source environment-variable references with template keys without reading `.env` values.
- Integrated the four project-quality checks into Full Doctor and configurable skip profiles.

# Changelog

All notable changes to DevAid are documented here.

## [0.6.0] - 2026-12-02

### Added
- Unified `devaid intelligence` project analysis.
- Dependency inventory subcommands for outdated declarations, unused-package
  review, direct dependency graphs, and dependency health.
- Code quality analysis for complexity, duplicates, TODO/FIXME markers,
  maintainability, and unusually large source files.
- Architecture analysis for entry points, module relationships, and circular
  import candidates.
- License scan, report, and policy-check subcommands.
- HTML support in the diagnostic report exporter.

## [0.5.0] - 2026-12-02

### Added
- A project problem-finder audit covering licensing, CI, tests, lockfiles,
  contribution guidance, security policies, pull request templates,
  environment-file hygiene, and TODO/FIXME debt.
- A new `devaid audit` command with priority, impact, and solution output.
- Project Audit integration in the Full Doctor workflow.

## [0.4.0] - 2026-12-02

### Added
- A runnable static browser-tool development server and web build script.
- Web source syntax checks in the project scripts and release tooling.

### Improved
- Refined browser-tool presentation for smaller screens and keyboard use.
- Updated Python and JavaScript project scripts for clearer local development.
- Synced and upgraded the Python development toolchain.
- Standardized test execution through `python -m pytest` across supported platforms.

## [0.3.0] - 2026-11-10

### Added
- Local static source-code security checks for selected risky Python and JavaScript/TypeScript patterns.
- A transparent security posture score with weighted checks and actionable recommendations.
- Detection of sensitive files tracked by Git, without printing secret contents.
- Weekly Dependabot update configuration for Python dependencies and GitHub Actions.
- Cross-platform CLI test coverage on Windows, Ubuntu Linux, and macOS with Python 3.11.
- Automated release publishing on version tags, including Windows x64, Linux x64, and macOS ARM64 archives.
- SHA-256 checksum manifest generation and verification for release archives.
- Release packaging checks for the expected executable name and non-empty archive contents.
- Standalone installation and platform-support documentation.
- Markdown link validation in CI.

### Improved
- Expanded end-to-end coverage for backup, verification, restore, and project snapshot workflows.
- Reject duplicate entries and duplicate manifest paths when verifying backup archives.
- Improved offline, timeout, rate-limit, and GitHub server-error handling in `devaid update-check`.
- Run tests, lint, and Markdown link checks before building release binaries.
- Improved security-score CI detection so unrelated workflows do not count as test/lint automation.

### Security and privacy
- Security diagnostics remain local and read-only; source files are not executed or uploaded.
- Backup verification rejects ambiguous duplicate archive entries.
- Release archives are checked before publication and accompanied by SHA-256 checksums.
- Static security findings are heuristic guidance, not a complete security audit or guarantee.

## [0.2.0] - 2026-11-08

### Added
- Local project snapshots with SHA-256 file fingerprints and comparison of added, modified, deleted, and unchanged files.
- Local project ZIP backups with common secret/cache exclusions, SHA-256 integrity verification, and safe restore into a new directory.
- `devaid update-check` checks the latest stable GitHub release without installing or changing files.
- Guided `devaid welcome` first-run menu for diagnostics, project analysis, dashboard, configuration, and help.
- Tests for the welcome flow and invalid project paths.

### Changed
- Promoted the v0.2.0 development line to the stable 0.2.0 release.

## [0.1.0] - 2026-11-02

### Added
- Offline-first developer diagnostics CLI.
- Full Doctor with 17 diagnostic reports.
- Project health, dependency, configuration, security,
  documentation, testing, and release-readiness checks.
- GitHub Actions workflow and Docker configuration checks.
- Interactive CLI dashboard.
- Custom diagnostic configuration through `.devaid.toml`.
- Third-party analyzer plugin architecture.
- Markdown, YAML, JSON, regex, and text-diff browser tools.
- GitHub repository health and README analysis tools.
- Changelog generation and Conventional Commit assistance.
- Environment, API response, dependency manifest,
  and Dockerfile analysis tools.
- Community issue templates and contributor documentation.

### Security and privacy
- Local, read-only diagnostic checks by default.
- Secret-aware checks that avoid printing environment values.
- Clear limitations for heuristic analysis tools.

### Notes
- Static diagnostics are guidance, not security guarantees.
- Browser tools that use external services disclose their limitations.
- Vulnerability database checks are not included in offline dependency analysis.
