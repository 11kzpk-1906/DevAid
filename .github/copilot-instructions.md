# Copilot Instructions for DevAid

## Project summary

DevAid is a local-first developer toolkit with two surfaces:

- `apps/cli/src/devaid/` is the Python CLI, built with Typer and Rich.
- `web/` is a static HTML/CSS/JavaScript browser toolkit. `npm run build:web` copies the source files into `dist/web/`.

The repository currently keeps shared package directories as placeholders; do not assume implementations exist under `packages/`. The CLI is the implementation-rich application.

## Setup and commands

This project uses Python 3.11+ and `uv`.

```powershell
uv sync --extra dev
uv run devaid --help
uv run devaid doctor .
```

Run the CLI test suite:

```powershell
uv run python -m pytest
# or
make test
```

Run one test module or one test:

```powershell
uv run python -m pytest apps/cli/tests/test_health.py
uv run python -m pytest apps/cli/tests/test_health.py::test_health_reports_project_checks
```

Cross-component tests under `tests/` are also discovered by the pytest configuration:

```powershell
uv run python -m pytest tests/test_markdown_links.py
```

Lint and format Python:

```powershell
uv run ruff check .
uv run ruff format .
# or
make lint
make format
```

Run strict type checking if mypy is relevant to a changed module:

```powershell
uv run mypy apps/cli/src/devaid
```

Before documentation changes, validate repository-local Markdown links and headings:

```powershell
uv run python scripts/check_markdown_links.py
```

Browser toolkit commands:

```powershell
npm run dev:web
npm run build:web
npm run test:web
```

`npm run dev:web` serves `web/` on port 4173. `build:web` replaces `dist/web/` with copies of `index.html`, `styles.css`, and `app.js`; edit `web/`, not generated `dist/web/`.

The release workflow can build a standalone executable with PyInstaller. Normal source changes do not require running this unless release behavior is involved:

```powershell
uv run --with pyinstaller pyinstaller --clean --noconfirm --onefile --name devaid --paths apps/cli/src --collect-submodules devaid --copy-metadata devaid apps/cli/src/devaid/main.py
```

## CLI architecture

- `apps/cli/src/devaid/main.py` is the application composition root. It constructs the Typer app, adds subcommand groups, and registers top-level commands.
- `analyzers/project.py` performs language/framework/package-manager detection.
- `diagnostics/` contains the rule implementations. Most modules expose one or more functions that inspect a `pathlib.Path` and render findings with Rich.
- `commands/` contains workflow-oriented operations such as backups, snapshots, update checks, and error explanations.
- `settings.py` loads `.devaid.toml` and defines the valid full-doctor skip keys.
- `plugins.py` discovers third-party `devaid.analyzers` entry points; `plugin_sdk.py` validates manifests and callbacks.
- `formatters/` is the namespace for output formatting.
- `tests/` contains pytest coverage at both `apps/cli/tests/` and the repository-level `tests/` integration/documentation checks.

Many diagnostics are normalized by the full doctor in `diagnostics/doctor.py`: they validate a project directory and return no value after printing their own report. The doctor uses `.devaid.toml` to skip named checks and then runs the remaining checks through the registry in `run_doctor()`.

The CLI is deliberately an offline/local-first system. Heuristic findings should be reported as guidance, not guarantees. Network access is opt-in or isolated to commands that explicitly need it, such as update checks, vulnerability lookup, API inspection, and the browser repository tools.

## Adding or changing CLI behavior

- Register a new top-level Typer command in `main.py` rather than creating a separate application entry point.
- For a command that belongs to a feature family, follow the existing sub-app pattern (`deps`, `code`, `architecture`, `license`, or `migrate`) and add the sub-app in `main.py`.
- Preserve command-specific path validation and exit behavior. Invalid project directories commonly produce a Rich error plus `typer.Exit(code=1)` or `typer.BadParameter`.
- Keep diagnostic modules read-only: inspect files and Git state without modifying the target project. Backup and restore are the explicit exception.
- Keep diagnostic output explicit about limitations. Existing reports commonly use Rich labels such as `PASS`, `REVIEW`, `ERROR`, and `INFO`, but do not combine those statuses into a false guarantee.
- Do not print or transmit credentials. Use redaction and metadata-only findings where sensitive values may occur.
- `.devaid.toml` uses `[doctor] skip = [...]`; if adding a full-doctor check, update the valid key set in `settings.py` and the doctor registry together.

## Plugins

Plugin discovery must remain metadata-only until a plugin is explicitly run. The entry-point group is `devaid.analyzers`. Plugin callbacks accept one `pathlib.Path`; plugin API version 1 is defined in `plugin_sdk.py`.

When changing plugin metadata or manifests, validate:

- entry-point name matches the manifest name;
- entry-point value matches `package.module:callable`;
- the callback accepts one `Path`;
- manifest API version remains supported.

## Tests and conventions

- `testpaths` is configured for `apps/cli/tests` and `tests`.
- Tests use `pytest`, `tmp_path`, and Typer's `CliRunner` for command behavior.
- CLI tests typically invoke the app and assert exit codes and normalized Rich text output.
- Add focused tests beside the corresponding CLI test module or diagnostic test module. Repository-level tests cover shared integration/documentation behavior.
- CLI CI runs on Windows, Ubuntu, and macOS. Preserve cross-platform `pathlib` behavior and avoid shell-specific assumptions in Python code.
- GitHub Actions CI runs tests, Ruff lint, and the local Markdown link checker on pull requests and `main`.

## Repository guidance

- Python line length is 100 characters; Ruff selects `E`, `F`, `I`, `UP`, and `B`.
- Ruff formatting is the Python formatter; Prettier is available for repository-wide web/doc formatting.
- Documentation changes should be reflected in README or relevant docs and pass `scripts/check_markdown_links.py`.
- Pull requests use `.github/PULL_REQUEST_TEMPLATE.md`: Summary, Changes, Testing, and Checklist.
