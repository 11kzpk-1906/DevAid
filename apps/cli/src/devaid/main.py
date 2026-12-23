# ruff: noqa: I001
import json
import zipfile
from dataclasses import asdict
from pathlib import Path

import typer
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from devaid import __version__
from devaid.analyzers.project import analyze_project
from devaid.commands.backup import backup_project, restore_backup, verify_backup
from devaid.commands.explain import explain
from devaid.commands.snapshot import compare_snapshots, create_snapshot
from devaid.commands.update_checker import update_check
from devaid.diagnostics.accessibility import accessibility_doctor
from devaid.diagnostics.audit import project_audit
from devaid.diagnostics.architecture import analyze_architecture
from devaid.diagnostics.code_intelligence import analyze_code
from devaid.diagnostics.dead_code import analyze_dead_code
from devaid.diagnostics.intelligence import calculate_project_intelligence
from devaid.diagnostics.migration import analyze_migration
from devaid.diagnostics.api import inspect_api
from devaid.diagnostics.config import check_config
from devaid.diagnostics.dependencies import (
    _read_package_json,
    _read_pyproject,
    _read_requirements,
    check_dependencies,
)
from devaid.diagnostics.deployment import check_deployment
from devaid.diagnostics.docker import docker_doctor
from devaid.diagnostics.doctor import run_doctor
from devaid.diagnostics.documentation import check_documentation
from devaid.diagnostics.environment import check_environment
from devaid.diagnostics.git import git_doctor
from devaid.diagnostics.health import health_check
from devaid.diagnostics.javascript import javascript_doctor
from devaid.diagnostics.package_manager import package_doctor
from devaid.diagnostics.performance import performance_doctor
from devaid.diagnostics.project_quality import (
    check_changelog,
    check_env_template,
    check_markdown_links,
    check_openapi,
)
from devaid.diagnostics.python_project import python_doctor
from devaid.diagnostics.release import release_doctor
from devaid.diagnostics.reports import report
from devaid.diagnostics.security import check_security
from devaid.diagnostics.security_code import check_security_code
from devaid.diagnostics.security_score import security_score
from devaid.diagnostics.suggestions import show_suggestions
from devaid.diagnostics.tests_readiness import test_doctor
from devaid.diagnostics.vulnerabilities import scan_vulnerabilities
from devaid.diagnostics.workflows import workflow_doctor
from devaid.plugins import discover_analyzer_plugins, run_analyzer_plugin
from devaid.settings import create_default_config
from devaid.diagnostics.roadmap import (
    coverage_command,
    explorer_command,
    git_review_command,
    history_command,
    history_compare_command,
    license_inventory,
    licenses_command,
    sarif_command,
    sbom_command,
    secrets_command,
)

app = typer.Typer(
    name="DevAid",
    help="An open-source toolkit for developers.",
    no_args_is_help=True,
)

deps_app = typer.Typer(
    help="Dependency inventory, usage, graph, and health intelligence.",
)
code_app = typer.Typer(help="Static code quality intelligence.")
architecture_app = typer.Typer(help="Static project architecture analysis.")
license_app = typer.Typer(help="Dependency and project license analysis.")
migrate_app = typer.Typer(help="Review project migration touchpoints.")

console = Console()
BACKUP_OUTPUT_OPTION = typer.Option(None, "--output", "-o")
BACKUP_VERIFY_ARCHIVE_ARGUMENT = typer.Argument(...)
RESTORE_ARCHIVE_ARGUMENT = typer.Argument(...)
RESTORE_DESTINATION_OPTION = typer.Option(..., "--destination", "-d")
VULN_PATH_ARGUMENT = typer.Argument(Path("."))
SNAPSHOT_OUTPUT_OPTION = typer.Option(None, "--output", "-o")
SNAPSHOT_BEFORE_ARGUMENT = typer.Argument(...)
SNAPSHOT_AFTER_ARGUMENT = typer.Argument(...)
DEFAULT_PATH_ARGUMENT = typer.Argument(Path("."))
OUTPUT_OPTION = typer.Option(None, "--output")


@app.callback()
def main() -> None:
    """Build better. Debug smarter. Ship confidently."""


@app.command()
def version() -> None:
    """Display the DevAid version."""
    console.print(f"[bold cyan]DevAid[/bold cyan] v{__version__}")


app.command(name="explain")(explain)
app.command(name="update-check")(update_check)
app.command(name="analyze")(analyze_project)
app.command(name="deps")(check_dependencies)
app.command(name="doctor")(run_doctor)
app.command(name="suggest")(show_suggestions)
app.command(name="test-doctor")(test_doctor)
app.command(name="git")(git_doctor)
app.command(name="release")(release_doctor)
app.command(name="performance")(performance_doctor)
app.command(name="accessibility")(accessibility_doctor)
app.command(name="deploy")(check_deployment)
app.command(name="health")(health_check)
app.command(name="config")(check_config)
app.command(name="env")(check_environment)
app.command(name="api")(inspect_api)
app.command(name="docs")(check_documentation)
app.command(name="links")(check_markdown_links)
app.command(name="changelog-check")(check_changelog)
app.command(name="openapi")(check_openapi)
app.command(name="env-template")(check_env_template)
app.command(name="security")(check_security)
app.command(name="security-code")(check_security_code)
app.command(name="security-score")(security_score)
app.command(name="workflow-doctor")(workflow_doctor)
app.command(name="docker-doctor")(docker_doctor)
app.command(name="package-doctor")(package_doctor)
app.command(name="python-doctor")(python_doctor)
app.command(name="javascript-doctor")(javascript_doctor)
app.command(name="report")(report)
app.command(name="sbom")(sbom_command)
app.command(name="secret-scan")(secrets_command)
app.command(name="sarif")(sarif_command)
app.command(name="licenses")(licenses_command)
app.command(name="git-review")(git_review_command)
app.command(name="coverage")(coverage_command)
app.command(name="history")(history_command)
app.command(name="history-compare")(history_compare_command)
app.command(name="explore")(explorer_command)
app.command(name="audit")(project_audit)


@deps_app.callback(invoke_without_command=True)
def deps_command(ctx: typer.Context) -> None:
    """Inspect dependencies, or run a dependency intelligence subcommand."""
    if ctx.invoked_subcommand is None:
        check_dependencies(Path("."))


@deps_app.command(name="outdated")
def deps_outdated(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Report unbounded or non-pinned dependency declarations for manual review."""
    if not path.is_dir():
        raise typer.BadParameter("path must be an existing directory")
    table = Table(title="DevAid Outdated Dependency Review")
    table.add_column("Manifest")
    table.add_column("Declaration")
    table.add_column("Status")
    findings = 0
    for manifest in (
        path / "requirements.txt",
        path / "pyproject.toml",
        path / "package.json",
    ):
        if not manifest.is_file():
            continue
        try:
            if manifest.name == "requirements.txt":
                lines = manifest.read_text(encoding="utf-8").splitlines()
                declarations = [
                    line.strip()
                    for line in lines
                    if line.strip() and not line.startswith("#")
                ]
            elif manifest.name == "pyproject.toml":
                import tomllib
                data = tomllib.loads(manifest.read_text(encoding="utf-8"))
                declarations = list(data.get("project", {}).get("dependencies", []))
            else:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                declarations = [
                    f"{name}{version}"
                    for group in ("dependencies", "devDependencies")
                    for name, version in data.get(group, {}).items()
                ]
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        for declaration in declarations:
            unbounded = (
                "*" in declaration
                or (manifest.suffix == ".json" and declaration[-1:] in {"*", "^", "~"})
                or ("==" not in declaration and manifest.name == "requirements.txt")
            )
            if unbounded:
                findings += 1
                table.add_row(manifest.name, declaration, "Review — version is not registry-pinned")
    console.print(table)
    console.print(f"Review findings: {findings}")
    console.print(
        "[dim]Offline check only; DevAid does not claim to know the latest registry version.[/dim]"
    )


@deps_app.command(name="unused")
def deps_unused(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Heuristically identify declared dependencies without recognizable source references."""
    declarations: list[str] = []
    for manifest in (path / "pyproject.toml", path / "requirements.txt", path / "package.json"):
        if not manifest.is_file():
            continue
        try:
            if manifest.name == "pyproject.toml":
                production, development = _read_pyproject(manifest)
            elif manifest.name == "requirements.txt":
                production, development = _read_requirements(manifest), []
            else:
                production, development = _read_package_json(manifest)
            declarations.extend(production + development)
        except (OSError, ValueError, json.JSONDecodeError):
            continue

    source_text = ""
    for file in path.rglob("*"):
        if not file.is_file() or file.suffix.lower() not in {".py", ".js", ".jsx", ".ts", ".tsx"}:
            continue
        if any(part in {".git", ".venv", "node_modules"} for part in file.parts):
            continue
        try:
            if file.stat().st_size <= 1_000_000:
                source_text += "\n" + file.read_text(encoding="utf-8").lower()
        except (OSError, UnicodeDecodeError):
            continue

    unused = sorted({
        name for name in declarations
        if name.lower().replace("-", "_") not in source_text
        and name.lower().replace("_", "-") not in source_text
    })
    table = Table(title="DevAid Potential Unused Dependencies")
    table.add_column("Package")
    table.add_column("Review")
    for name in unused:
        table.add_row(name, "No recognizable source reference")
    console.print(table)
    console.print(
        f"Potential unused declarations: {len(unused)} "
        "[dim](heuristic; frameworks and dynamic imports may be false positives)[/dim]"
    )


@deps_app.command(name="graph")
def deps_graph(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Print a direct-dependency graph from supported manifests."""
    from devaid.diagnostics.roadmap import _manifest_packages
    packages = _manifest_packages(path)
    table = Table(title="DevAid Direct Dependency Graph")
    table.add_column("Package")
    table.add_column("Version")
    table.add_column("Ecosystem")
    for package in packages:
        table.add_row(package["name"], package["version"], package["ecosystem"])
    console.print(table)
    console.print(f"Direct declarations: {len(packages)}")
    console.print("[dim]Transitive relationships require lockfile-specific graph analysis.[/dim]")


@deps_app.command(name="health")
def deps_health(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Score manifest and lockfile dependency health."""
    from devaid.diagnostics.roadmap import license_inventory
    license_result = license_inventory(path)
    score = 100
    score -= min(40, license_result["summary"]["unknown"] * 5)
    score -= min(40, license_result["summary"]["denied"] * 10)
    console.print(f"[bold cyan]Dependency Health: {max(0, score)}/100[/bold cyan]")
    console.print(
        f"Known licenses: {license_result['summary']['known']} • "
        f"Unknown: {license_result['summary']['unknown']} • "
        f"Denied: {license_result['summary']['denied']}"
    )


@code_app.command(name="analyze")
def code_analyze(
    path: Path = DEFAULT_PATH_ARGUMENT,
    output_format: str = typer.Option("table", "--format"),
) -> None:
    """Analyze complexity, duplication, TODOs, large files, and maintainability."""
    try:
        result = analyze_code(path)
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error
    if output_format == "json":
        console.print_json(json.dumps(result, sort_keys=True))
        return
    table = Table(title="DevAid Code Quality")
    table.add_column("Metric")
    table.add_column("Result")
    table.add_row("Maintainability", f"{result['maintainability']}/100")
    table.add_row("Source files", str(result["sourceFiles"]))
    table.add_row("Lines", str(result["totalLines"]))
    table.add_row("Complex functions", str(len(result["complexFunctions"])))
    table.add_row("Duplicate groups", str(len(result["duplicateGroups"])))
    table.add_row("TODO/FIXME markers", str(len(result["todos"])))
    table.add_row("Large files", str(len(result["largeFiles"])))
    console.print(table)


@code_app.command(name="complexity")
def code_complexity(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """List functions with elevated estimated cyclomatic complexity."""
    result = analyze_code(path)
    table = Table(title="DevAid Complexity Analysis")
    table.add_column("Function")
    table.add_column("File")
    table.add_column("Line")
    table.add_column("Complexity")
    for item in result["complexFunctions"]:
        table.add_row(
            str(item["function"]),
            str(item["path"]),
            str(item["line"]),
            str(item["complexity"]),
        )
    console.print(table)


@code_app.command(name="duplicates")
def code_duplicates(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """List potential duplicate source files."""
    result = analyze_code(path)
    table = Table(title="DevAid Duplicate Code")
    table.add_column("Files")
    for group in result["duplicateGroups"]:
        table.add_row("\n".join(group["files"]))
    console.print(table)


@code_app.command(name="dead")
def code_dead(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Find potentially unused private module-level Python definitions."""
    try:
        result = analyze_dead_code(path)
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error

    table = Table(title=f"DevAid Potential Dead Code — {result['project']}")
    table.add_column("Kind")
    table.add_column("Name")
    table.add_column("File")
    table.add_column("Line")
    for item in result["potentialUnused"]:
        table.add_row(
            str(item["kind"]),
            str(item["name"]),
            str(item["path"]),
            str(item["line"]),
        )
    console.print(table)
    console.print(
        f"Potentially unused definitions: {len(result['potentialUnused'])} "
        f"across {result['scannedFiles']} scanned Python file(s)."
    )
    console.print(f"[dim]{result['notice']}[/dim]")


@code_app.command(name="maintainability")
def code_maintainability(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Print an estimated local maintainability score."""
    result = analyze_code(path)
    console.print(
        f"[bold cyan]Maintainability: {result['maintainability']}/100[/bold cyan]"
    )
    console.print(
        "[dim]Heuristic score based on complexity, duplication, large files, and TODO debt.[/dim]"
    )


@architecture_app.command(name="analyze")
def architecture_analyze(
    path: Path = DEFAULT_PATH_ARGUMENT,
    output_format: str = typer.Option("table", "--format"),
) -> None:
    """Understand entry points and Python module relationships."""
    try:
        result = analyze_architecture(path)
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error
    if output_format == "json":
        console.print_json(json.dumps(result, sort_keys=True))
        return
    table = Table(title="DevAid Architecture")
    table.add_column("Area")
    table.add_column("Result")
    table.add_row("Python files", str(result["pythonFiles"]))
    table.add_row("Entry points", ", ".join(result["entryPoints"]) or "Not detected")
    table.add_row("Circular imports", str(len(result["circularImports"])))
    console.print(table)


@architecture_app.command(name="map")
def architecture_map(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """List discovered module relationships."""
    result = analyze_architecture(path)
    table = Table(title="DevAid Module Map")
    table.add_column("Source")
    table.add_column("Imports")
    for relationship in result["relationships"]:
        table.add_row(relationship["source"], ", ".join(relationship["targets"]) or "None")
    console.print(table)


@architecture_app.command(name="report")
def architecture_report(
    path: Path = DEFAULT_PATH_ARGUMENT,
    output: Path | None = OUTPUT_OPTION,
) -> None:
    """Write architecture findings as JSON."""
    result = analyze_architecture(path)
    content = json.dumps(result, indent=2) + "\n"
    if output:
        output.write_text(content, encoding="utf-8")
        console.print(f"[green]Architecture report written to {output}[/green]")
    else:
        console.print_json(content)


@license_app.command(name="scan")
def license_scan(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Scan declared dependency licenses."""
    result = license_inventory(path)
    console.print_json(json.dumps(result, sort_keys=True))


@license_app.command(name="report")
def license_report(
    path: Path = DEFAULT_PATH_ARGUMENT,
    output: Path | None = OUTPUT_OPTION,
) -> None:
    """Write a license inventory report as JSON."""
    result = license_inventory(path)
    content = json.dumps(result, indent=2) + "\n"
    if output:
        output.write_text(content, encoding="utf-8")
        console.print(f"[green]License report written to {output}[/green]")
    else:
        console.print(content)


@license_app.command(name="check")
def license_check(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Check licenses against .devaid.toml allow/deny policy."""
    result = license_inventory(path)
    summary = result["summary"]
    table = Table(title="DevAid License Check")
    table.add_column("Status")
    table.add_column("Count")
    for name in ("known", "unknown", "denied", "review"):
        table.add_row(name.title(), str(summary[name]))
    console.print(table)
    console.print(str(result["notice"]))


@migrate_app.command(name="analyze")
def migrate_analyze(
    path: Path = DEFAULT_PATH_ARGUMENT,
    target: str | None = typer.Option(
        None, "--target", help="Runtime, framework, or dependency version being considered."
    ),
    output_format: str = typer.Option("table", "--format", help="table or json"),
) -> None:
    """Prepare a local checklist of files to review before a migration."""
    if output_format not in {"table", "json"}:
        raise typer.BadParameter("--format must be table or json")
    try:
        result = analyze_migration(path, target)
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error

    if output_format == "json":
        console.print_json(json.dumps(asdict(result), sort_keys=True))
        return

    table = Table(title=f"DevAid Migration Review — {result.project}")
    table.add_column("Area")
    table.add_column("Evidence")
    table.add_row("Target", result.target or "Not specified")
    table.add_row("Manifests", ", ".join(result.manifests) or "None detected")
    table.add_row("Runtime declarations", "\n".join(result.runtimes) or "Not detected")
    table.add_row(
        "Dependency declarations",
        "\n".join(f"{name}: {count}" for name, count in result.dependency_counts)
        or "Not counted",
    )
    table.add_row("Related configuration", "\n".join(result.config_files) or "None detected")
    console.print(table)
    for error in result.errors:
        console.print(f"[yellow]Could not inspect: {error}[/yellow]")
    console.print("[bold]Before upgrading[/bold]")
    console.print("- Check target-version support for each declared dependency.")
    console.print("- Update runtime pins in manifests, containers, and CI together.")
    console.print("- Regenerate lockfiles, then run the project's tests and build.")
    console.print(
        "[dim]Local review only; compatibility is not verified and no files are changed.[/dim]"
    )


app.add_typer(code_app, name="code")
app.add_typer(architecture_app, name="architecture")
app.add_typer(license_app, name="license")
app.add_typer(migrate_app, name="migrate")

app.command(name="deps-outdated")(deps_outdated)
app.command(name="deps-unused")(deps_unused)
app.command(name="deps-graph")(deps_graph)
app.command(name="deps-health")(deps_health)


@app.command(name="intelligence")
def intelligence_command(
    path: Path = DEFAULT_PATH_ARGUMENT,
    output_format: str = typer.Option("table", "--format", help="table or json"),
) -> None:
    """Run the unified local-first DevAid intelligence engine."""
    try:
        result = calculate_project_intelligence(path)
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error
    if output_format == "json":
        console.print_json(json.dumps(result, sort_keys=True))
        return
    table = Table(title=f"DevAid Intelligence — {result['project']}")
    table.add_column("Area")
    table.add_column("Result")
    table.add_row("Languages", ", ".join(result["languages"]) or "Unknown")
    table.add_row("Frameworks", ", ".join(result["frameworks"]) or "Not detected")
    table.add_row("Package managers", ", ".join(result["packageManagers"]) or "Not detected")
    table.add_row("Project Health", f"{result['health']['project']}/100")
    table.add_row("Security Score", f"{result['health']['security']}/100")
    table.add_row("Dependency Health", f"{result['health']['dependency']}/100")
    table.add_row("Code Quality", f"{result['health']['codeQuality']}/100")
    console.print(table)
    console.print("[bold]Recommendations[/bold]")
    for recommendation in result["recommendations"]:
        console.print(f"[yellow][!][/yellow] {recommendation}")


@app.command()
def welcome(path: Path = Path(".")) -> None:
    """Show a guided first-run menu for common DevAid tasks."""
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise typer.Exit(code=1)

    console.print("[bold cyan]Welcome to DevAid![/bold cyan]")
    console.print("Build better. Debug smarter. Ship confidently.")
    console.print(f"\nProject: [cyan]{path.resolve()}[/cyan]")
    console.print("Choose what you would like to do first.")

    choices = ["doctor", "analyze", "dashboard", "config", "help", "quit"]
    choice = Prompt.ask("Getting started", choices=choices, default="doctor")

    if choice == "doctor":
        run_doctor(path)
    elif choice == "analyze":
        analyze_project(path)
    elif choice == "dashboard":
        dashboard(path)
    elif choice == "config":
        config_init(path)
    elif choice == "help":
        console.print("Run `devaid --help` to explore every available command.")
    else:
        console.print("Welcome menu closed. Happy building!")


@app.command(name="backup")
def backup_command(
    path: Path = Path("."),
    output: Path | None = BACKUP_OUTPUT_OPTION,
) -> None:
    """Create a local ZIP backup of a project, excluding common secrets and caches."""
    try:
        archive_path = backup_project(path, output)
    except (OSError, ValueError) as error:
        console.print(f"[bold red]Backup failed:[/bold red] {error}")
        raise typer.Exit(code=1) from error
    console.print(f"[green]Backup created:[/green] {archive_path}")


@app.command(name="backup-verify")
def backup_verify_command(archive: Path = BACKUP_VERIFY_ARCHIVE_ARGUMENT) -> None:
    """Verify a DevAid backup manifest and every archived file checksum."""
    try:
        file_count = verify_backup(archive)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        console.print(f"[bold red]Backup verification failed:[/bold red] {error}")
        raise typer.Exit(code=1) from error
    console.print(f"[green]Backup verified.[/green] {file_count} files passed integrity checks.")


@app.command(name="restore")
def restore_command(
    archive: Path = RESTORE_ARCHIVE_ARGUMENT,
    destination: Path = RESTORE_DESTINATION_OPTION,
) -> None:
    """Restore a verified backup into a new directory without overwriting files."""
    try:
        file_count = restore_backup(archive, destination)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        console.print(f"[bold red]Restore failed:[/bold red] {error}")
        raise typer.Exit(code=1) from error
    console.print(f"[green]Restored {file_count} files to {destination.resolve()}[/green]")



@app.command(name="snapshot")
def snapshot_command(
    path: Path = Path("."),
    output: Path | None = SNAPSHOT_OUTPUT_OPTION,
) -> None:
    """Capture a local project snapshot with file sizes and SHA-256 hashes."""
    target = output if output is not None else path / ".devaid-snapshot.json"
    try:
        snapshot_path = create_snapshot(path, target)
    except (OSError, ValueError) as error:
        console.print(f"[bold red]Snapshot failed:[/bold red] {error}")
        raise typer.Exit(code=1) from error
    console.print(f"[green]Snapshot created:[/green] {snapshot_path}")


@app.command(name="snapshot-compare")
def snapshot_compare_command(
    before: Path = SNAPSHOT_BEFORE_ARGUMENT,
    after: Path = SNAPSHOT_AFTER_ARGUMENT,
) -> None:
    """Compare two snapshots and list added, modified, and deleted files."""
    try:
        changes = compare_snapshots(before, after)
    except (OSError, ValueError) as error:
        console.print(f"[bold red]Snapshot comparison failed:[/bold red] {error}")
        raise typer.Exit(code=1) from error

    for category in ("added", "modified", "deleted", "unchanged"):
        paths = changes[category]
        console.print(f"\n[bold cyan]{category.title()} ({len(paths)})[/bold cyan]")
        for item in paths:
            console.print(f"  {item}")
    console.print(
        "\n[bold]Summary:[/bold] "
        + ", ".join(f"{name}: {len(paths)}" for name, paths in changes.items())
    )

@app.command(name="config-init")
def config_init(path: Path = Path(".")) -> None:
    """Create a starter .devaid.toml diagnostic profile."""
    try:
        config_path = create_default_config(path)
    except (FileExistsError, NotADirectoryError, OSError) as error:
        console.print(f"[bold red]Could not create config:[/bold red] {error}")
        raise typer.Exit(code=1) from error
    console.print(f"[green]Created {config_path}[/green]")
    console.print("Edit [doctor].skip to disable selected full-doctor checks.")


@app.command()
def dashboard(path: Path = DEFAULT_PATH_ARGUMENT) -> None:
    """Open an interactive terminal menu for common DevAid diagnostics."""
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise typer.Exit(code=1)

    choices = [
        "analyze", "doctor", "intelligence", "code", "audit", "architecture",
        "security", "docker", "workflows", "report", "migration", "plugins", "quit",
    ]
    console.print("[bold cyan]DevAid interactive dashboard[/bold cyan]")
    console.print(f"Project: {path.resolve()}")
    console.print(
        "[dim]Tasks: analyze, doctor, intelligence, code, audit, architecture, "
        "security, docker, workflows, report, migration, plugins[/dim]"
    )
    while True:
        choice = Prompt.ask(
            "Choose a task",
            choices=choices,
            default="doctor",
        )
        if choice == "quit":
            console.print("Dashboard closed.")
            break
        if choice == "analyze":
            analyze_project(path)
        elif choice == "doctor":
            run_doctor(path)
        elif choice == "intelligence":
            intelligence_command(path)
        elif choice == "code":
            code_analyze(path)
        elif choice == "audit":
            project_audit(path)
        elif choice == "architecture":
            architecture_analyze(path)
        elif choice == "security":
            check_security(path)
        elif choice == "docker":
            docker_doctor(path)
        elif choice == "workflows":
            workflow_doctor(path)
        elif choice == "report":
            report(path)
        elif choice == "migration":
            migrate_analyze(path, target=None)
        elif choice == "plugins":
            list_plugins()


@app.command(name="plugins")
def list_plugins() -> None:
    """List installed third-party analyzer plugins without importing them."""
    plugins = discover_analyzer_plugins()
    if not plugins:
        console.print("No analyzer plugins installed.")
        console.print("Register an entry point in the devaid.analyzers group.")
        return
    for plugin in plugins:
        console.print(f"[cyan]{plugin.name}[/cyan] — {plugin.value}")


@app.command(name="plugin-run")
def plugin_run(name: str, path: Path = Path(".")) -> None:
    """Run one explicitly selected installed analyzer plugin."""
    try:
        run_analyzer_plugin(name, path)
    except Exception as error:
        console.print(f"[bold red]Plugin failed:[/bold red] {error}")
        raise typer.Exit(code=1) from error

@app.command(name="vuln")
def vuln_command(
    path: Path = VULN_PATH_ARGUMENT,
    offline: bool = typer.Option(False, "--offline", help="Do not contact OSV.dev."),
    output_format: str = typer.Option("table", "--format", help="Output format: table or json."),
) -> None:
    """Check pinned dependencies against OSV.dev."""
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise typer.Exit(code=1)
    if output_format not in {"table", "json"}:
        console.print("[bold red]Error:[/bold red] --format must be table or json.")
        raise typer.Exit(code=2)
    result = scan_vulnerabilities(path, offline=offline)
    if output_format == "json":
        console.print_json(json.dumps(result, sort_keys=True))
        return
    findings = result["findings"]
    table = Table(title=f"DevAid Vulnerability Scan — {path.resolve().name}")
    for column in ("Package", "Version", "Ecosystem", "ID", "Severity", "Fixed version"):
        table.add_column(column)
    for finding in findings:
        table.add_row(
            str(finding["package"]),
            str(finding["version"]),
            str(finding["ecosystem"]),
            str(finding["id"]),
            str(finding["severity"]),
            str(finding["fixed_versions"]),
        )
    console.print(table)
    console.print(f"Dependencies checked: {result['checked']}")
    console.print(f"Vulnerabilities found: {len(findings)}")
    console.print(str(result["notice"]))
    for error in result["errors"]:
        console.print(f"Could not check: {error}")

if __name__ == "__main__":
    app()
