from __future__ import annotations

import subprocess
from pathlib import Path
from urllib.parse import urlsplit

import typer
from rich.console import Console

console = Console()

CLONE_TIMEOUT_SECONDS = 120


def validate_clone_url(value: str) -> str:
    """Accept credential-free HTTPS Git URLs without invoking a shell."""
    parsed = urlsplit(value.strip())
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or not parsed.path.strip("/")
    ):
        raise ValueError(
            "Use a public HTTPS Git clone URL, for example "
            "https://github.com/owner/repository.git."
        )
    return value.strip()


def clone_repository(url: str, destination: Path) -> None:
    """Clone a repository for static inspection; never execute repository code."""
    clone_url = validate_clone_url(url)
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", "--", clone_url, str(destination)],
            check=True,
            capture_output=True,
            text=True,
            timeout=CLONE_TIMEOUT_SECONDS,
        )
    except FileNotFoundError as error:
        console.print("[bold red]Error:[/bold red] Git is required for remote Doctor scans.")
        raise typer.Exit(code=1) from error
    except subprocess.TimeoutExpired as error:
        console.print("[bold red]Error:[/bold red] Git clone timed out after 120 seconds.")
        raise typer.Exit(code=1) from error
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or "Git could not clone this repository.").strip()
        console.print(f"[bold red]Clone failed:[/bold red] {detail[-1200:]}")
        raise typer.Exit(code=1) from error
