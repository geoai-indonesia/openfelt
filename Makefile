# OpenFelt — developer command surface.
# `make up` is the one-command local stack (OF-S1-1). Other targets wrap the
# per-app toolchains so the agent and contributors use consistent commands.

COMPOSE := docker compose -f infra/docker-compose.yml

.DEFAULT_GOAL := help
.PHONY: help up down logs ps seed migrate revision \
        install web-dev api-dev worker-dev \
        test web-test api-test lint typecheck fmt clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

## ---- One-command local stack (OF-S1-1) ----
up: ## Bring up the full stack (web, api, worker, postgis, redis, minio)
	$(COMPOSE) up --build

down: ## Stop the stack and remove containers
	$(COMPOSE) down

logs: ## Tail logs for all services
	$(COMPOSE) logs -f

ps: ## Show running services
	$(COMPOSE) ps

## ---- Database ----
migrate: ## Apply DB migrations (alembic upgrade head)
	$(COMPOSE) run --rm api alembic upgrade head

revision: ## Create a new migration: make revision m="message"
	$(COMPOSE) run --rm api alembic revision --autogenerate -m "$(m)"

seed: ## Load demo users + sample dataset
	$(COMPOSE) run --rm api python -m app.seed

## ---- Local (non-docker) dev ----
install: ## Install web + api deps locally (pnpm + uv)
	pnpm install
	cd apps/api && uv sync

web-dev: ## Run the web app (Vite) on :5173
	pnpm --filter @openfelt/web dev

api-dev: ## Run the API (uvicorn) on :8000 with reload
	cd apps/api && uv run uvicorn app.main:app --reload --port 8000

worker-dev: ## Run the worker locally
	cd apps/worker && uv run python -m worker.main

## ---- Quality gates ----
test: api-test worker-test web-test ## Run all tests

api-test: ## Run API tests (sqlite unit + ephemeral-PostGIS integration)
	cd apps/api && uv run pytest

worker-test: ## Run worker tests (ingest parsing/reprojection)
	cd apps/worker && uv run pytest

web-test: ## Run web tests
	pnpm --filter @openfelt/web test

lint: ## Lint everything (ruff + eslint)
	cd apps/api && uv run ruff check .
	pnpm lint

typecheck: ## Type-check (mypy + tsc)
	cd apps/api && uv run mypy app
	pnpm typecheck

fmt: ## Format code (ruff format + prettier)
	cd apps/api && uv run ruff format .
	pnpm format

clean: ## Remove build artifacts and caches
	rm -rf apps/web/dist apps/web/node_modules node_modules packages/*/dist
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type d -name .venv -prune -exec rm -rf {} +
