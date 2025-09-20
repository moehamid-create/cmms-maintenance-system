# CMMS System Makefile
.PHONY: help install dev prod test clean lint format type-check migrate loaddata createsuperuser shell

# Default target
help: ## Show this help message
	@echo "CMMS System - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Development Commands
install: ## Install development dependencies
	pip install -r requirements/dev.txt
	pre-commit install

dev: ## Start development environment
	docker-compose up -d postgres redis
	python manage.py migrate
	python manage.py runserver

dev-full: ## Start full development environment with all services
	docker-compose up -d
	python manage.py migrate
	python manage.py runserver

# Production Commands
prod: ## Start production environment
	docker-compose -f docker-compose.yml up -d

prod-build: ## Build production images
	docker-compose build

# Database Commands
migrate: ## Run database migrations
	python manage.py migrate

makemigrations: ## Create new migrations
	python manage.py makemigrations

loaddata: ## Load sample data
	python manage.py loaddata fixtures/sample_data.json

createsuperuser: ## Create superuser account
	python manage.py createsuperuser

shell: ## Open Django shell
	python manage.py shell

dbshell: ## Open database shell
	python manage.py dbshell

# Testing Commands
test: ## Run all tests
	pytest

test-cov: ## Run tests with coverage
	pytest --cov=apps --cov-report=html --cov-report=term-missing

test-watch: ## Run tests in watch mode
	pytest-watch

# Code Quality Commands
lint: ## Run linting
	flake8 apps/
	black --check apps/
	isort --check-only apps/

format: ## Format code
	black apps/
	isort apps/

type-check: ## Run type checking
	mypy apps/

quality: format lint type-check ## Run all code quality checks

# Celery Commands
celery-worker: ## Start Celery worker
	celery -A cmms_project worker -l info

celery-beat: ## Start Celery beat scheduler
	celery -A cmms_project beat -l info

celery-flower: ## Start Celery Flower monitoring
	celery -A cmms_project flower

# Docker Commands
docker-build: ## Build Docker images
	docker-compose build

docker-up: ## Start Docker services
	docker-compose up -d

docker-down: ## Stop Docker services
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-shell: ## Open shell in web container
	docker-compose exec web bash

docker-db: ## Open database shell in container
	docker-compose exec postgres psql -U cmms_user -d cmms

# Cleanup Commands
clean: ## Clean up temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .coverage htmlcov/ .pytest_cache/ .mypy_cache/

clean-docker: ## Clean up Docker resources
	docker-compose down -v
	docker system prune -f

# Setup Commands
setup: install migrate loaddata createsuperuser ## Complete development setup

setup-docker: docker-build docker-up migrate loaddata createsuperuser ## Complete Docker setup

# Documentation Commands
docs: ## Generate API documentation
	python manage.py spectacular --file schema.yml

docs-serve: ## Serve documentation locally
	python -m http.server 8001 --directory docs/

# Security Commands
security-check: ## Run security checks
	safety check
	bandit -r apps/

# Backup Commands
backup-db: ## Backup database
	docker-compose exec postgres pg_dump -U cmms_user cmms > backup_$(shell date +%Y%m%d_%H%M%S).sql

restore-db: ## Restore database from backup
	@echo "Usage: make restore-db BACKUP_FILE=backup_file.sql"
	docker-compose exec -T postgres psql -U cmms_user cmms < $(BACKUP_FILE)

# Monitoring Commands
health-check: ## Check application health
	curl -f http://localhost:8000/health/ || exit 1

monitor: ## Monitor application logs
	docker-compose logs -f web worker beat

# Development Utilities
reset-db: ## Reset database (WARNING: This will delete all data)
	docker-compose down -v
	docker-compose up -d postgres redis
	sleep 5
	python manage.py migrate
	python manage.py loaddata fixtures/sample_data.json
	python manage.py createsuperuser

seed-data: ## Seed database with sample data
	python manage.py loaddata fixtures/sample_data.json

# Environment Commands
env-dev: ## Set development environment
	export DJANGO_SETTINGS_MODULE=cmms_project.settings.development

env-prod: ## Set production environment
	export DJANGO_SETTINGS_MODULE=cmms_project.settings.production

env-test: ## Set test environment
	export DJANGO_SETTINGS_MODULE=cmms_project.settings.test

# Quick Commands
quick-start: setup dev ## Quick start for new developers

quick-test: test-cov ## Quick test with coverage

quick-format: format lint ## Quick code formatting and linting

# Help
help-dev: ## Show development help
	@echo "Development Workflow:"
	@echo "1. make setup          # Initial setup"
	@echo "2. make dev            # Start development server"
	@echo "3. make test           # Run tests"
	@echo "4. make format         # Format code"
	@echo "5. make quality        # Run all quality checks"

help-docker: ## Show Docker help
	@echo "Docker Commands:"
	@echo "1. make docker-build   # Build images"
	@echo "2. make docker-up      # Start services"
	@echo "3. make docker-logs    # View logs"
	@echo "4. make docker-shell   # Open shell"
	@echo "5. make docker-down    # Stop services"
