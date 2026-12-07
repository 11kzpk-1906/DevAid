import json
from pathlib import Path

from devaid.diagnostics.architecture import analyze_architecture
from devaid.diagnostics.code_intelligence import analyze_code
from devaid.diagnostics.intelligence import calculate_project_intelligence
from devaid.main import app
from typer.testing import CliRunner

runner = CliRunner()


def test_code_intelligence_finds_complex_code_and_todos(tmp_path: Path) -> None:
    source = tmp_path / "main.py"
    source.write_text(
        "def complicated(value):\n"
        "    if value:\n"
        "        if value > 1:\n"
        "            if value > 2:\n"
        "                if value > 3:\n"
        "                    if value > 4:\n"
        "                        if value > 5:\n"
        "                            if value > 6:\n"
        "                                if value > 7:\n"
        "                                    if value > 8:\n"
        "                                        return value\n"
        "    return 0\n"
        "# TODO: simplify this\n",
        encoding="utf-8",
    )

    result = analyze_code(tmp_path)

    assert result["todos"][0]["path"] == "main.py"
    assert result["complexFunctions"][0]["function"] == "complicated"
    assert result["maintainability"] < 100


def test_architecture_intelligence_lists_entry_points(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hello')\n", encoding="utf-8")
    (tmp_path / "worker.py").write_text("import app\n", encoding="utf-8")

    result = analyze_architecture(tmp_path)

    assert "app.py" in result["entryPoints"]
    assert any(
        relationship["source"] == "worker.py"
        for relationship in result["relationships"]
    )


def test_unified_intelligence_is_structured(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="demo"\ndependencies=["fastapi>=0.100"]\n',
        encoding="utf-8",
    )
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\n", encoding="utf-8")

    result = calculate_project_intelligence(tmp_path)

    assert result["project"] == tmp_path.name
    assert "FastAPI" in result["frameworks"]
    assert set(result["health"]) == {
        "project",
        "dependency",
        "codeQuality",
        "security",
    }


def test_intelligence_cli_supports_json(tmp_path: Path) -> None:
    result = runner.invoke(app, ["intelligence", str(tmp_path), "--format", "json"])

    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["project"] == tmp_path.name


def test_new_command_groups_are_available(tmp_path: Path) -> None:
    code_result = runner.invoke(app, ["code", "analyze", str(tmp_path)])
    deps_result = runner.invoke(app, ["deps-graph", str(tmp_path)])
    architecture_result = runner.invoke(app, ["architecture", "analyze", str(tmp_path)])
    license_result = runner.invoke(app, ["license", "check", str(tmp_path)])

    assert code_result.exit_code == 0
    assert deps_result.exit_code == 0
    assert architecture_result.exit_code == 0
    assert license_result.exit_code == 0


def test_code_intelligence_counts_multiple_language_sources(tmp_path: Path) -> None:
    (tmp_path / "main.rs").write_text("fn main() {}\\n// TODO: review\\n", encoding="utf-8")
    (tmp_path / "app.ts").write_text("export const app = true;\\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("not source code\\n", encoding="utf-8")

    result = analyze_code(tmp_path)

    assert result["sourceFiles"] == 2
    assert result["totalLines"] == 3
    assert len(result["todos"]) == 1
