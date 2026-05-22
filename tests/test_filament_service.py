from __future__ import annotations

import pytest
from flask import Flask

from app import create_app
from app.storage.models import db
from app.services.filament_service import FilamentService


@pytest.fixture
def app() -> Flask:
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


def test_create_filament(app: Flask) -> None:
    with app.app_context():
        filament = FilamentService.create_filament(
            name="Test Filament",
            brand="Test Brand",
            material_type="PLA",
            color="Red"
        )
        assert filament.id is not None
        assert filament.name == "Test Filament"
        assert filament.remaining_g == 1000.0


def test_list_filaments(app: Flask) -> None:
    with app.app_context():
        FilamentService.create_filament(name="F1")
        FilamentService.create_filament(name="F2")
        
        filaments = FilamentService.list_all()
        assert len(filaments) == 2
