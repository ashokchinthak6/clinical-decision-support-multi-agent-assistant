.PHONY: install api mcp frontend lint test check

install:
	cd backend && uv sync --all-groups
	cd frontend && npm install

api:
	cd backend && uv run uvicorn app.main:app --reload --port 8000

mcp:
	cd backend && uv run python -m app.mcp_server

frontend:
	cd frontend && npm run dev

lint:
	cd backend && uv run ruff check .

test:
	cd backend && uv run pytest

check: lint test
	cd frontend && npm run build
