from __future__ import annotations

import ast
import hashlib
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

SKIPPED = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build"}
SOURCE_SUFFIXES = {
    ".py", ".pyw", ".pyi", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx",
    ".mts", ".cts", ".java", ".kt", ".kts", ".scala", ".sc", ".groovy",
    ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".hxx", ".cs",
    ".fs", ".fsx", ".vb", ".go", ".rs", ".php", ".phtml", ".rb", ".rake",
    ".swift", ".m", ".mm", ".dart", ".ex", ".exs", ".erl", ".hrl",
    ".clj", ".cljs", ".cljc", ".hs", ".lhs", ".ml", ".mli", ".r", ".jl",
    ".lua", ".pl", ".pm", ".ps1", ".psm1", ".psd1", ".sh", ".bash",
    ".zsh", ".fish", ".bat", ".cmd", ".sql", ".html", ".htm", ".css",
    ".scss", ".sass", ".less", ".svelte", ".vue", ".astro", ".xml",
    ".xsl", ".xslt", ".sol", ".move", ".gd", ".zig", ".nim", ".cr",
    ".d", ".f", ".for", ".f90", ".f95", ".cob", ".cbl", ".asm", ".s",
    ".sv", ".vhd", ".vhdl", ".pro", ".scm", ".ss", ".rkt", ".lisp",
    ".lsp", ".tcl", ".awk", ".pp", ".tf", ".tfvars", ".hcl",
}


def _source_files(root: Path) -> Iterable[Path]:
    for file in sorted(root.rglob("*")):
        if file.is_file() and file.suffix.lower() in SOURCE_SUFFIXES:
            if not any(part in SKIPPED for part in file.parts):
                yield file


def _cyclomatic_complexity(function: ast.AST) -> int:
    score = 1
    branches = (
        ast.If,
        ast.For,
        ast.AsyncFor,
        ast.While,
        ast.Try,
        ast.With,
        ast.AsyncWith,
        ast.IfExp,
        ast.Match,
        ast.comprehension,
        ast.BoolOp,
    )
    for node in ast.walk(function):
        if isinstance(node, branches):
            score += len(node.nodes) if hasattr(node, "nodes") else 1
        if isinstance(node, ast.ExceptHandler):
            score += 1
    return score


def analyze_code(root: Path) -> dict[str, object]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("project path must be an existing directory")

    complex_functions: list[dict[str, object]] = []
    todos: list[dict[str, object]] = []
    duplicate_groups: dict[str, list[str]] = defaultdict(list)
    large_files: list[dict[str, object]] = []
    total_lines = 0
    source_file_count = 0

    for file in _source_files(root):
        try:
            text = file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        source_file_count += 1
        lines = text.splitlines()
        total_lines += len(lines)
        relative = file.relative_to(root).as_posix()

        if len(lines) > 500:
            large_files.append({"path": relative, "lines": len(lines)})

        for line_number, line in enumerate(lines, start=1):
            upper = line.upper()
            if "TODO" in upper or "FIXME" in upper:
                todos.append({"path": relative, "line": line_number, "text": line.strip()[:160]})

        if file.suffix == ".py":
            try:
                tree = ast.parse(text)
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    complexity = _cyclomatic_complexity(node)
                    if complexity >= 10:
                        complex_functions.append({
                            "path": relative,
                            "function": node.name,
                            "line": node.lineno,
                            "complexity": complexity,
                        })

        normalized = "\n".join(
            line.strip()
            for line in lines
            if line.strip() and not line.lstrip().startswith(("//", "#"))
        )
        if len(normalized) >= 180:
            fingerprint = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
            duplicate_groups[fingerprint].append(relative)

    duplicate_groups = {
        fingerprint: files
        for fingerprint, files in duplicate_groups.items()
        if len(files) > 1
    }

    penalty = (
        len(complex_functions) * 4
        + len(duplicate_groups) * 3
        + len(large_files) * 2
        + len(todos)
    )
    maintainability = max(0, min(100, 100 - penalty))

    return {
        "project": root.name,
        "sourceFiles": source_file_count,
        "totalLines": total_lines,
        "complexFunctions": sorted(
            complex_functions,
            key=lambda item: (-int(item["complexity"]), str(item["path"]), str(item["function"])),
        ),
        "duplicateGroups": [
            {"fingerprint": fingerprint, "files": files}
            for fingerprint, files in sorted(duplicate_groups.items())
        ],
        "todos": todos,
        "largeFiles": sorted(large_files, key=lambda item: -int(item["lines"])),
        "maintainability": maintainability,
    }
