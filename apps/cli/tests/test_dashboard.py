from pathlib import Path

import devaid.main as main
from typer.testing import CliRunner

runner = CliRunner()


def test_dashboard_exposes_project_intelligence_tools(
    tmp_path: Path, monkeypatch
) -> None:
    choices = iter([
        "intelligence", "code", "audit", "architecture",
        "report", "migration", "plugins", "quit",
    ])
    calls: list[str] = []

    monkeypatch.setattr(main.Prompt, "ask", lambda *args, **kwargs: next(choices))
    monkeypatch.setattr(main, "intelligence_command", lambda path: calls.append("intelligence"))
    monkeypatch.setattr(main, "code_analyze", lambda path: calls.append("code"))
    monkeypatch.setattr(main, "project_audit", lambda path: calls.append("audit"))
    monkeypatch.setattr(main, "architecture_analyze", lambda path: calls.append("architecture"))
    monkeypatch.setattr(main, "report", lambda path: calls.append("report"))
    migration_targets: list[str | None] = []
    monkeypatch.setattr(
        main,
        "migrate_analyze",
        lambda path, target=None: (
            calls.append("migration"),
            migration_targets.append(target),
        ),
    )
    monkeypatch.setattr(main, "list_plugins", lambda: calls.append("plugins"))

    result = runner.invoke(main.app, ["dashboard", str(tmp_path)])

    assert result.exit_code == 0
    assert calls == [
        "intelligence", "code", "audit", "architecture",
        "report", "migration", "plugins",
    ]
    assert migration_targets == [None]
    assert "DevAid interactive dashboard" in result.output
    assert "Dashboard closed." in result.output
