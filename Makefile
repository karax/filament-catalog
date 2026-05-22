.PHONY: help dev test lint format check tree clean

help:
	@echo "Comandos disponíveis:"
	@echo "  make dev      - executa a CLI"
	@echo "  make test     - roda testes"
	@echo "  make lint     - roda ruff check"
	@echo "  make format   - formata com ruff"
	@echo "  make check    - lint + testes"
	@echo "  make tree     - mostra árvore do projeto"
	@echo "  make clean    - limpa caches locais"

dev:
	uv run python -m app.cli hello Estela

test:
	UV_LINK_MODE=copy uv run pytest -q

lint:
	UV_LINK_MODE=copy uv run ruff check .

format:
	UV_LINK_MODE=copy uv run ruff format .

check: lint test

tree:
	tree -a -I ".venv|.git|__pycache__|.pytest_cache|.ruff_cache|.cache" -L 4 .

clean:
	rm -rf .pytest_cache .ruff_cache
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
