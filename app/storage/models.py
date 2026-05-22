from __future__ import annotations

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


class Filament(db.Model):
    __tablename__ = "filaments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(db.String(100))
    brand: Mapped[str | None] = mapped_column(db.String(100))
    material_type: Mapped[str | None] = mapped_column(db.String(50))  # PLA, PETG, etc.
    color: Mapped[str | None] = mapped_column(db.String(50))
    weight_g: Mapped[float] = mapped_column(db.Float, default=1000.0)
    remaining_g: Mapped[float | None] = mapped_column(db.Float)
    nozzle_temp: Mapped[int | None] = mapped_column(db.Integer)
    bed_temp: Mapped[int | None] = mapped_column(db.Integer)
    notes: Mapped[str | None] = mapped_column(db.Text)

    def __repr__(self) -> str:
        return f"<Filament {self.name}>"


class UsageLog(db.Model):
    __tablename__ = "usage_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    filament_id: Mapped[int] = mapped_column(
        ForeignKey("filaments.id"), index=True
    )
    amount_g: Mapped[float] = mapped_column(db.Float)
    timestamp: Mapped[datetime] = mapped_column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )
    notes: Mapped[str | None] = mapped_column(db.Text)

    def __repr__(self) -> str:
        return f"<UsageLog filament_id={self.filament_id} amount_g={self.amount_g}>"
