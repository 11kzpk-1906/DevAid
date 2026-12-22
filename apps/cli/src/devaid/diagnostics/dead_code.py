from __future__ import annotations

import ast
from pathlib import Path
from typing import TypedDict

SKIPPED_DIRECTORIES = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build",
    ".tox", ".mypy_cache", ".pytest_cache",
}


class DeadCodeFinding(TypedDict):
    name: str
    kind: str
    path: str
    line: int
    confidence: str


class DeadCodeReport(TypedDict):
    project: str
    scannedFiles: int
    potentialUnused: list[DeadCodeFinding]
    notice: str


def _python_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for file in sorted(root.rglob("*.py")):
        if file.is_file() and not any(part in SKIPPED_DIRECTORIES for part in file.parts):
            files.append(file)
    return files


def analyze_dead_code(root: Path) -> DeadCodeReport:
    """Find potentially unused private module-level Python definitions.

    This is a conservative static heuristic: public names and class methods are
    intentionally excluded because their callers may live outside the project
    or use dynamic dispatch.
    """
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("project path must be an existing directory")

    parsed: list[tuple[Path, ast.Module]] = []
    loaded_names: set[str] = set()
    exported_names: set[str] = set()
    scanned_files = 0

    for file in _python_files(root):
        try:
            source = file.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(file))
        except (OSError, UnicodeDecodeError, SyntaxError):
            continue
        scanned_files += 1
        parsed.append((file, tree))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                loaded_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                loaded_names.add(node.attr)
            elif isinstance(node, ast.ImportFrom):
                loaded_names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.Import):
                loaded_names.update(alias.name.split(".")[0] for alias in node.names)

            if (
                isinstance(node, (ast.Assign, ast.AnnAssign))
                and any(
                    isinstance(target, ast.Name) and target.id == "__all__"
                    for target in (
                        node.targets if isinstance(node, ast.Assign) else [node.target]
                    )
                )
            ):
                value = node.value
                if isinstance(value, (ast.List, ast.Tuple, ast.Set)):
                    exported_names.update(
                        item.value for item in value.elts
                        if isinstance(item, ast.Constant) and isinstance(item.value, str)
                    )

    findings: list[DeadCodeFinding] = []
    for file, tree in parsed:
        relative = file.relative_to(root).as_posix()
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            name = node.name
            if not name.startswith("_") or name.startswith("__") or name in exported_names:
                continue
            if name not in loaded_names:
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                findings.append({
                    "name": name,
                    "kind": kind,
                    "path": relative,
                    "line": node.lineno,
                    "confidence": "review",
                })

    findings.sort(key=lambda item: (item["path"], item["line"], item["name"]))
    return {
        "project": root.name,
        "scannedFiles": scanned_files,
        "potentialUnused": findings,
        "notice": (
            "Static heuristic for private, module-level Python definitions only. "
            "Dynamic imports, reflection, plugin hooks, and external callers may "
            "make a reported definition necessary. Review before removing code."
        ),
    }
