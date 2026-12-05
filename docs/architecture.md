# Architecture

This document describes the architecture of the **Secure DevSecOps Pipeline** project — a reference implementation that embeds security controls throughout the software development lifecycle for a Python Flask web application.

## Architecture Diagram

```mermaid
flowchart TB
    subgraph Developers
        DEV[Developer Workstation]
        IDE[IDE / Git Client]
    end

    subgraph SourceControl["GitHub Repository"]
        REPO[Source Code]
        PR[Pull Requests]
        WF[GitHub Actions Workflow]
    end

    subgraph CICD["CI/CD Pipeline"]
        TEST[Unit Tests<br/>pytest]
        SAST[Bandit SAST]
        DEPS[pip-audit]
        SECRETS[Gitleaks]
        BUILD[Docker Build]
        TRIVY[Trivy Scan]
        REPORTS[Security Reports]
    end

    subgraph Runtime["Container Runtime"]
        IMG[Docker Image<br/>python:3.12-slim]
        APP[Flask Application]
        HEALTH[/health endpoint]
    end

    subgraph Enterprise["Enterprise Controls"]
        SONAR[SonarCloud]
        ZAP[OWASP ZAP DAST]
        CHECKOV[Checkov IaC]
        SBOM[Syft SBOM]
        COSIGN[Cosign Signing]
        K8S[Kubernetes + Helm]
        PROM[Prometheus]
        GRAF[Grafana]
    end

    DEV --> IDE --> REPO
    REPO --> PR --> WF
    WF --> TEST --> SAST --> DEPS --> SECRETS --> BUILD --> TRIVY --> REPORTS
    WF --> SONAR & CHECKOV & SBOM & COSIGN & ZAP
    BUILD --> IMG --> APP
    APP --> HEALTH
    IMG --> K8S
    K8S --> PROM --> GRAF
```

> For the full enterprise security architecture diagram, see [security-architecture.md](security-architecture.md).

## Component Description

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Web Application** | Python 3.12, Flask 3.x | REST API with health, version, and validation endpoints |
| **Unit Tests** | pytest | Automated functional verification before deployment |
| **SAST** | Bandit | Static analysis for insecure Python patterns |
| **Dependency Scanning** | pip-audit | CVE detection in third-party packages |
| **Secret Scanning** | Gitleaks | Detection of hard-coded credentials in Git history |
| **Containerization** | Docker | Reproducible, isolated runtime environment |
| **Container Scanning** | Trivy | OS and application vulnerability scanning in images |
| **CI/CD Orchestration** | GitHub Actions | Automated pipeline triggered on push and pull request |
| **Security Reports** | JSON artifacts | Machine-readable output stored in `reports/` |

### Application Layer

The Flask application follows the **application factory pattern** (`create_app()`), enabling:

- Environment-driven configuration (no hard-coded secrets)
- Security headers on every HTTP response
- Host-header validation to mitigate virtual-host attacks
- Server-side input validation (demonstrated on `/validate`)

### Container Layer

The Docker image is built from `python:3.12-slim` and runs as a dedicated non-root user (`appuser`, UID 1001). The container exposes port 5000 and includes a built-in `HEALTHCHECK` against `/health`.

### Security Reporting Layer

Scan results are written to the `reports/` directory:

| Report | Tool | Format |
|--------|------|--------|
| `bandit-report.json` | Bandit | JSON |
| `dependency-report.json` | pip-audit | JSON |
| `trivy-report.json` | Trivy | JSON |

Reports are uploaded as GitHub Actions artifacts with a 30-day retention policy.

## CI/CD Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant GA as GitHub Actions
    participant Tools as Security Tools
    participant Docker as Docker Engine

    Dev->>GH: Push / Pull Request
    GH->>GA: Trigger workflow
    GA->>GA: Checkout code
    GA->>GA: Setup Python 3.12
    GA->>GA: Install dependencies
    GA->>GA: Run pytest
    GA->>Tools: Bandit SAST scan
    GA->>Tools: pip-audit dependency scan
    GA->>Tools: Gitleaks secret scan
    GA->>Docker: Build container image
    GA->>Tools: Trivy image scan
    GA->>GH: Upload security reports (artifacts)
    GA->>GH: Pass / Fail pipeline
```

### Pipeline Gates

1. **Unit tests must pass** — functional correctness is verified first.
2. **Bandit high-severity findings fail the build** — `-ll` flag enforces medium+ severity gate.
3. **pip-audit reports vulnerabilities** — findings are recorded; teams can add `--strict` to fail on CVEs.
4. **Gitleaks blocks committed secrets** — prevents credential leakage.
5. **Trivy scans the built image** — container vulnerabilities are assessed before deployment.

## Deployment Topology (Local)

```
┌─────────────────────────────────────────┐
│  Host Machine                           │
│  ┌───────────────────────────────────┐  │
│  │  Docker Container                 │  │
│  │  User: appuser (non-root)         │  │
│  │  Port: 5000                       │  │
│  │  ┌─────────────────────────────┐  │  │
│  │  │  Flask Application          │  │  │
│  │  │  GET /  /health  /version   │  │  │
│  │  └─────────────────────────────┘  │  │
│  └───────────────────────────────────┘  │
│         ▲                               │
│         │ localhost:5000                │
└─────────┴───────────────────────────────┘
```

## Future Architecture Extensions

All enterprise integrations are now implemented. See:

- [security-architecture.md](security-architecture.md) — Enterprise security architecture
- [../k8s/](../k8s/) — Kubernetes manifests
- [../helm/secure-devsecops-pipeline/](../helm/secure-devsecops-pipeline/) — Helm chart
- [../monitoring/](../monitoring/) — Prometheus + Grafana stack
