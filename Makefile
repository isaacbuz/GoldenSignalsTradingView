.PHONY: help install backend frontend test lint format docker-up docker-down clean

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install all dependencies
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
	cd frontend && npm install

backend: ## Start backend server
	cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000

frontend: ## Start frontend dev server
	cd frontend && npm run dev

test-backend: ## Run backend tests
	cd backend && source .venv/bin/activate && pytest

test-frontend: ## Run frontend tests
	cd frontend && npm test

test: test-backend test-frontend ## Run all tests

lint-backend: ## Lint backend code
	cd backend && source .venv/bin/activate && ruff check .

lint-frontend: ## Lint frontend code
	cd frontend && npm run lint

lint: lint-backend lint-frontend ## Lint all code

format-backend: ## Format backend code
	cd backend && source .venv/bin/activate && ruff format .

format: format-backend ## Format all code

docker-up: ## Start services with Docker Compose
	docker compose up

docker-down: ## Stop Docker Compose services
	docker compose down

clean: ## Clean build artifacts and caches
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -r {} + 2>/dev/null || true
	find . -type d -name node_modules -exec rm -r {} + 2>/dev/null || true
	find . -type d -name .next -exec rm -r {} + 2>/dev/null || true
	rm -rf backend/.venv frontend/.next frontend/out 2>/dev/null || true

