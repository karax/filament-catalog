from __future__ import annotations

import tomllib
from pathlib import Path

import typer
from rich.console import Console

from app import create_app
from app.services.filament_service import FilamentService
from app.storage.models import db

flask_app = create_app()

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
def add(
    name: str,
    brand: str = typer.Option(None, "--brand", "-b"),
    material: str = typer.Option("PLA", "--type", "-t"),
    color: str = typer.Option(None, "--color", "-c"),
    weight: float = typer.Option(1000.0, "--weight", "-w"),
) -> None:
    """Adiciona um novo filamento."""
    with flask_app.app_context():
        filament = FilamentService.create_filament(
            name=name,
            brand=brand,
            material_type=material,
            color=color,
            weight_g=weight,
        )
        console.print(f"[green]Filamento adicionado: {filament.name} (ID: {filament.id})[/green]")


@app.command()
def list_all() -> None:
    """Lista todos os filamentos."""
    with flask_app.app_context():
        filaments = FilamentService.list_all()
        if not filaments:
            console.print("Nenhum filamento encontrado.")
            return

        from rich.table import Table

        table = Table(title="Catálogo de Filamentos")
        table.add_column("ID", justify="right", style="cyan")
        table.add_column("Nome", style="magenta")
        table.add_column("Marca", style="green")
        table.add_column("Tipo", style="yellow")
        table.add_column("Cor", style="blue")
        table.add_column("Restante (g)", justify="right", style="red")

        for f in filaments:
            table.add_row(
                str(f.id),
                f.name,
                f.brand or "-",
                f.material_type or "-",
                f.color or "-",
                f"{f.remaining_g:.1f}" if f.remaining_g is not None else "-",
            )
        console.print(table)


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
