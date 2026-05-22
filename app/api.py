from __future__ import annotations

from flask import Blueprint, Response, jsonify, request

from app.services.filament_service import (
    FilamentService,
    InsufficientFilamentError,
)
from app.storage.models import Filament, UsageLog, db

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _serialize_filament(f: Filament) -> dict:
    return {
        "id": f.id,
        "name": f.name,
        "brand": f.brand,
        "material_type": f.material_type,
        "color": f.color,
        "weight_g": f.weight_g,
        "remaining_g": f.remaining_g,
        "nozzle_temp": f.nozzle_temp,
        "bed_temp": f.bed_temp,
        "notes": f.notes,
    }


def _serialize_usage(u: UsageLog) -> dict:
    return {
        "id": u.id,
        "filament_id": u.filament_id,
        "amount_g": u.amount_g,
        "timestamp": u.timestamp.isoformat() if u.timestamp else None,
        "notes": u.notes,
    }


@api_bp.get("/filaments")
def list_filaments() -> Response:
    return jsonify([_serialize_filament(f) for f in FilamentService.list_all()])


@api_bp.post("/filaments")
def create_filament() -> tuple[Response, int]:
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "name is required"}), 400

    filament = FilamentService.create_filament(
        name=name,
        brand=data.get("brand"),
        material_type=data.get("material_type"),
        color=data.get("color"),
        weight_g=float(data.get("weight_g", 1000.0)),
        remaining_g=(
            float(data["remaining_g"]) if data.get("remaining_g") is not None else None
        ),
        nozzle_temp=data.get("nozzle_temp"),
        bed_temp=data.get("bed_temp"),
        notes=data.get("notes"),
    )
    return jsonify(_serialize_filament(filament)), 201


@api_bp.get("/filaments/<int:filament_id>")
def get_filament(filament_id: int) -> Response | tuple[Response, int]:
    filament = FilamentService.get_by_id(filament_id)
    if filament is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(_serialize_filament(filament))


@api_bp.patch("/filaments/<int:filament_id>")
def update_filament(filament_id: int) -> Response | tuple[Response, int]:
    filament = FilamentService.get_by_id(filament_id)
    if filament is None:
        return jsonify({"error": "not found"}), 404

    data = request.get_json(silent=True) or {}
    for field in (
        "name",
        "brand",
        "material_type",
        "color",
        "weight_g",
        "remaining_g",
        "nozzle_temp",
        "bed_temp",
        "notes",
    ):
        if field in data:
            setattr(filament, field, data[field])
    db.session.commit()
    return jsonify(_serialize_filament(filament))


@api_bp.delete("/filaments/<int:filament_id>")
def delete_filament(filament_id: int) -> tuple[str, int] | tuple[Response, int]:
    deleted = FilamentService.delete_filament(filament_id)
    if not deleted:
        return jsonify({"error": "not found"}), 404
    return "", 204


@api_bp.get("/filaments/<int:filament_id>/usage")
def list_usage(filament_id: int) -> Response | tuple[Response, int]:
    if FilamentService.get_by_id(filament_id) is None:
        return jsonify({"error": "not found"}), 404
    logs = (
        UsageLog.query.filter_by(filament_id=filament_id)
        .order_by(UsageLog.timestamp.desc())
        .all()
    )
    return jsonify([_serialize_usage(u) for u in logs])


@api_bp.post("/filaments/<int:filament_id>/usage")
def log_usage(filament_id: int) -> tuple[Response, int]:
    data = request.get_json(silent=True) or {}
    amount = data.get("amount_g")
    if amount is None:
        return jsonify({"error": "amount_g is required"}), 400
    try:
        log = FilamentService.log_usage(
            filament_id=filament_id,
            amount_g=float(amount),
            notes=data.get("notes"),
        )
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    except InsufficientFilamentError as e:
        return jsonify({"error": str(e)}), 409
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(_serialize_usage(log)), 201
