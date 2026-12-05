# DevSecOps Maturity Model

This project targets **Level 4 — Optimized** on the OWASP Software Assurance Maturity Model (SAMM) and **Level 3+ SLSA** supply-chain maturity.

## Maturity Assessment

| Domain | Level | Status | Evidence |
|--------|-------|--------|----------|
| **Secure Design** | 3 | ✅ | Threat model, security architecture, OPA policies |
| **Secure Implementation** | 3 | ✅ | Bandit, SonarCloud, ruff, pre-commit hooks |
| **Secure Deployment** | 3 | ✅ | Checkov, Conftest, hardened K8s manifests |
| **Secure Testing** | 3 | ✅ | pytest + coverage, OWASP ZAP DAST |
| **Secure Release** | 3 | ✅ | Cosign signing, SLSA provenance, GHCR |
| **Secure Operations** | 3 | ✅ | Prometheus alerts, Grafana, runbook |
| **Supply Chain** | 3 | ✅ | Syft SBOM (SPDX + CycloneDX), Dependabot |
| **Governance** | 2 | ✅ | CODEOWNERS, PR templates, CONTRIBUTING.md |

## Capability Matrix

```mermaid
quadrantChart
    title DevSecOps Capability Maturity
    x-axis Low Automation --> High Automation
    y-axis Low Coverage --> High Coverage
    quadrant-1 Optimize
    quadrant-2 Automate
    quadrant-3 Initial
    quadrant-4 Define
    SAST: [0.85, 0.90]
    SCA: [0.80, 0.85]
    DAST: [0.75, 0.80]
    Secret Scan: [0.90, 0.95]
    IaC Scan: [0.85, 0.85]
    Container Scan: [0.85, 0.90]
    SBOM: [0.80, 0.85]
    Signing: [0.75, 0.80]
    Monitoring: [0.70, 0.75]
    Policy as Code: [0.70, 0.70]
```

## Tool Coverage Map

| SDLC Phase | Tools | Automated |
|------------|-------|-----------|
| Pre-commit | ruff, bandit, gitleaks, hadolint | ✅ |
| Build | pytest, coverage, SonarCloud | ✅ |
| Package | pip-audit, Syft SBOM | ✅ |
| Container | Trivy, Hadolint, Cosign | ✅ |
| Deploy | Checkov, Conftest, Helm | ✅ |
| Runtime | ZAP DAST, Prometheus, Grafana | ✅ |
| Release | SLSA provenance, GitHub Release | ✅ |
| Operate | Alerting rules, runbook, incident response | ✅ |

## SLSA Level Assessment

| Requirement | SLSA L1 | SLSA L2 | SLSA L3 |
|-------------|---------|---------|---------|
| Scripted build | ✅ | ✅ | ✅ |
| Version control | ✅ | ✅ | ✅ |
| Build service | ✅ | ✅ | ✅ |
| Provenance generation | — | ✅ | ✅ |
| Provenance authenticated | — | ✅ | ✅ |
| Non-falsifiable provenance | — | — | ✅ |

Current target: **SLSA Build Level 2** (provenance via slsa-github-generator)

## Roadmap to Level 5

| Enhancement | Maturity Impact |
|-------------|----------------|
| DefectDojo centralised findings | Governance → Level 3 |
| Falco runtime threat detection | Operations → Level 4 |
| OPA Gatekeeper admission control | Deployment → Level 4 |
| mTLS service mesh (Istio/Linkerd) | Operations → Level 4 |
| Automated penetration testing | Testing → Level 4 |
| SOC 2 / ISO 27001 control mapping | Governance → Level 3 |

## Metrics & KPIs

| KPI | Target | Measurement |
|-----|--------|-------------|
| Mean time to detect (MTTD) | < 5 min | Prometheus alert latency |
| Mean time to remediate (MTTR) | < 4 hours | Incident tracker |
| Pipeline success rate | > 95% | GitHub Actions |
| Critical CVE in production | 0 | Trivy + pip-audit |
| Secret leaks | 0 | Gitleaks |
| Test coverage | > 80% | pytest-cov |
| SBOM coverage | 100% releases | Syft artifacts |
