# Threat Model

This document provides a structured threat model for the Secure DevSecOps Pipeline project, following an asset-centric approach aligned with STRIDE methodology.

## Scope

| In Scope | Out of Scope |
|----------|--------------|
| Flask REST API (`/`, `/health`, `/version`, `/validate`) | Third-party SaaS integrations (future) |
| Docker container runtime | Production Kubernetes cluster (future) |
| GitHub Actions CI/CD pipeline | End-user authentication / authorisation |
| Source code repository | Physical infrastructure |

## Assets

| Asset | Classification | Description |
|-------|---------------|-------------|
| **Application Source Code** | Internal | Python Flask application and test suite |
| **Container Image** | Internal | Docker image deployed to runtime environments |
| **CI/CD Pipeline Configuration** | Confidential | GitHub Actions workflow and secrets |
| **Dependency Manifest** | Internal | `app/requirements.txt` with pinned versions |
| **Security Scan Reports** | Internal | Bandit, pip-audit, Trivy JSON reports |
| **Environment Secrets** | Confidential | `SECRET_KEY`, API tokens, registry credentials |
| **Git Repository History** | Internal | Full commit history including branches |

## Threat Actors

| Actor | Motivation | Capability |
|-------|-----------|------------|
| External attacker | Data theft, service disruption | Network access, automated scanning |
| Malicious insider | Credential exfiltration, code tampering | Repository write access |
| Supply-chain adversary | Inject vulnerable/malicious dependencies | Publish compromised packages |
| CI/CD attacker | Pipeline poisoning, secret theft | Compromised Actions runner or secrets |

## Attack Surface

```mermaid
flowchart LR
    subgraph External
        HTTP[HTTP API :5000]
        GIT[Git Push / PR]
    end

    subgraph Application
        ROUTES[Flask Routes]
        HEADERS[Security Headers]
        VALIDATION[Input Validation]
    end

    subgraph Pipeline
        ACTIONS[GitHub Actions]
        DOCKER[Docker Build]
        DEPS[PyPI Dependencies]
    end

    HTTP --> ROUTES
    GIT --> ACTIONS
    ACTIONS --> DOCKER
    ACTIONS --> DEPS
    ROUTES --> VALIDATION
    ROUTES --> HEADERS
```

### Entry Points

1. **HTTP endpoints** — `/`, `/health`, `/version`, `/validate`
2. **Git repository** — push, pull request, fork PRs
3. **CI/CD pipeline** — workflow triggers, third-party Actions
4. **Dependency supply chain** — PyPI packages
5. **Container registry** — image pull/push (future)

## Threat Analysis (STRIDE)

| Threat | Category | Description | Likelihood | Impact | Risk |
|--------|----------|-------------|------------|--------|------|
| SQL/command injection via user input | Tampering | Malicious input in query parameters | Low | High | Medium |
| Host header attack | Spoofing | Forged Host header for cache poisoning | Low | Medium | Low |
| Hard-coded secrets in repo | Information Disclosure | Credentials committed to Git | Medium | Critical | High |
| Vulnerable dependency exploit | Elevation of Privilege | Known CVE in pinned package | Medium | High | High |
| Container escape via root process | Elevation of Privilege | Root container enables kernel exploits | Low | Critical | Medium |
| Compromised CI runner | Tampering | Malicious code injected during build | Low | Critical | Medium |
| Missing security headers | Information Disclosure | Browser-side attacks (XSS, clickjacking) | Medium | Medium | Medium |
| Unpinned dependencies | Tampering | Unexpected package version changes | Medium | High | High |

## Risk Assessment Matrix

```
Impact ↑
Critical │  Secrets in repo     Container root
         │  Vulnerable deps
High     │  CI compromise       Supply chain
         │
Medium   │  Missing headers     Host header
         │
Low      │
         └────────────────────────────────→ Likelihood
              Low        Medium       High
```

### Risk Ratings

| Risk Level | Threats | Response |
|------------|---------|----------|
| **Critical** | Committed secrets, root containers | Immediate remediation required |
| **High** | Vulnerable dependencies, unpinned packages | Automated scanning + pipeline gates |
| **Medium** | Missing headers, input validation gaps | Secure defaults + SAST enforcement |
| **Low** | Host header spoofing (local dev) | Configuration hardening |

## Mitigations

### Application Layer

| Threat | Mitigation | Control |
|--------|-----------|---------|
| Injection attacks | Server-side input validation, no dynamic SQL/shell | `/validate` endpoint pattern, Bandit SAST |
| XSS / clickjacking | Security headers on all responses | CSP, X-Frame-Options, X-Content-Type-Options |
| Information disclosure | Debug mode disabled by default | `FLASK_DEBUG=false` |
| Session tampering | Secret key from environment | `SECRET_KEY` env var |
| Host header attacks | Allowlist validation | `ALLOWED_HOSTS` configuration |

### Supply Chain

| Threat | Mitigation | Control |
|--------|-----------|---------|
| Vulnerable dependencies | Automated CVE scanning | pip-audit in CI |
| Dependency confusion | Pinned versions in requirements.txt | Exact version pins |
| Malicious packages | Minimal dependency set | Only Flask + test/scanner tools |

### CI/CD Pipeline

| Threat | Mitigation | Control |
|--------|-----------|---------|
| Secret leakage | Pre-commit and CI secret scanning | Gitleaks |
| Insecure code patterns | Static analysis | Bandit with severity gate |
| Pipeline privilege escalation | Least-privilege workflow permissions | `contents: read` default |
| Tampered artifacts | Immutable build from tagged commits | SHA-based image tags |

### Container Runtime

| Threat | Mitigation | Control |
|--------|-----------|---------|
| Container escape (root) | Non-root user execution | `appuser` UID 1001 |
| Image vulnerabilities | Post-build scanning | Trivy CRITICAL/HIGH scan |
| Privilege escalation | Drop capabilities, no-new-privileges | docker-compose security_opt |
| Writable filesystem abuse | Read-only root filesystem | `read_only: true` in compose |

## Residual Risks

| Risk | Status | Mitigation |
|------|--------|------------|
| DAST coverage gaps | Mitigated | OWASP ZAP baseline scan in CI |
| IaC misconfigurations | Mitigated | Checkov scans on k8s/ and helm/ |
| Runtime monitoring gaps | Mitigated | Prometheus metrics + Grafana dashboard |
| Supply-chain integrity | Mitigated | Syft SBOM + Cosign signing |
| No centralised SAST dashboard | Mitigated | SonarCloud integration |

## Review Schedule

This threat model should be reviewed:

- On every major architectural change
- When new endpoints or integrations are added
- At minimum quarterly for production deployments
