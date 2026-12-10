.PHONY: install run test lint format audit

install:
	uv sync

run:
	uv run flask run

test:
	uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff format .

audit:
	uv run pip-audit
	uv run bandit -r app.py factory.py src admin_tools
