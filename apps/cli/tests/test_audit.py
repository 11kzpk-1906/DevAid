from pathlib import Path

from devaid.diagnostics.audit import collect_project_audit
from devaid.main import app
from typer.testing import CliRunner

runner = CliRunner()


def test_project_audit_finds_common_developer_problems(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("SECRET=replace-me", encoding="utf-8")
    (tmp_path / "src.py").write_text("# TODO: clean this up\n", encoding="utf-8")

    findings = collect_project_audit(tmp_path)
    problems = {problem for _, problem, _, _ in findings}

    assert "Missing README" in problems
    assert "Missing license" in problems
    assert "Missing .gitignore" in problems
    assert "No automated CI" in problems
    assert "No discoverable automated tests" in problems
    assert any(problem.startswith("1 TODO/FIXME/HACK marker") for problem in problems)


def test_project_audit_respects_a_healthy_project(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Project\n", encoding="utf-8")
    (tmp_path / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n.venv/\n", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")
    (tmp_path / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "ci.yml").write_text(
        "name: CI\n",
        encoding="utf-8",
    )
    (tmp_path / ".github" / "PULL_REQUEST_TEMPLATE.md").write_text(
        "# Summary\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_main.py").write_text(
        "def test_main(): pass\n",
        encoding="utf-8",
    )
    (tmp_path / "uv.lock").write_text("version = 1\n", encoding="utf-8")

    findings = collect_project_audit(tmp_path)

    assert findings == []


def test_project_audit_command_reports_findings(tmp_path: Path) -> None:
    result = runner.invoke(app, ["audit", str(tmp_path)])

    assert result.exit_code == 0
    assert "DevAid Project Problem Finder" in result.output
    assert "Missing README" in result.output
