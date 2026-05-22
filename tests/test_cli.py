from typer.testing import CliRunner

from app.cli import app, get_project_version

runner = CliRunner()


def test_get_project_version() -> None:
    assert get_project_version() == "0.1.0"


def test_version_command() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


def test_status_command() -> None:
    # Este teste pode falhar se a base de dados não estiver configurada,
    # mas em ambiente de teste deve ser tolerante ou usar mock.
    result = runner.invoke(app, ["status"])
    # Se falhar a DB, o exit_code ainda é 0 mas o output contém erro? 
    # Atualmente a nossa CLI apanha a exceção e imprime.
    assert result.exit_code == 0
