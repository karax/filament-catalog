from __future__ import annotations

from app.storage.models import Filament, UsageLog, db


class InsufficientFilamentError(ValueError):
    """Raised when log_usage tries to consume more than is available."""


class FilamentService:
    @staticmethod
    def create_filament(
        name: str,
        brand: str | None = None,
        material_type: str | None = None,
        color: str | None = None,
        weight_g: float = 1000.0,
        remaining_g: float | None = None,
        nozzle_temp: int | None = None,
        bed_temp: int | None = None,
        notes: str | None = None,
    ) -> Filament:
        """Cria um novo filamento no catálogo."""
        if remaining_g is None:
            remaining_g = weight_g

        filament = Filament(
            name=name,
            brand=brand,
            material_type=material_type,
            color=color,
            weight_g=weight_g,
            remaining_g=remaining_g,
            nozzle_temp=nozzle_temp,
            bed_temp=bed_temp,
            notes=notes,
        )
        db.session.add(filament)
        db.session.commit()
        return filament

    @staticmethod
    def list_all() -> list[Filament]:
        """Lista todos os filamentos."""
        return list(Filament.query.all())

    @staticmethod
    def get_by_id(filament_id: int) -> Filament | None:
        """Procura um filamento pelo ID."""
        return db.session.get(Filament, filament_id)

    @staticmethod
    def update_remaining_weight(filament_id: int, remaining_g: float) -> Filament | None:
        """Atualiza o peso restante de um filamento."""
        filament = db.session.get(Filament, filament_id)
        if filament:
            filament.remaining_g = remaining_g
            db.session.commit()
        return filament

    @staticmethod
    def log_usage(
        filament_id: int, amount_g: float, notes: str | None = None
    ) -> UsageLog:
        """Desconta amount_g do filamento e regista UsageLog na mesma transação."""
        if amount_g <= 0:
            raise ValueError("amount_g must be positive")

        filament = db.session.get(Filament, filament_id)
        if filament is None:
            raise LookupError(f"Filament {filament_id} not found")

        current = (
            filament.remaining_g
            if filament.remaining_g is not None
            else filament.weight_g
        )

        if amount_g > current:
            raise InsufficientFilamentError(
                f"amount_g={amount_g} exceeds remaining_g={current}"
            )

        filament.remaining_g = current - amount_g
        log = UsageLog(filament_id=filament_id, amount_g=amount_g, notes=notes)
        db.session.add(log)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return log

    @staticmethod
    def delete_filament(filament_id: int) -> bool:
        """Remove um filamento do catálogo."""
        filament = db.session.get(Filament, filament_id)
        if filament:
            db.session.delete(filament)
            db.session.commit()
            return True
        return False
