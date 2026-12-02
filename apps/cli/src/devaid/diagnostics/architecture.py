from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import Path


def analyze_architecture(root: Path) -> dict[str, object]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("project path must be an existing directory")

    imports: dict[str, set[str]] = defaultdict(set)
    entry_points: list[str] = []
    python_files: list[Path] = []

    for file in sorted(root.rglob("*.py")):
        if any(part in {".git", ".venv", "venv", "node_modules"} for part in file.parts):
            continue
        python_files.append(file)
        relative = file.relative_to(root).as_posix()
        if file.name in {"main.py", "__main__.py", "app.py", "manage.py"}:
            entry_points.append(relative)
        try:
            tree = ast.parse(file.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports[relative].update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports[relative].add(node.module)

    circular: list[dict[str, str]] = []
    module_names = {
        path[:-3].replace("/", "."): path
        for path in imports
        if path.endswith(".py")
    }
    for source, targets in imports.items():
        for target in targets:
            target_path = module_names.get(target)
            if target_path and source in imports.get(target_path, set()):
                pair = sorted((source, target_path))
                circular.append({"moduleA": pair[0], "moduleB": pair[1]})

    unique_circular = {
        (item["moduleA"], item["moduleB"])
        for item in circular
    }
    relationships = [
        {"source": source, "targets": sorted(targets)}
        for source, targets in sorted(imports.items())
    ]

    return {
        "project": root.name,
        "pythonFiles": len(python_files),
        "entryPoints": sorted(entry_points),
        "relationships": relationships,
        "circularImports": [
            {"moduleA": first, "moduleB": second}
            for first, second in sorted(unique_circular)
        ],
    }
