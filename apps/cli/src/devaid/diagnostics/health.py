import os
from fnmatch import fnmatch
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

DEPENDENCY_MANIFESTS = (
    "pyproject.toml",
    "requirements.txt",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
)
TEST_DIRECTORIES = ("tests", "test")


def find_test_files(path: Path) -> list[Path]:
    """Return recognized test files across common ecosystems, excluding generated trees."""
    excluded = {
        ".git", ".hg", ".svn", ".venv", "venv", "env", "__pycache__",
        "node_modules", "vendor", "dist", "build", "target", ".tox",
        ".mypy_cache", ".pytest_cache", ".next", ".turbo",
    }
    python_patterns = ("test_*.py", "*_test.py")
    web_patterns = (
        "*.test.js", "*.test.jsx", "*.test.ts", "*.test.tsx",
        "*.spec.js", "*.spec.jsx", "*.spec.ts", "*.spec.tsx",
    )
    found: set[Path] = set()
    for current, directories, files in os.walk(path):
        directories[:] = [
            name for name in directories
            if name not in excluded and not name.startswith(".")
        ]
        relative = Path(current).relative_to(path)
        names = set(files)
        if relative == Path(".") or relative.parts[0] in {"tests", "test"}:
            found.update(
                Path(current) / name
                for name in names
                if any(fnmatch(name, pattern) for pattern in python_patterns)
            )
        found.update(
            Path(current) / name
            for name in names
            if any(fnmatch(name, pattern) for pattern in web_patterns)
        )
        found.update(
            Path(current) / name for name in names if name.endswith("_test.go")
        )
        if relative.parts and relative.parts[0] == "tests":
            found.update(
                Path(current) / name for name in names if name.endswith(".rs")
            )
    return sorted(found)


def _has_tests(path: Path) -> bool:
    """Return whether the project contains a recognized test file."""
    return bool(find_test_files(path))


def health_check(path: Path) -> None:
    """Generate a transparent, offline health report for a project."""
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise typer.Exit(code=1)

    checks = [
        ("README documentation", (path / "README.md").is_file()),
        ("Git version control", (path / ".git").exists()),
        (
            "Dependency manifest",
            any((path / name).is_file() for name in DEPENDENCY_MANIFESTS),
        ),
        ("Test files", _has_tests(path)),
        (
            "Continuous integration",
            (path / ".github" / "workflows").is_dir()
            and any((path / ".github" / "workflows").glob("*.yml"))
            or (path / ".github" / "workflows").is_dir()
            and any((path / ".github" / "workflows").glob("*.yaml")),
        ),
        (
            "Contributor guidance",
            (path / "CONTRIBUTING.md").is_file()
            or (path / "docs" / "CONTRIBUTING.md").is_file(),
        ),
    ]

    passed = sum(is_healthy for _, is_healthy in checks)
    total = len(checks)
    score = round((passed / total) * 100)

    table = Table(title=f"DevAid Project Health — {path.resolve().name}")
    table.add_column("Check", style="cyan")
    table.add_column("Result")

    for label, is_healthy in checks:
        result = "[green]PASS[/green]" if is_healthy else "[yellow]REVIEW[/yellow]"
        table.add_row(label, result)

    console.print(table)

    if score >= 80:
        status = "[bold green]Healthy[/bold green]"
    elif score >= 50:
        status = "[bold yellow]Needs attention[/bold yellow]"
    else:
        status = "[bold red]Needs work[/bold red]"

    console.print(
        Panel(
            f"[bold]{score}/100[/bold]  •  {passed}/{total} checks passed\n{status}",
            title="Health score",
            border_style="cyan",
        )
    )
    console.print(
        "[dim]Local, rule-based checks only. This score is a guidance snapshot, "
        "not a security audit or a guarantee of software quality.[/dim]"
    )
