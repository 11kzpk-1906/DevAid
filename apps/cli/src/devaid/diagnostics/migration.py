"""Collect project details that should be reviewed before a migration."""

import json
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MigrationReport:
    project: str
    target: str | None
    manifests: tuple[str, ...]
    runtimes: tuple[str, ...]
    dependency_counts: tuple[tuple[str, int], ...]
    config_files: tuple[str, ...]
    errors: tuple[str, ...]


_MANIFESTS = (
    "pyproject.toml",
    "requirements.txt",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "composer.json",
    "Gemfile",
)

_PYTHON_CONFIG = (
    ".python-version",
    "runtime.txt",
    "Pipfile",
    "Pipfile.lock",
    "poetry.lock",
    "uv.lock",
    "setup.cfg",
    "tox.ini",
    "pytest.ini",
)

_NODE_CONFIG = (
    ".nvmrc",
    ".node-version",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lock",
    "bun.lockb",
    ".npmrc",
    "tsconfig.json",
    "vite.config.js",
    "vite.config.ts",
    "webpack.config.js",
)


def _read_text(path: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        errors.append(f"{path.name}: could not read file ({error})")
        return None


def _dependency_count(value: object) -> int:
    return len(value) if isinstance(value, (list, dict)) else 0


def _workflow_files(path: Path, errors: list[str]) -> list[str]:
    workflow_dir = path / ".github" / "workflows"
    if not workflow_dir.is_dir():
        return []

    try:
        return sorted(
            f".github/workflows/{file.name}"
            for file in workflow_dir.iterdir()
            if file.is_file() and file.suffix.lower() in {".yml", ".yaml"}
        )
    except OSError as error:
        errors.append(f".github/workflows: could not list files ({error})")
        return []


def analyze_migration(path: Path, target: str | None = None) -> MigrationReport:
    """Summarize local migration touchpoints without changing project files."""
    if not path.exists() or not path.is_dir():
        raise ValueError(f"not an existing project directory: {path}")

    errors: list[str] = []
    manifests = tuple(name for name in _MANIFESTS if (path / name).is_file())
    runtimes: list[str] = []
    dependency_counts: list[tuple[str, int]] = []

    pyproject = path / "pyproject.toml"
    if pyproject.is_file():
        contents = _read_text(pyproject, errors)
        if contents is not None:
            try:
                data = tomllib.loads(contents)
            except tomllib.TOMLDecodeError as error:
                errors.append(f"pyproject.toml: invalid TOML ({error})")
            else:
                project_data = data.get("project", {})
                if isinstance(project_data, dict):
                    runtime = project_data.get("requires-python")
                    if isinstance(runtime, str):
                        runtimes.append(f"Python: {runtime} (pyproject.toml)")
                    count = _dependency_count(project_data.get("dependencies"))
                    optional = project_data.get("optional-dependencies", {})
                    if isinstance(optional, dict):
                        count += sum(_dependency_count(group) for group in optional.values())
                    dependency_counts.append(("Python", count))

    requirements = path / "requirements.txt"
    if requirements.is_file():
        contents = _read_text(requirements, errors)
        if contents is not None:
            count = sum(
                bool(line.strip()) and not line.lstrip().startswith(("#", "-"))
                for line in contents.splitlines()
            )
            dependency_counts.append(("requirements.txt", count))

    package_json = path / "package.json"
    if package_json.is_file():
        contents = _read_text(package_json, errors)
        if contents is not None:
            try:
                data = json.loads(contents)
            except json.JSONDecodeError as error:
                errors.append(f"package.json: invalid JSON ({error})")
            else:
                if not isinstance(data, dict):
                    errors.append("package.json: expected a JSON object")
                else:
                    engines = data.get("engines", {})
                    if isinstance(engines, dict) and isinstance(engines.get("node"), str):
                        runtimes.append(f"Node.js: {engines['node']} (package.json)")
                    count = sum(
                        _dependency_count(data.get(group))
                        for group in ("dependencies", "devDependencies", "optionalDependencies")
                    )
                    dependency_counts.append(("Node.js", count))

    for filename, label in (
        (".python-version", "Python"),
        ("runtime.txt", "Python"),
        (".nvmrc", "Node.js"),
        (".node-version", "Node.js"),
    ):
        marker = path / filename
        if marker.is_file():
            contents = _read_text(marker, errors)
            if contents is not None and contents.strip():
                runtimes.append(f"{label}: {contents.strip()} ({filename})")

    config_files = {
        filename
        for filename in (*_PYTHON_CONFIG, *_NODE_CONFIG, "Dockerfile", "docker-compose.yml")
        if (path / filename).is_file()
    }
    config_files.update(_workflow_files(path, errors))

    return MigrationReport(
        project=path.resolve().name,
        target=target,
        manifests=manifests,
        runtimes=tuple(runtimes),
        dependency_counts=tuple(dependency_counts),
        config_files=tuple(sorted(config_files)),
        errors=tuple(errors),
    )
