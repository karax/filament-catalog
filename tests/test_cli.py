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
    result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "OK: projeto operacional." in result.stdout


def test_hello_command() -> None:
    result = runner.invoke(app, ["hello", "Estela"])

    assert result.exit_code == 0
    assert "Olá, Estela! O ambiente está funcionando." in result.stdout
