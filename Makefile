.PHONY: install dev test-backend test-frontend lint-backend build-frontend check clean

install:
	cd services/api && uv sync
	npm ci --prefix apps/desktop

dev:
	@set -e; \
	(cd services/api && uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000) & api_pid=$$!; \
	trap 'kill $$api_pid' INT TERM EXIT; \
	npm run dev --prefix apps/desktop

test-backend:
	cd services/api && uv run pytest

test-frontend:
	npm run test --prefix apps/desktop
	npm run typecheck --prefix apps/desktop

lint-backend:
	cd services/api && uv run ruff check .

build-frontend:
	npm run build --prefix apps/desktop

check: test-backend lint-backend test-frontend build-frontend

clean:
	rm -rf apps/desktop/dist services/api/.pytest_cache services/api/.ruff_cache
