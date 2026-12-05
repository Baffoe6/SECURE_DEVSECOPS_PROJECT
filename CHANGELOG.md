# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Structured JSON logging with request correlation IDs
- Rate limiting via Flask-Limiter (Redis-backed in production)
- OpenAPI 3.0 specification at `/openapi.json`
- Readiness probe endpoint at `/ready`
- Gunicorn WSGI server with multi-stage Dockerfile
- Makefile for unified developer workflow
- Pre-commit hooks (ruff, bandit, gitleaks, hadolint)
- Dependabot automated dependency updates
- SARIF upload to GitHub Security tab
- SLSA provenance attestation on release
- GHCR image publishing workflow
- Release and deploy GitHub Actions workflows
- OPA/Conftest policy-as-code for Kubernetes
- PodDisruptionBudget, RBAC, ExternalSecret manifests
- Terraform skeleton for cloud infrastructure
- Nginx reverse proxy with TLS in docker-compose
- Prometheus alerting rules
- Operational runbook and incident response docs
- DevSecOps maturity model documentation

## [1.0.0] - 2026-06-07

### Added
- Flask application with security headers and input validation
- pytest test suite
- Bandit, pip-audit, Gitleaks, Trivy CI integration
- SonarCloud, OWASP ZAP, Checkov, Syft, Cosign
- Kubernetes manifests and Helm chart
- Prometheus metrics and Grafana dashboard
- Enterprise security architecture documentation

[Unreleased]: https://github.com/your-org/secure-devsecops-pipeline/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/your-org/secure-devsecops-pipeline/releases/tag/v1.0.0
