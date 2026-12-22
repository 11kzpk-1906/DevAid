from pathlib import Path

from devaid.diagnostics.dead_code import analyze_dead_code
from devaid.main import app
from typer.testing import CliRunner

runner = CliRunner()


def test_finds_unreferenced_private_module_definitions(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text(
        "def _unused():\n    return 1\n\nclass _UnusedType:\n    pass\n",
        encoding="utf-8",
    )

    result = analyze_dead_code(tmp_path)

    assert [item["name"] for item in result["potentialUnused"]] == [
        "_unused",
        "_UnusedType",
    ]


def test_keeps_referenced_public_and_exported_names(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text(
        "__all__ = ['_exported']\n"
        "def _used():\n    return 1\n"
        "def _exported():\n    return 2\n"
        "def public_api():\n    return 3\n"
        "def caller():\n    return _used()\n",
        encoding="utf-8",
    )

    result = analyze_dead_code(tmp_path)

    assert result["potentialUnused"] == []


def test_skips_generated_directories_and_invalid_python(tmp_path: Path) -> None:
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "generated.py").write_text(
        "def _generated(): pass\n", encoding="utf-8"
    )
    (tmp_path / "broken.py").write_text("def broken(:\n", encoding="utf-8")

    result = analyze_dead_code(tmp_path)

    assert result["scannedFiles"] == 0
    assert result["potentialUnused"] == []


def test_code_dead_cli_displays_review_warning(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text("def _unused(): pass\n", encoding="utf-8")

    result = runner.invoke(app, ["code", "dead", str(tmp_path)])

    assert result.exit_code == 0
    assert "_unused" in result.output
    assert "Static heuristic" in result.output
