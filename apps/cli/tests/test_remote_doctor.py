from pathlib import Path
from unittest.mock import patch

import pytest
import typer

from devaid.remote import clone_repository, validate_clone_url


def test_validate_clone_url_accepts_https_git_url() -> None:
    url = "https://github.com/example/project.git"
    assert validate_clone_url(url) == url


@pytest.mark.parametrize(
    "url",
    [
        "git@github.com:example/project.git",
        "http://github.com/example/project.git",
        "https://user:token@github.com/example/project.git",
        "https://github.com/",
        "https://github.com/example/project.git?token=secret",
        "--upload-pack=malicious",
    ],
)
def test_validate_clone_url_rejects_unsafe_or_unsupported_urls(url: str) -> None:
    with pytest.raises(ValueError):
        validate_clone_url(url)


def test_clone_repository_uses_argument_list_and_never_a_shell(tmp_path: Path) -> None:
    destination = tmp_path / "clone"
    with patch("devaid.remote.subprocess.run") as run:
        clone_repository("https://github.com/example/project.git", destination)

    args, kwargs = run.call_args
    assert args[0][:5] == ["git", "clone", "--depth", "1", "--"]
    assert args[0][-1] == str(destination)
    assert kwargs["check"] is True
    assert kwargs["shell"] if "shell" in kwargs else False is False
    assert kwargs["timeout"] == 120


def test_clone_repository_reports_git_failure(tmp_path: Path) -> None:
    from subprocess import CalledProcessError

    with patch(
        "devaid.remote.subprocess.run",
        side_effect=CalledProcessError(128, "git", stderr="repository not found"),
    ):
        with pytest.raises(typer.Exit) as error:
            clone_repository("https://github.com/example/project.git", tmp_path / "clone")
    assert error.value.exit_code == 1
