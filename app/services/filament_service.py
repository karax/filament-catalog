from __future__ import annotations

from app.storage.models import Filament, db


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
    def delete_filament(filament_id: int) -> bool:
        """Remove um filamento do catálogo."""
        filament = db.session.get(Filament, filament_id)
        if filament:
            db.session.delete(filament)
            db.session.commit()
            return True
        return False
