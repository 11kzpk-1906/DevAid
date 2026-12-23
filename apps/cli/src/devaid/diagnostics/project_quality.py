"""Additional offline project-quality checks for documentation and API contracts."""

import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import typer
from rich.console import Console
from rich.table import Table

console = Console()
IGNORED_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "__pycache__", "node_modules",
    "dist", "build", ".tox", ".mypy_cache", ".pytest_cache", ".next",
}
SOURCE_SUFFIXES = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs",
    ".java", ".kt", ".swift", ".rb", ".php", ".cs",
}
ENV_PATTERNS = (
    re.compile(r"""\bos\.getenv\s*\(\s*["']([A-Z][A-Z0-9_]*)["']"""),
    re.compile(r"""\bos\.environ(?:\.get)?\s*(?:\[\s*|\(\s*)["']([A-Z][A-Z0-9_]*)["']"""),
    re.compile(r"""\bgetenv\s*\(\s*["']([A-Z][A-Z0-9_]*)["']"""),
    re.compile(r"""\bprocess\.env\.([A-Z][A-Z0-9_]*)\b"""),
    re.compile(r"""\bimport\.meta\.env\.([A-Z][A-Z0-9_]*)\b"""),
    re.compile(r"""\benv::var\s*\(\s*["']([A-Z][A-Z0-9_]*)["']"""),
)
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
OPENAPI_FILES = {"openapi.json", "swagger.json"}


def _project_root(path: Path) -> Path:
    if not path.exists() or not path.is_dir():
        console.print("[bold red]Error:[/bold red] Invalid project directory.")
        raise typer.Exit(code=1)
    return path.resolve()


def _files(root: Path, suffixes: set[str]) -> list[Path]:
    found: list[Path] = []
    for item in root.rglob("*"):
        if not item.is_file() or item.suffix.lower() not in suffixes:
            continue
        if any(part in IGNORED_DIRS for part in item.relative_to(root).parts[:-1]):
            continue
        try:
            if item.stat().st_size <= 2_000_000:
                found.append(item)
        except OSError:
            continue
    return sorted(found)


def _heading_slugs(markdown: str) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for line in markdown.splitlines():
        match = HEADING.match(line)
        if not match:
            continue
        heading = re.sub(r"<[^>]+>", "", match.group(1))
        heading = heading.replace(chr(96), "")
        heading = re.sub(r"[*_~]", "", heading).strip().lower()
        base = re.sub(r"[^a-z0-9 -]", "", heading)
        base = re.sub(r"\s+", "-", base).strip("-")
        count = counts.get(base, 0)
        counts[base] = count + 1
        slugs.add(base if count == 0 else f"{base}-{count}")
    slugs.update(re.findall(r"""\bid=["']([^"']+)["']""", markdown, flags=re.I))
    slugs.update(re.findall(r"""\bname=["']([^"']+)["']""", markdown, flags=re.I))
    return slugs


def check_markdown_links(path: Path) -> None:
    """Find broken local Markdown links and anchors without making network requests."""
    root = _project_root(path)
    documents = _files(root, {".md", ".markdown"})
    findings: list[tuple[str, str, str]] = []
    checked = 0
    for document in documents:
        try:
            content = document.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            findings.append((document.relative_to(root).as_posix(), "ERROR", str(error)))
            continue
        for match in MARKDOWN_LINK.finditer(content):
            target = (match.group(1) or match.group(2) or "").strip()
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or target.startswith("//"):
                continue
            checked += 1
            relative = unquote(parsed.path)
            destination = (document.parent / relative).resolve() if relative else document.resolve()
            try:
                destination.relative_to(root)
            except ValueError:
                findings.append((document.relative_to(root).as_posix(), "BROKEN",
                                 f"Link escapes project directory: {target}"))
                continue
            if not destination.exists():
                findings.append((document.relative_to(root).as_posix(), "BROKEN",
                                 f"Missing target: {target}"))
                continue
            if parsed.fragment and destination.suffix.lower() in {".md", ".markdown"}:
                try:
                    target_text = destination.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    findings.append((document.relative_to(root).as_posix(), "ERROR",
                                     f"Could not read anchor target: {target}"))
                    continue
                if unquote(parsed.fragment) not in _heading_slugs(target_text):
                    findings.append((document.relative_to(root).as_posix(), "BROKEN",
                                     f"Missing anchor: {target}"))
    table = Table(title=f"DevAid Markdown Link Check — {root.name}")
    table.add_column("File", style="cyan")
    table.add_column("Status")
    table.add_column("Finding")
    for filename, status, detail in findings:
        style = "red" if status in {"BROKEN", "ERROR"} else "green"
        table.add_row(filename, f"[{style}]{status}[/{style}]", detail)
    if not findings:
        table.add_row("-", "[green]PASS[/green]", "No broken local links found")
    console.print(table)
    broken = sum(status == "BROKEN" for _, status, _ in findings)
    errors = sum(status == "ERROR" for _, status, _ in findings)
    console.print(f"Markdown files: {len(documents)} • Local links checked: {checked} • "
                  f"Broken: {broken} • Read errors: {errors}")
    console.print("[dim]External URLs are intentionally not fetched; this check is offline.[/dim]")


def check_changelog(path: Path) -> None:
    """Validate common Keep a Changelog structure and release heading consistency."""
    root = _project_root(path)
    changelog = root / "CHANGELOG.md"
    if not changelog.is_file():
        console.print("[yellow]REVIEW: CHANGELOG.md was not found.[/yellow]")
        return
    try:
        content = changelog.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        console.print(f"[red]Could not read CHANGELOG.md: {error}[/red]")
        return

    issues: list[str] = []
    if r"\n" in content:
        issues.append("Contains literal escaped \\n sequences; use real Markdown line breaks.")
    if not re.search(r"^##\s+\[?Unreleased\]?$", content, flags=re.I | re.M):
        issues.append("Missing a top-level '## Unreleased' section.")
    versions = re.findall(r"^##\s+\[(\d+\.\d+\.\d+)\]\s+-\s+(\d{4}-\d{2}-\d{2})\s*$",
                          content, flags=re.M)
    version_numbers = [version for version, _ in versions]
    duplicates = sorted(
        {version for version in version_numbers if version_numbers.count(version) > 1}
    )
    if duplicates:
        issues.append("Duplicate release version headings: " + ", ".join(duplicates))
    headings = re.findall(r"^##\s+(.+?)\s*$", content, flags=re.M)
    for heading in headings:
        if re.match(r"^\[\d+\.\d+\.\d+\]", heading):
            if not re.match(r"^\[\d+\.\d+\.\d+\]\s+-\s+\d{4}-\d{2}-\d{2}$", heading):
                issues.append(f"Malformed release heading: {heading}")
    table = Table(title=f"DevAid Changelog Doctor — {root.name}")
    table.add_column("Check")
    table.add_column("Status")
    table.add_column("Details")
    checks = [
        ("Unreleased section", not any("Unreleased" in issue for issue in issues),
         "Present" if not any("Unreleased" in issue for issue in issues) else "Missing"),
        ("Escaped newlines", not any("escaped" in issue for issue in issues),
         "No literal escaped newlines"
         if not any("escaped" in issue for issue in issues)
         else "Found literal \\n"),
        ("Release headings", not any("Malformed" in issue for issue in issues),
         f"{len(versions)} dated version heading(s)"),
        (
            "Unique versions",
            not duplicates,
            "No duplicate versions" if not duplicates else ", ".join(duplicates),
        ),
    ]
    for label, passed, detail in checks:
        table.add_row(label, "[green]PASS[/green]" if passed else "[red]ERROR[/red]", detail)
    for issue in issues:
        table.add_row("Detail", "[red]ERROR[/red]", issue)
    console.print(table)
    console.print(f"Changelog checks: {sum(item[1] for item in checks)}/{len(checks)} passed • "
                  f"{len(issues)} issue(s)")


def _validate_openapi_document(data: object) -> list[str]:
    issues: list[str] = []
    if not isinstance(data, dict):
        return ["Top-level JSON value must be an object."]
    is_openapi_3 = isinstance(data.get("openapi"), str) and data["openapi"].startswith("3.")
    if not is_openapi_3 and data.get("swagger") != "2.0":
        issues.append("Expected an OpenAPI 3.x or Swagger 2.0 version field.")
    info = data.get("info")
    if not isinstance(info, dict):
        issues.append("Missing required info object.")
    else:
        for key in ("title", "version"):
            if not isinstance(info.get(key), str) or not info[key].strip():
                issues.append(f"info.{key} must be a non-empty string.")
    paths = data.get("paths")
    if not isinstance(paths, dict) or not paths:
        issues.append("paths must be a non-empty object.")
    else:
        operation_ids: set[str] = set()
        methods = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
        for route, path_item in paths.items():
            if not isinstance(route, str) or not route.startswith("/"):
                issues.append(f"Path key must start with '/': {route!r}.")
                continue
            if not isinstance(path_item, dict):
                issues.append(f"Path item {route} must be an object.")
                continue
            for method in methods.intersection(path_item):
                operation = path_item[method]
                if not isinstance(operation, dict):
                    issues.append(f"{method.upper()} {route} must be an object.")
                    continue
                responses = operation.get("responses")
                if not isinstance(responses, dict) or not responses:
                    issues.append(f"{method.upper()} {route} is missing responses.")
                operation_id = operation.get("operationId")
                if operation_id is not None:
                    if not isinstance(operation_id, str) or not operation_id.strip():
                        issues.append(f"{method.upper()} {route} has an invalid operationId.")
                    elif operation_id in operation_ids:
                        issues.append(f"Duplicate operationId: {operation_id}.")
                    operation_ids.add(operation_id)
    return issues


def check_openapi(path: Path) -> None:
    """Perform a dependency-free structural check of JSON OpenAPI and Swagger documents."""
    if path.is_file():
        candidates = [path.resolve()] if path.suffix.lower() == ".json" else []
        root = path.parent.resolve()
    else:
        root = _project_root(path)
        candidates = [
            item for item in _files(root, {".json"})
            if item.name.lower() in OPENAPI_FILES or ".openapi." in item.name.lower()
            or ".swagger." in item.name.lower()
        ]
    if not candidates:
        console.print("[yellow]No OpenAPI/Swagger JSON documents found. "
                      "Use a JSON file or add openapi.json / swagger.json.[/yellow]")
        return
    table = Table(title=f"DevAid OpenAPI Doctor — {root.name}")
    table.add_column("Specification", style="cyan")
    table.add_column("Status")
    table.add_column("Details")
    total_issues = 0
    detailed_issues: list[tuple[str, str]] = []
    for candidate in sorted(candidates):
        try:
            data = json.loads(candidate.read_text(encoding="utf-8"))
            issues = _validate_openapi_document(data)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            issues = [f"Could not parse JSON: {error}"]
        total_issues += len(issues)
        relative = (
            candidate.name
            if candidate.parent == root
            else candidate.relative_to(root).as_posix()
        )
        detailed_issues.extend((relative, issue) for issue in issues)
        table.add_row(
            relative,
            "[green]PASS[/green]" if not issues else "[red]ERROR[/red]",
            "Structure looks valid" if not issues else f"{len(issues)} issue(s)",
        )
    console.print(table)
    for filename, issue in detailed_issues:
        console.print(f"[red]• {filename}: {issue}[/red]")
    console.print(f"Specifications: {len(candidates)} • Issues: {total_issues}")
    console.print(
        "[dim]Structural JSON validation only; this is not a full OpenAPI schema validator.[/dim]"
    )


def check_env_template(path: Path) -> None:
    """Compare environment-variable references with a template without reading .env files."""
    root = _project_root(path)
    template = next((root / name for name in (".env.example", ".env.sample", ".env.template")
                     if (root / name).is_file()), None)
    if template is None:
        console.print("[yellow]No .env.example, .env.sample, or .env.template found.[/yellow]")
        return
    try:
        lines = template.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        console.print(f"[red]Could not read environment template: {error}[/red]")
        return
    declared = {
        match.group(1)
        for line in lines
        if (match := re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(?:=.*)?$", line))
        and not line.lstrip().startswith("#")
    }
    referenced: set[str] = set()
    for source in _files(root, SOURCE_SUFFIXES):
        try:
            source_text = source.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for pattern in ENV_PATTERNS:
            referenced.update(pattern.findall(source_text))
    missing = sorted(referenced - declared)
    unused = sorted(declared - referenced)
    table = Table(title=f"DevAid Environment Template Doctor — {root.name}")
    table.add_column("Variable", style="cyan")
    table.add_column("Status")
    table.add_column("Details")
    for name in missing:
        table.add_row(name, "[red]MISSING[/red]", "Referenced in source but absent from template")
    for name in unused:
        table.add_row(
            name,
            "[yellow]UNUSED[/yellow]",
            "Declared in template; no static source reference found",
        )
    if not missing and not unused:
        table.add_row(
            "-", "[green]PASS[/green]", "Template keys match recognized source references"
        )
    console.print(table)
    console.print(f"Referenced: {len(referenced)} • Declared: {len(declared)} • "
                  f"Missing: {len(missing)} • Unused: {len(unused)}")
    console.print(
        "[dim]Only variable names are inspected. Real .env files and their values "
        "are never read.[/dim]"
    )
