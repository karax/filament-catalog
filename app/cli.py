from __future__ import annotations

import tomllib
from pathlib import Path

import typer
from rich.console import Console

from app.core.greetings import build_greeting

from app.storage.models import db
from app import app as flask_app

app = typer.Typer(
    help="Catálogo de filamentos 3D.",
    no_args_is_help=True,
)
console = Console()


def get_project_version() -> str:
    """Read the project version from pyproject.toml."""
    pyproject_path = Path(__file__).resolve().parents[1] / "pyproject.toml"
    pyproject_data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    return str(pyproject_data["project"]["version"])


@app.command()
def db_init() -> None:
    """Inicializa a base de dados."""
    with flask_app.app_context():
        db.create_all()
    console.print("[green]Base de dados inicializada com sucesso.[/green]")


@app.command()
def status() -> None:
    """Mostra o estado básico da ferramenta."""
    try:
        with flask_app.app_context():
            # Tenta uma query simples
            db.session.execute(db.text("SELECT 1"))
        console.print("OK: projeto e base de dados operacionais.")
    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")


@app.command()
def version() -> None:
    """Mostra a versão atual do projeto."""
    console.print(get_project_version())


def main() -> None:
    app()


if __name__ == "__main__":
    main()
