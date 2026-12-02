"""Tests for the recommendation-only migration review."""

import json
from pathlib import Path

from devaid.diagnostics.migration import analyze_migration
from devaid.main import app
from typer.testing import CliRunner

runner = CliRunner()


def test_analyze_migration_reports_runtime_dependencies_and_touchpoints(
    tmp_path: Path,
) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.11"\ndependencies = ["requests"]\n',
        encoding="utf-8",
    )
    (tmp_path / ".python-version").write_text("3.11\n", encoding="utf-8")
    (tmp_path / "Dockerfile").write_text("FROM python:3.11\n", encoding="utf-8")
    workflow_dir = tmp_path / ".github" / "workflows"
    workflow_dir.mkdir(parents=True)
    (workflow_dir / "tests.yml").write_text("name: Tests\n", encoding="utf-8")

    report = analyze_migration(tmp_path, target="Python 3.13")

    assert report.target == "Python 3.13"
    assert report.manifests == ("pyproject.toml",)
    assert report.runtimes == (
        "Python: >=3.11 (pyproject.toml)",
        "Python: 3.11 (.python-version)",
    )
    assert report.dependency_counts == (("Python", 1),)
    assert report.config_files == (
        ".github/workflows/tests.yml",
        ".python-version",
        "Dockerfile",
    )
    assert not report.errors


def test_migration_cli_prints_review_only_report(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(
        json.dumps(
            {
                "engines": {"node": ">=18"},
                "dependencies": {"vite": "^5.0.0"},
            }
        ),
        encoding="utf-8",
    )
    original = (tmp_path / "package.json").read_text(encoding="utf-8")

    result = runner.invoke(
        app,
        ["migrate", "analyze", str(tmp_path), "--target", "Node.js 22"],
    )

    assert result.exit_code == 0
    assert "DevAid Migration Review" in result.output
    assert "Node.js: >=18 (package.json)" in result.output
    assert "Local review only" in result.output
    assert (tmp_path / "package.json").read_text(encoding="utf-8") == original


def test_migration_cli_supports_json_output(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        ["migrate", "analyze", str(tmp_path), "--format", "json"],
    )

    assert result.exit_code == 0
    assert '"manifests": []' in result.output
    assert '"project":' in result.output
