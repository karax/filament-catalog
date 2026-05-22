from __future__ import annotations

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.storage.models import db


@pytest.fixture
def app() -> Flask:
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "WTF_CSRF_ENABLED": False,
        }
    )
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    return app.test_client()


def test_create_and_list_filament(client: FlaskClient) -> None:
    res = client.post(
        "/api/filaments",
        json={"name": "Polymaker PolyTerra", "material_type": "PLA", "color": "Teal"},
    )
    assert res.status_code == 201
    body = res.get_json()
    assert body["id"] is not None
    assert body["name"] == "Polymaker PolyTerra"
    assert body["remaining_g"] == 1000.0

    res = client.get("/api/filaments")
    assert res.status_code == 200
    assert len(res.get_json()) == 1


def test_create_filament_requires_name(client: FlaskClient) -> None:
    res = client.post("/api/filaments", json={"color": "Red"})
    assert res.status_code == 400
    assert "name" in res.get_json()["error"]


def test_get_filament_404(client: FlaskClient) -> None:
    assert client.get("/api/filaments/999").status_code == 404


def test_patch_filament(client: FlaskClient) -> None:
    fid = client.post("/api/filaments", json={"name": "F"}).get_json()["id"]
    res = client.patch(f"/api/filaments/{fid}", json={"color": "Black", "notes": "dry"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["color"] == "Black"
    assert body["notes"] == "dry"


def test_delete_filament(client: FlaskClient) -> None:
    fid = client.post("/api/filaments", json={"name": "F"}).get_json()["id"]
    assert client.delete(f"/api/filaments/{fid}").status_code == 204
    assert client.get(f"/api/filaments/{fid}").status_code == 404


def test_log_usage_decrements_remaining_and_lists(client: FlaskClient) -> None:
    fid = client.post(
        "/api/filaments", json={"name": "F", "weight_g": 1000.0}
    ).get_json()["id"]

    res = client.post(
        f"/api/filaments/{fid}/usage",
        json={"amount_g": 150.5, "notes": "benchy"},
    )
    assert res.status_code == 201
    assert res.get_json()["amount_g"] == 150.5

    detail = client.get(f"/api/filaments/{fid}").get_json()
    assert detail["remaining_g"] == pytest.approx(849.5)

    history = client.get(f"/api/filaments/{fid}/usage").get_json()
    assert len(history) == 1
    assert history[0]["notes"] == "benchy"


def test_log_usage_insufficient_returns_409(client: FlaskClient) -> None:
    fid = client.post(
        "/api/filaments", json={"name": "F", "weight_g": 100.0}
    ).get_json()["id"]
    res = client.post(f"/api/filaments/{fid}/usage", json={"amount_g": 200.0})
    assert res.status_code == 409


def test_log_usage_non_positive_returns_400(client: FlaskClient) -> None:
    fid = client.post("/api/filaments", json={"name": "F"}).get_json()["id"]
    res = client.post(f"/api/filaments/{fid}/usage", json={"amount_g": 0})
    assert res.status_code == 400


def test_log_usage_missing_filament_returns_404(client: FlaskClient) -> None:
    res = client.post("/api/filaments/999/usage", json={"amount_g": 10})
    assert res.status_code == 404


def test_log_usage_requires_amount(client: FlaskClient) -> None:
    fid = client.post("/api/filaments", json={"name": "F"}).get_json()["id"]
    res = client.post(f"/api/filaments/{fid}/usage", json={})
    assert res.status_code == 400
