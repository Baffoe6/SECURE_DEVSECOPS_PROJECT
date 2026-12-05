# Security Controls

This document catalogues the security controls implemented in the Secure DevSecOps Pipeline project, mapped to CI/CD stages and industry frameworks (OWASP, CIS Docker Benchmark, NIST SSDF).

## Control Overview

```mermaid
flowchart LR
    subgraph Prevent
        PIN[Dependency Pinning]
        HEADERS[Security Headers]
        NONROOT[Non-Root Container]
    end

    subgraph Detect
        SAST[Bandit SAST]
        DEPS[pip-audit]
        SECRETS[Gitleaks]
        TRIVY[Trivy]
    end

    subgraph Respond
        REPORTS[JSON Reports]
        ARTIFACTS[CI Artifacts]
        GATES[Pipeline Gates]
    end

    PIN --> DEPS
    HEADERS --> SAST
    NONROOT --> TRIVY
    SAST --> REPORTS
    DEPS --> REPORTS
    SECRETS --> GATES
    TRIVY --> ARTIFACTS
```

---

## SAST — Static Application Security Testing

### Tool: Bandit

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — after unit tests |
| **Scope** | `app/` Python source code |
| **Output** | `reports/bandit-report.json`, `reports/bandit-report.txt` |
| **Gate** | Fails on medium and higher severity (`-ll`) |

### What Bandit Detects

- Hard-coded passwords and API keys
- Use of insecure functions (`eval`, `exec`, `pickle`)
- SQL injection patterns
- Weak cryptography usage
- Flask debug mode in production contexts

### Configuration

```bash
bandit -r app/ -f json -o reports/bandit-report.json
bandit -r app/ -ll   # enforce severity gate
```

### Application-Level SAST Complements

- Application factory pattern for explicit configuration
- No use of `eval()` or dynamic code execution
- Input validation with regex and length checks
- Environment variables for all sensitive configuration

---

## Dependency Scanning

### Tool: pip-audit

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — after Bandit |
| **Scope** | `app/requirements.txt` |
| **Output** | `reports/dependency-report.json` |
| **Database** | OSV (Open Source Vulnerabilities) |

### Dependency Pinning Policy

All runtime and development dependencies use **exact version pins**:

```
Flask==3.1.0
Werkzeug==3.1.3
pytest==8.3.4
bandit==1.8.2
```

### Rationale

- Prevents unexpected transitive updates during `pip install`
- Enables reproducible builds across developer machines and CI
- Allows precise CVE impact assessment per version

### Configuration

```bash
pip-audit -r app/requirements.txt --format json --output reports/dependency-report.json
```

---

## Secret Scanning

### Tool: Gitleaks

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — after dependency scan |
| **Scope** | Full Git history (`fetch-depth: 0`) |
| **Action** | `gitleaks/gitleaks-action@v2` |
| **Gate** | Fails pipeline on detected secrets |

### Protected Secret Types

- AWS access keys and secret keys
- GitHub personal access tokens
- Private keys (RSA, EC, PEM)
- Database connection strings with credentials
- Generic high-entropy strings matching secret patterns

### Developer Guidelines

- Never commit `.env` files (listed in `.gitignore`)
- Use GitHub Encrypted Secrets for CI credentials
- Use environment variables or secrets managers in production

---

## Container Scanning

### Tool: Trivy

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — after Docker build |
| **Scope** | Built container image |
| **Output** | `reports/trivy-report.json` |
| **Severity Filter** | CRITICAL, HIGH |

### Dockerfile Security Controls

| Control | Implementation |
|---------|---------------|
| Minimal base image | `python:3.12-slim` |
| Non-root execution | `USER appuser` (UID 1001) |
| No shell login | `/usr/sbin/nologin` |
| No pip cache | `PIP_NO_CACHE_DIR=1` |
| No bytecode | `PYTHONDONTWRITEBYTECODE=1` |
| Health check | `HEALTHCHECK` against `/health` |

### Docker Compose Hardening

| Control | Implementation |
|---------|---------------|
| Read-only filesystem | `read_only: true` |
| Capability dropping | `cap_drop: [ALL]` |
| No privilege escalation | `no-new-privileges:true` |
| Temporary writable space | `tmpfs: /tmp` (64 MB) |

### Configuration

```bash
trivy image --format json --output reports/trivy-report.json secure-devsecops-pipeline:latest
```

---

## CI/CD Security

### GitHub Actions Hardening

| Control | Implementation |
|---------|---------------|
| Least-privilege permissions | `contents: read`, `security-events: write` |
| Pinned action versions | `@v4`, `@v5`, `@0.28.0` |
| No secret echo | Secrets referenced via `${{ secrets.* }}` only |
| Artifact retention | 30-day limit on security reports |
| Full history for Gitleaks | `fetch-depth: 0` on checkout |

### Pipeline Stage Order

Security scanning follows the **shift-left** principle — cheapest checks run first:

1. Unit tests (functional correctness)
2. Bandit SAST (source code)
3. pip-audit (dependencies)
4. Gitleaks (secrets)
5. Docker build (artifact creation)
6. Trivy (container image)
7. Report upload (evidence collection)

### Workflow Triggers

- Push to `main`, `master`, `develop`
- Pull requests to protected branches
- Manual dispatch (`workflow_dispatch`)

---

## Application Security Controls

### Secure Flask Configuration

| Setting | Production Value | Rationale |
|---------|-----------------|-----------|
| `FLASK_DEBUG` | `false` | Prevents stack trace leakage |
| `SECRET_KEY` | Environment variable | No hard-coded session keys |
| `PROPAGATE_EXCEPTIONS` | `false` (when debug off) | Generic error responses |

### Security Headers

Applied to every HTTP response via `@app.after_request`:

| Header | Value | Purpose |
|--------|-------|---------|
| `X-Content-Type-Options` | `nosniff` | Prevent MIME sniffing |
| `X-Frame-Options` | `DENY` | Prevent clickjacking |
| `X-XSS-Protection` | `1; mode=block` | Legacy XSS filter |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Limit referrer leakage |
| `Content-Security-Policy` | `default-src 'self'` | Restrict resource loading |
| `Permissions-Policy` | Restrict geolocation, mic, camera | Disable unused APIs |

### Input Validation

The `/validate?email=` endpoint demonstrates:

- Required field validation
- Maximum length enforcement (254 characters)
- Regular expression format validation
- Normalisation (strip whitespace, lowercase)
- HTTP 400 responses for invalid input

### Host Header Validation

Requests with Host headers not in `ALLOWED_HOSTS` receive HTTP 400, mitigating virtual-host cache poisoning attacks.

---

## Future Security Controls (Placeholders)

> **Update:** All previously planned enterprise controls are now implemented.
> See [security-architecture.md](security-architecture.md) for the full enterprise architecture.

| Tool | Category | Implementation |
|------|----------|----------------|
| **SonarCloud** | SAST + Code Quality | `sonar-project.properties`, CI workflow |
| **OWASP ZAP** | DAST | `.zap/rules.tsv`, CI dast job |
| **Syft** | SBOM | CI → `reports/sbom.spdx.json` |
| **Cosign** | Container Signing | Keyless Sigstore signing in CI |
| **Checkov** | IaC Scanning | `k8s/` and `helm/` in CI |
| **Kubernetes** | Runtime Orchestration | `k8s/` manifests with Pod Security Standards |
| **Prometheus** | Metrics | `GET /metrics`, ServiceMonitor |
| **Grafana** | Dashboards | `monitoring/grafana/dashboards/devsecops-security.json` |
| **Helm** | Package Management | `helm/secure-devsecops-pipeline/` |

---

## Enterprise Controls (Implemented)

### SonarCloud — Centralised Code Quality

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — static-analysis job |
| **Config** | `sonar-project.properties` |
| **Gate** | Quality gate wait enabled |
| **Secret** | `SONAR_TOKEN` in GitHub Secrets |

### OWASP ZAP — Dynamic Application Security Testing

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — dast job |
| **Target** | Running container at `http://localhost:5000` |
| **Output** | `reports/zap-report.json` |
| **Rules** | `.zap/rules.tsv` (expected header findings suppressed) |

### Syft — SBOM Generation

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — build-supply-chain job |
| **Format** | SPDX JSON |
| **Output** | `reports/sbom.spdx.json` |

### Cosign — Container Signing

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — after Docker build |
| **Method** | Keyless signing via Sigstore |
| **Verification** | `cosign verify secure-devsecops-pipeline:latest` |

### Checkov — Infrastructure as Code

| Property | Value |
|----------|-------|
| **Stage** | CI/CD — static-analysis job |
| **Scope** | `k8s/` (kubernetes), `helm/` (helm) |
| **Output** | `checkov-k8s-report.json`, `checkov-helm-report.json` |

### Prometheus — Runtime Metrics

| Property | Value |
|----------|-------|
| **Endpoint** | `GET /metrics` |
| **Metrics** | `http_requests_total`, `http_request_duration_seconds`, `app_info_total` |
| **K8s** | ServiceMonitor in `k8s/servicemonitor.yaml` |

### Grafana — Security Dashboard

| Property | Value |
|----------|-------|
| **Dashboard** | `monitoring/grafana/dashboards/devsecops-security.json` |
| **Panels** | Request rate, latency p50/p95, error counts, status distribution |
| **Local access** | http://localhost:3000 via docker-compose |

---

## Compliance Mapping

| Framework | Relevant Controls |
|-----------|------------------|
| **OWASP Top 10** | Input validation, security headers, dependency scanning |
| **OWASP CI/CD Top 10** | Secret scanning, pinned dependencies, least-privilege pipeline |
| **CIS Docker Benchmark** | Non-root user, minimal image, read-only filesystem |
| **NIST SSDF (SP 800-218)** | SAST, dependency analysis, automated testing |
| **SLSA Level 1+** | Build automation, provenance via Git SHA tags |
| **SLSA Level 2+** | SBOM (Syft), signed artifacts (Cosign) |
| **EO 14028** | SBOM generation, vulnerability scanning |
