# Secure DevSecOps Pipeline — MAXIMIZED

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Hardened-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![GitHub Actions](https://img.shields.io/badge/CI%2FCD-Automated-2088FF?logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![SonarCloud](https://img.shields.io/badge/SonarCloud-Enabled-4E9BCD?logo=sonarqube&logoColor=white)](https://sonarcloud.io/)
[![Cosign](https://img.shields.io/badge/Cosign-Signed-0066CC?logo=sigstore&logoColor=white)](https://docs.sigstore.dev/)
[![SLSA](https://img.shields.io/badge/SLSA-Level_2-4CAF50)](https://slsa.dev/)
[![Coverage](https://img.shields.io/badge/Coverage-pytest--cov-yellow)](https://pytest-cov.readthedocs.io/)

**Maximum-maturity** enterprise DevSecOps reference — shift-left security, supply-chain integrity, policy-as-code, Kubernetes deployment, and full observability.

---

## Capability Overview

| Pillar | Capabilities |
|--------|-------------|
| **Application** | Flask + Gunicorn, rate limiting, JSON logging, OpenAPI, security headers |
| **Testing** | pytest (20+ tests), coverage gates, integration tests |
| **SAST/Quality** | Bandit, SonarCloud, Ruff, Hadolint |
| **SCA** | pip-audit, Dependabot |
| **DAST** | OWASP ZAP baseline |
| **Secrets** | Gitleaks, pre-commit hooks |
| **IaC** | Checkov, Conftest/OPA policies |
| **Supply Chain** | Syft SBOM (SPDX + CycloneDX), Cosign, SLSA provenance |
| **Container** | Multi-stage Dockerfile, Trivy, GHCR publish |
| **Orchestration** | K8s manifests, Helm, Terraform (EKS) |
| **Observability** | Prometheus metrics, Grafana dashboard, alerting rules |
| **Operations** | Runbook, incident response playbook, maturity model |
| **Governance** | CODEOWNERS, PR templates, CONTRIBUTING, CHANGELOG |

---

## Quick Start

```bash
make install          # Install dependencies
make all              # Full local validation pipeline
make docker-up        # App + Prometheus + Grafana
make helm-template    # Render K8s manifests
```

| Service | URL |
|---------|-----|
| API | http://localhost:5000 |
| OpenAPI | http://localhost:5000/openapi.json |
| Metrics | http://localhost:5000/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

---

## Project Structure

```
secure-devsecops-pipeline/
├── app/                    # Flask application + metrics + limiter + logging
├── tests/                  # Unit + integration tests
├── k8s/                    # Kubernetes manifests (PDB, RBAC, ExternalSecret)
├── helm/                   # Helm chart
├── terraform/              # EKS infrastructure skeleton
├── policies/               # OPA/Conftest Rego policies
├── monitoring/             # Prometheus alerts + Grafana dashboard
├── nginx/                  # Reverse proxy with TLS
├── docs/                   # Architecture, threat model, runbook, maturity model
├── .github/workflows/      # CI/CD, release, deploy
├── Makefile                # Unified developer interface
├── .pre-commit-config.yaml # Local security hooks
└── gunicorn.conf.py        # Production WSGI config
```

---

## CI/CD Workflows

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `devsecops-pipeline.yml` | Push / PR | Full security pipeline + SARIF upload |
| `release.yml` | Tag `v*.*.*` | GitHub Release + Cosign + SLSA provenance |
| `deploy.yml` | Manual | Helm deploy to staging/production |

### Pipeline Jobs

```
static-analysis ──► build-supply-chain ──► dast ──► summary
     │                     │
  ruff/coverage         Trivy/Syft
  bandit→SARIF          Cosign sign
  hadolint→SARIF        GHCR push
  checkov→SARIF         CycloneDX SBOM
  conftest/OPA
  SonarCloud
  gitleaks
```

SARIF reports appear in **GitHub → Security → Code scanning**.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Application status |
| GET | `/health` | Liveness probe |
| GET | `/ready` | Readiness probe |
| GET | `/version` | Semantic version |
| GET | `/metrics` | Prometheus metrics |
| GET | `/validate?email=` | Input validation |
| GET | `/openapi.json` | OpenAPI 3.0 spec |

---

## Kubernetes & Helm

```bash
# Raw manifests
kubectl apply -f k8s/

# Helm
helm install devsecops ./helm/secure-devsecops-pipeline \
  --namespace secure-devsecops --create-namespace \
  --set secrets.secretKey="$(openssl rand -hex 32)"

# Terraform (EKS)
cd terraform && terraform init && terraform plan
```

---

## Security Documentation

| Document | Description |
|----------|-------------|
| [Security Architecture](docs/security-architecture.md) | Enterprise architecture diagrams |
| [Threat Model](docs/threat-model.md) | STRIDE analysis |
| [Security Controls](docs/security-controls.md) | Control catalogue |
| [Maturity Model](docs/maturity-model.md) | SAMM / SLSA assessment |
| [Runbook](docs/runbook.md) | Operational procedures |
| [Incident Response](docs/incident-response.md) | Security incident playbook |
| [OpenAPI Spec](docs/openapi.yaml) | API documentation |

---

## Developer Workflow

```bash
# Pre-commit hooks
make pre-commit

# Lint + test + scan
make lint && make test-cov && make security-scan

# Policy validation
conftest test k8s/deployment.yaml -p policies/kubernetes
```

---

## GitHub Secrets

| Secret | Required For |
|--------|-------------|
| `SONAR_TOKEN` | SonarCloud quality gate |
| `GITHUB_TOKEN` | Auto-provided (GHCR, SARIF, Gitleaks) |

---

## License

[MIT License](LICENSE) · [Contributing](CONTRIBUTING.md) · [Security Policy](SECURITY.md)
