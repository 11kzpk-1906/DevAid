"""Tests for the offline project-quality utility commands."""

import json
from pathlib import Path

from devaid.main import app
from typer.testing import CliRunner

runner = CliRunner()


def test_markdown_links_checks_local_targets_and_anchors(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("# Getting Started\n\n## Install\n", encoding="utf-8")
    (tmp_path / "README.md").write_text(
        "[guide](docs/guide.md) [anchor](docs/guide.md#install) "
        "[missing](missing.md) [bad anchor](docs/guide.md#unknown) "
        "[external](https://example.com)\n",
        encoding="utf-8",
    )

    result = runner.invoke(app, ["links", str(tmp_path)])

    assert result.exit_code == 0
    assert "Markdown Link Check" in result.output
    assert "Missing target" in result.output
    assert "Missing anchor" in result.output
    assert "Broken: 2" in result.output
    assert "https://example.com" not in result.output


def test_changelog_check_detects_escaped_newlines_and_duplicate_versions(tmp_path: Path) -> None:
    (tmp_path / "CHANGELOG.md").write_text(
        "## Unreleased\\n\\n### Added\n"
        "## [1.0.0] - 2026-01-01\n"
        "## [1.0.0] - 2026-01-02\n",
        encoding="utf-8",
    )

    result = runner.invoke(app, ["changelog-check", str(tmp_path)])

    assert result.exit_code == 0
    assert "escaped" in result.output.lower()
    assert "Duplicate release version headings" in result.output


def test_changelog_check_accepts_standard_headings(tmp_path: Path) -> None:
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n## Unreleased\n\n## [1.2.3] - 2026-12-01\n",
        encoding="utf-8",
    )

    result = runner.invoke(app, ["changelog-check", str(tmp_path)])

    assert result.exit_code == 0
    assert "4/4 passed" in result.output


def test_openapi_check_validates_json_structure(tmp_path: Path) -> None:
    spec = {
        "openapi": "3.1.0",
        "info": {"title": "Demo API", "version": "1.0.0"},
        "paths": {
            "/health": {
                "get": {"operationId": "getHealth", "responses": {"200": {"description": "OK"}}}
            }
        },
    }
    (tmp_path / "openapi.json").write_text(json.dumps(spec), encoding="utf-8")

    result = runner.invoke(app, ["openapi", str(tmp_path)])

    assert result.exit_code == 0
    assert "OpenAPI Doctor" in result.output
    assert "Structure looks valid" in result.output
    assert "Issues: 0" in result.output


def test_openapi_check_reports_missing_responses_and_duplicate_ids(tmp_path: Path) -> None:
    spec = {
        "openapi": "3.0.0",
        "info": {"title": "Demo", "version": "1"},
        "paths": {
            "/one": {"get": {"operationId": "same", "responses": {"200": {}}}},
            "/two": {"post": {"operationId": "same"}},
        },
    }
    target = tmp_path / "swagger.json"
    target.write_text(json.dumps(spec), encoding="utf-8")

    result = runner.invoke(app, ["openapi", str(target)])

    assert result.exit_code == 0
    assert "missing responses" in result.output
    assert "Duplicate operationId: same" in " ".join(result.output.split())


def test_env_template_compares_names_without_reading_env_values(tmp_path: Path) -> None:
    (tmp_path / ".env.example").write_text(
        "DATABASE_URL=\nEXTRA_FLAG=true\n", encoding="utf-8"
    )
    (tmp_path / ".env").write_text("PRIVATE_TOKEN=do-not-print", encoding="utf-8")
    (tmp_path / "app.py").write_text(
        'import os\n'
        'db = os.getenv("DATABASE_URL")\n'
        'feature = os.environ.get("FEATURE_FLAG")\n',
        encoding="utf-8",
    )
    (tmp_path / "client.ts").write_text(
        'const key = process.env.API_KEY;\n', encoding="utf-8"
    )

    result = runner.invoke(app, ["env-template", str(tmp_path)])

    assert result.exit_code == 0
    assert "API_KEY" in result.output
    assert "FEATURE_FLAG" in result.output
    assert "EXTRA_FLAG" in result.output
    assert "do-not-print" not in result.output


def test_project_quality_commands_reject_invalid_directory(tmp_path: Path) -> None:
    missing = tmp_path / "missing"
    for command in ("links", "changelog-check", "openapi", "env-template"):
        result = runner.invoke(app, [command, str(missing)])
        assert result.exit_code == 1
        assert "Invalid project directory" in result.output
