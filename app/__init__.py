from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, send_from_directory
from flask_wtf.csrf import CSRFProtect

from app.api import api_bp
from app.storage.models import db

load_dotenv()

csrf = CSRFProtect()


def create_app(test_config: dict | None = None) -> Flask:
    """Flask application factory."""
    app = Flask(__name__, instance_relative_config=True)

    database_url = os.environ.get("DATABASE_URL", "sqlite:///data/filament.db")

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.from_mapping(test_config)

    uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if uri.startswith("sqlite:///") and uri != "sqlite:///:memory:":
        db_path = uri.replace("sqlite:///", "")
        if db_path.startswith("/"):
            try:
                os.makedirs(os.path.dirname(db_path), exist_ok=True)
            except PermissionError:
                pass

    db.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(api_bp)
    csrf.exempt(api_bp)

    if not app.config.get("TESTING"):
        with app.app_context():
            db.create_all()

    spa_dist = Path(app.root_path) / "static" / "dist"

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/")
    @app.get("/<path:path>")
    def spa(path: str = ""):
        if path and (spa_dist / path).is_file():
            return send_from_directory(spa_dist, path)
        index = spa_dist / "index.html"
        if index.is_file():
            return send_from_directory(spa_dist, "index.html")
        return (
            "SPA not built. Run `npm install && npm run build` in web/.",
            200,
            {"Content-Type": "text/plain"},
        )

    return app
