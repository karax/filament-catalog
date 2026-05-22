from __future__ import annotations

import tomllib
from pathlib import Path

import typer
from rich.console import Console

from app.core.greetings import build_greeting

app = typer.Typer(
    help="Ferramenta pessoal local-first.",
    no_args_is_help=True,
)
console = Console()


def get_project_version() -> str:
    """Read the project version from pyproject.toml."""
    pyproject_path = Path(__file__).resolve().parents[1] / "pyproject.toml"
    pyproject_data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    return str(pyproject_data["project"]["version"])


@app.command()
def hello(name: str = typer.Argument("Estela")) -> None:
    """Mostra uma saudação simples."""
    console.print(build_greeting(name))


@app.command()
def status() -> None:
    """Mostra o estado básico da ferramenta."""
    console.print("OK: projeto operacional.")


@app.command()
def version() -> None:
    """Mostra a versão atual do projeto."""
    console.print(get_project_version())


def main() -> None:
    app()


if __name__ == "__main__":
    main()
