# Current State

Projeto recém-criado pelo gerador `~/dev/_scripts/new_project.py`.

Estado atual:
- Flask app factory em `app/__init__.py`.
- Base de dados SQLite com SQLAlchemy em `app/storage/models.py`.
- Serviço de negócio para filamentos em `app/services/filament_service.py`.
- CLI atualizada em `app/cli.py` com comandos:
  - `db-init`: inicializa a base de dados.
  - `add`: adiciona um filamento.
  - `list-all`: lista filamentos numa tabela formatada.
  - `status`: verifica ligação à base de dados.
  - `version`: mostra a versão.
- API REST básica com endpoint `/api/filaments` (JSON).
- Dockerfile e compose.yaml configurados para rodar a app Flask.
