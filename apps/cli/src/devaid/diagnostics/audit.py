"""Project-wide developer problem and solution checklist."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

console = Console()

SKIPPED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    ".tox",
}


def _has_workflow(root: Path) -> bool:
    workflows = root / ".github" / "workflows"
    return workflows.is_dir() and any(
        item.is_file() and item.suffix.lower() in {".yml", ".yaml"}
        for item in workflows.iterdir()
    )


def _has_test_code(root: Path) -> bool:
    test_names = ("test", "tests")
    for name in test_names:
        directory = root / name
        if directory.is_dir():
            for file in directory.rglob("*"):
                if file.is_file() and (
                    file.name.startswith("test_")
                    or file.name.endswith("_test.py")
                    or file.name.startswith("*.test.")
                    or file.name.endswith(".test.js")
                    or file.name.endswith(".test.ts")
                ):
                    return True
    for file in root.iterdir():
        if file.is_file() and (
            file.name.startswith("test_") or file.name.endswith("_test.py")
        ):
            return True
    return False


def _has_lockfile(root: Path) -> bool:
    names = {
        "uv.lock",
        "poetry.lock",
        "Pipfile.lock",
        "package-lock.json",
        "pnpm-lock.yaml",
        "yarn.lock",
        "Cargo.lock",
        "go.sum",
    }
    return any((root / name).is_file() for name in names)


def _count_markers(root: Path) -> tuple[int, list[str]]:
    markers = ("TODO", "FIXME", "HACK", "XXX")
    count = 0
    examples: list[str] = []
    for file in root.rglob("*"):
        if not file.is_file():
            continue
        if any(part in SKIPPED_DIRECTORIES for part in file.parts):
            continue
        try:
            if file.stat().st_size > 500_000:
                continue
            for line_number, line in enumerate(
                file.read_text(encoding="utf-8").splitlines(), start=1
            ):
                if any(marker in line.upper() for marker in markers):
                    count += 1
                    if len(examples) < 5:
                        examples.append(f"{file.relative_to(root).as_posix()}:{line_number}")
        except (OSError, UnicodeDecodeError):
            continue
    return count, examples


def collect_project_audit(root: Path) -> list[tuple[str, str, str, str]]:
    """Return (priority, problem, impact, solution) findings for a project."""
    if not root.exists() or not root.is_dir():
        raise ValueError("project path must be an existing directory")

    root = root.resolve()
    findings: list[tuple[str, str, str, str]] = []

    if not (root / "README.md").is_file():
        findings.append(
            ("HIGH", "Missing README", "Slower setup and unclear product scope",
             "Add README.md with purpose, setup, usage, testing, and support.")
        )

    if not any((root / name).is_file() for name in ("LICENSE", "LICENSE.md", "COPYING")):
        findings.append(
            ("HIGH", "Missing license", "Unsafe reuse and unclear distribution rights",
             "Choose a license and add it to the repository.")
        )

    if not (root / ".gitignore").is_file():
        findings.append(
            ("HIGH", "Missing .gitignore", "Generated files and secrets may be committed",
             "Add language-specific ignore rules for caches, environments, builds, and secrets.")
        )

    if not _has_workflow(root):
        findings.append(
            ("HIGH", "No automated CI", "Changes can break without review feedback",
             "Add a CI workflow that runs tests and lint checks for every pull request.")
        )

    if not _has_test_code(root):
        findings.append(
            ("HIGH", "No discoverable automated tests", "Bugs are more likely to escape",
             "Add unit tests around core behavior and run them in CI.")
        )

    if not _has_lockfile(root):
        findings.append(
            ("MEDIUM", "No dependency lockfile", "Reproducible builds may fail across machines",
             "Commit a lockfile for the project's package manager.")
        )

    if not (root / "CONTRIBUTING.md").is_file() and not (
        root / "docs" / "CONTRIBUTING.md"
    ).is_file():
        findings.append(
            ("MEDIUM", "Missing contribution guide", "Contributors may submit inconsistent changes",
             "Document setup, coding conventions, tests, and pull request expectations.")
        )

    if not (root / "SECURITY.md").is_file() and not (root / ".github" / "SECURITY.md").is_file():
        findings.append(
            ("MEDIUM", "Missing security policy", "Vulnerability reports have no clear route",
             "Add SECURITY.md with supported versions and private reporting instructions.")
        )

    if not (root / ".github" / "PULL_REQUEST_TEMPLATE.md").is_file() and not (
        root / ".github" / "pull_request_template.md"
    ).is_file():
        findings.append(
            ("LOW", "No pull request template", "Reviews may miss tests and breaking changes",
             "Add a PR template with summary, testing, and checklist fields.")
        )

    if (root / ".env").is_file() and not (root / ".gitignore").is_file():
        findings.append(
            ("HIGH", "Environment file without ignore rules", "Credentials may be committed",
             "Ignore .env and provide a sanitized .env.example instead.")
        )

    marker_count, marker_examples = _count_markers(root)
    if marker_count:
        locations = ", ".join(marker_examples)
        findings.append(
            ("MEDIUM", f"{marker_count} TODO/FIXME/HACK marker(s) found",
             "Known debt can become forgotten or block future maintenance",
             f"Review or track the markers: {locations}.")
        )

    return findings


def project_audit(path: Path) -> None:
    """Display a practical problem-and-solution audit for a project."""
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise typer.Exit(code=1)

    findings = collect_project_audit(path)
    table = Table(title=f"DevAid Project Problem Finder — {path.resolve().name}")
    table.add_column("Priority", width=8)
    table.add_column("Problem")
    table.add_column("Developer impact")
    table.add_column("Solution")

    for priority, problem, impact, solution in findings:
        style = {"HIGH": "red", "MEDIUM": "yellow", "LOW": "blue"}[priority]
        table.add_row(
            f"[{style}]{priority}[/{style}]",
            problem,
            impact,
            solution,
        )

    console.print(table)
    if findings:
        console.print(f"\n[bold]{len(findings)} practical problem(s) found.[/bold]")
    else:
        console.print("[bold green]No common project problems found.[/bold green]")
    console.print(
        "[dim]Offline structural guidance. Findings should be reviewed in context "
        "and are not a replacement for code review or a security audit.[/dim]"
    )
