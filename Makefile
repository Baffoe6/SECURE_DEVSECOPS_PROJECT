# DevSecOps Makefile — unified developer and CI interface

.PHONY: help install test test-cov lint format security-scan docker-build docker-up docker-down \
        helm-lint helm-template k8s-apply k8s-delete clean all

PYTHON ?= python
PIP ?= pip
IMAGE ?= secure-devsecops-pipeline:latest
HELM_RELEASE ?= devsecops
HELM_NAMESPACE ?= secure-devsecops

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install Python dependencies
	$(PIP) install -r app/requirements.txt
	$(PIP) install pip-audit pre-commit

test: ## Run unit tests
	$(PYTHON) -m pytest tests/ -v

test-cov: ## Run tests with coverage report
	$(PYTHON) -m pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=xml:coverage.xml

lint: ## Run ruff linter and bandit SAST
	$(PYTHON) -m ruff check app/ tests/
	$(PYTHON) -m bandit -r app/ -ll

format: ## Auto-format code with ruff
	$(PYTHON) -m ruff check app/ tests/ --fix
	$(PYTHON) -m ruff format app/ tests/

security-scan: ## Run all local security scans
	mkdir -p reports
	$(PYTHON) -m bandit -r app/ -f json -o reports/bandit-report.json || true
	$(PYTHON) -m pip_audit -r app/requirements.txt --format json -o reports/dependency-report.json || true
	@echo "Security scans complete — see reports/"

pre-commit: ## Install and run pre-commit hooks
	pre-commit install
	pre-commit run --all-files

docker-build: ## Build Docker image
	docker build -t $(IMAGE) .

docker-up: ## Start full stack (app + Prometheus + Grafana)
	docker compose up --build -d

docker-down: ## Stop docker compose stack
	docker compose down

helm-lint: ## Lint Helm chart
	helm lint helm/secure-devsecops-pipeline

helm-template: ## Render Helm templates locally
	helm template $(HELM_RELEASE) helm/secure-devsecops-pipeline --namespace $(HELM_NAMESPACE)

k8s-apply: ## Deploy to Kubernetes
	kubectl apply -f k8s/

k8s-delete: ## Remove Kubernetes resources
	kubectl delete -f k8s/ --ignore-not-found

clean: ## Remove caches and generated reports
	rm -rf .pytest_cache __pycache__ app/__pycache__ tests/__pycache__ .ruff_cache
	rm -f coverage.xml .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

all: install lint test-cov security-scan docker-build ## Full local validation pipeline
