from __future__ import annotations

import os

from dotenv import load_dotenv
from flask import Flask

from app.storage.models import db

load_dotenv()


def create_app(test_config: dict | None = None) -> Flask:
    """Flask application factory."""
    app = Flask(__name__, instance_relative_config=True)

    # Configuração base
    database_url = os.environ.get("DATABASE_URL", "sqlite:///data/filament.db")

    # Garante que o caminho da base de dados existe se for SQLite
    if database_url.startswith("sqlite:///"):
        db_path = database_url.replace("sqlite:///", "")
        if db_path.startswith("/"):
            # Caminho absoluto
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        else:
            # Caminho relativo ao root do projeto ou instance path?
            # Por padrão o Flask-SQLAlchemy trata relativo ao app.root_path ou instance_path.
            pass

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.from_mapping(test_config)

    # Inicializa extensões
    db.init_app(app)

    @app.route("/")
    def index() -> str:
        return "Filament Catalog API"

    @app.route("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.route("/api/filaments")
    def list_filaments() -> list[dict]:
        from app.services.filament_service import FilamentService

        filaments = FilamentService.list_all()
        return [
            {
                "id": f.id,
                "name": f.name,
                "brand": f.brand,
                "type": f.material_type,
                "color": f.color,
                "weight_g": f.weight_g,
                "remaining_g": f.remaining_g,
            }
            for f in filaments
        ]

    return app


# Alias para o Flask encontrar a app automaticamente
app = create_app()
