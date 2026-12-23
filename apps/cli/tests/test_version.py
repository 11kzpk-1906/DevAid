"""Release metadata consistency tests."""

import tomllib
from pathlib import Path

from devaid import __version__


def test_runtime_version_matches_project_metadata() -> None:
    metadata = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    assert __version__ == metadata["project"]["version"]
