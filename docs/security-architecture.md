# Enterprise Security Architecture

This document describes the enterprise-grade security architecture for the **Secure DevSecOps Pipeline** project, covering defence-in-depth controls across the software development lifecycle, runtime environment, and observability stack.

## Executive Summary

The architecture implements a **shift-left security model** where vulnerabilities are detected as early as possible in the pipeline, combined with **runtime hardening** and **continuous monitoring**. Supply-chain integrity is enforced through SBOM generation and cryptographic container signing.

## Security Architecture Diagram

```mermaid
flowchart TB
    subgraph DevZone["Development Zone"]
        DEV[Developer]
        IDE[IDE + Pre-commit Hooks]
        GIT[Git Repository]
    end

    subgraph CICDZone["CI/CD Security Zone — GitHub Actions"]
        direction TB
        TEST[Unit Tests<br/>pytest]
        SONAR[SonarCloud<br/>Quality Gate]
        SAST[Bandit SAST]
        SCA[pip-audit SCA]
        SECRETS[Gitleaks<br/>Secret Scan]
        CHECKOV[Checkov<br/>K8s + Helm IaC]
        BUILD[Docker Build<br/>Non-root Image]
        SBOM[Syft SBOM<br/>SPDX JSON]
        SIGN[Cosign<br/>Keyless Signing]
        TRIVY[Trivy<br/>Image Scan]
        ZAP[OWASP ZAP<br/>DAST]
        REPORTS[(Security Reports<br/>reports/)]
    end

    subgraph RegistryZone["Artifact Registry"]
        IMG[Signed Container Image]
        SBOMSTORE[SBOM Artifact]
        REKOR[Sigstore Rekor<br/>Transparency Log]
    end

    subgraph RuntimeZone["Kubernetes Runtime Zone"]
        direction TB
        NS[Namespace<br/>Pod Security: Restricted]
        DEPLOY[Deployment<br/>Non-root · Read-only FS]
        NETPOL[NetworkPolicy<br/>Least Privilege]
        SVC[ClusterIP Service]
        ING[Ingress + TLS]
        HPA[HPA Autoscaling]
    end

    subgraph ObservabilityZone["Observability Zone"]
        PROM[Prometheus<br/>Metrics Scrape]
        GRAF[Grafana<br/>Security Dashboard]
        SM[ServiceMonitor]
    end

    subgraph AppZone["Application Security Layer"]
        APP[Flask Application]
        HEADERS[Security Headers]
        VALID[Input Validation]
        METRICS[/metrics Endpoint]
        HEALTH[/health Probe]
    end

    DEV --> IDE --> GIT
    GIT -->|Push / PR| TEST
    TEST --> SONAR --> SAST --> SCA --> SECRETS --> CHECKOV
    CHECKOV --> BUILD --> SBOM --> TRIVY --> SIGN
    SIGN --> ZAP
    SAST & SCA & CHECKOV & TRIVY & ZAP --> REPORTS
    BUILD --> IMG
    SBOM --> SBOMSTORE
    SIGN --> REKOR

    IMG --> DEPLOY
    DEPLOY --> APP
    APP --> HEADERS & VALID & METRICS & HEALTH
    DEPLOY --> NETPOL --> SVC --> ING
    DEPLOY --> HPA
    SM --> PROM --> GRAF
    METRICS --> SM
```

## Defence-in-Depth Layers

```mermaid
flowchart LR
    subgraph L1["Layer 1 — Prevent"]
        P1[Secure Coding Standards]
        P2[Dependency Pinning]
        P3[IaC Policy Enforcement]
        P4[Secret Prevention]
    end

    subgraph L2["Layer 2 — Detect"]
        D1[SAST — Bandit + SonarCloud]
        D2[SCA — pip-audit]
        D3[DAST — OWASP ZAP]
        D4[Container Scan — Trivy]
        D5[IaC Scan — Checkov]
    end

    subgraph L3["Layer 3 — Respond"]
        R1[Pipeline Gates]
        R2[Security Reports]
        R3[Artifact Retention]
        R4[Quality Gates]
    end

    subgraph L4["Layer 4 — Recover / Assure"]
        A1[SBOM — Syft]
        A2[Cosign Signing]
        A3[Rekor Transparency Log]
        A4[Runtime Monitoring]
    end

    L1 --> L2 --> L3 --> L4
```

## Component Security Matrix

| Component | Security Control | Tool / Implementation | Maturity Level |
|-----------|-----------------|----------------------|----------------|
| Source Code | SAST + quality gate | Bandit, SonarCloud | Enterprise |
| Dependencies | CVE scanning + pinning | pip-audit, requirements.txt | Enterprise |
| Secrets | Git history scanning | Gitleaks | Enterprise |
| IaC | Policy-as-code | Checkov (K8s + Helm) | Enterprise |
| Container Build | Minimal image, non-root | Dockerfile | Enterprise |
| Container Scan | CVE detection | Trivy | Enterprise |
| SBOM | Supply-chain transparency | Syft (SPDX JSON) | Enterprise |
| Signing | Integrity attestation | Cosign (keyless) | Enterprise |
| DAST | Runtime vulnerability scan | OWASP ZAP | Enterprise |
| Runtime | Pod security, network policy | Kubernetes + NetworkPolicy | Enterprise |
| Observability | Metrics + dashboards | Prometheus + Grafana | Enterprise |

## CI/CD Security Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant SA as Static Analysis Job
    participant SC as Supply Chain Job
    participant DAST as DAST Job
    participant Sig as Sigstore

    Dev->>GH: Push / Pull Request
    GH->>SA: Trigger static-analysis job
    SA->>SA: pytest → Bandit → pip-audit
    SA->>SA: Gitleaks → SonarCloud → Checkov
    SA->>GH: Pass / Fail

    GH->>SC: Trigger build-supply-chain job
    SC->>SC: Docker Build → Trivy Scan
    SC->>SC: Syft SBOM Generation
    SC->>Sig: Cosign Keyless Sign
    Sig-->>SC: Rekor Transparency Entry
    SC->>GH: Upload artifacts

    GH->>DAST: Trigger dast job
    DAST->>DAST: Start container
    DAST->>DAST: OWASP ZAP Baseline Scan
    DAST->>GH: Upload ZAP report
```

## Runtime Architecture

```mermaid
flowchart TB
    subgraph K8sCluster["Kubernetes Cluster"]
        subgraph NS["Namespace: secure-devsecops"]
            ING[Ingress<br/>TLS Termination]
            SVC[Service :80]
            POD1[Pod — appuser UID 1001]
            POD2[Pod — appuser UID 1001]
            NP[NetworkPolicy]
            HPA[HPA 2-10 replicas]
        end

        subgraph MON["Namespace: monitoring"]
            SM[ServiceMonitor]
            PROM[Prometheus]
            GRAF[Grafana Dashboard]
        end
    end

    USER[External User] -->|HTTPS| ING
    ING --> SVC
    SVC --> POD1 & POD2
    NP -.->|Restricts| POD1 & POD2
    HPA -.->|Scales| POD1 & POD2
    SM -->|/metrics scrape| POD1 & POD2
    SM --> PROM --> GRAF
```

## Supply Chain Security

### SBOM (Software Bill of Materials)

Syft generates an SPDX JSON SBOM for every built container image, documenting:

- Operating system packages in the base image
- Python packages from `requirements.txt`
- File system components and their versions

Output: `reports/sbom.spdx.json`

### Container Signing

Cosign provides keyless signing via Sigstore:

1. Ephemeral key pair generated during CI
2. Image digest signed and recorded in Rekor transparency log
3. Consumers can verify with: `cosign verify secure-devsecops-pipeline:latest`

```bash
# Verify a signed image
cosign verify \
  --certificate-identity-regexp="https://github.com/YOUR-ORG/secure-devsecops-pipeline/.github/workflows/devsecops-pipeline.yml@*" \
  --certificate-oidc-issuer="https://token.actions.githubusercontent.com" \
  secure-devsecops-pipeline:latest
```

## Observability & Security Monitoring

| Metric | Prometheus Name | Purpose |
|--------|----------------|---------|
| Request rate | `http_requests_total` | Detect traffic anomalies |
| Latency | `http_request_duration_seconds` | SLA / performance monitoring |
| Error rate | `http_requests_total{status=~"4..\|5.."}` | Security incident detection |
| App metadata | `app_info_total` | Version tracking |

Grafana dashboard: `monitoring/grafana/dashboards/devsecops-security.json`

Access locally: `http://localhost:3000` (default credentials in docker-compose)

## Trust Boundaries

```mermaid
flowchart TB
    subgraph Untrusted["Untrusted Zone"]
        INTERNET[Internet / External Users]
    end

    subgraph DMZ["DMZ — Ingress"]
        INGRESS[Ingress Controller + WAF]
    end

    subgraph Trusted["Trusted Zone — K8s Cluster"]
        APPPODS[Application Pods]
        MONITORING[Monitoring Stack]
    end

    subgraph Secure["Secure Zone — CI/CD"]
        GHA[GitHub Actions]
        ARTIFACTS[Signed Artifacts + SBOM]
    end

    INTERNET -->|HTTPS only| INGRESS
    INGRESS --> APPPODS
    MONITORING -->|/metrics scrape| APPPODS
    GHA -->|Deploy signed image| APPPODS
    GHA --> ARTIFACTS
```

## Compliance Mapping

| Framework | Controls Implemented |
|-----------|---------------------|
| **NIST SSDF (SP 800-218)** | PW.7 (review), PW.8 (test), PO.3 (archive), PS.2 (protect) |
| **SLSA Level 2+** | Build service, signed provenance, SBOM |
| **OWASP CI/CD Top 10** | C1 (dependency chain), C5 (credential exposure), C6 (insufficient SBOM) |
| **CIS Kubernetes Benchmark** | Non-root pods, network policies, resource limits |
| **CIS Docker Benchmark** | Non-root user, minimal image, read-only filesystem |
| **EO 14028** | SBOM generation, vulnerability scanning |

## Required GitHub Secrets

| Secret | Purpose | Required |
|--------|---------|----------|
| `SONAR_TOKEN` | SonarCloud authentication | Recommended |
| `GITHUB_TOKEN` | Auto-provided — SonarCloud, Gitleaks | Auto |

## Deployment Paths

### Raw Kubernetes Manifests

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml      # Replace secret values first
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/networkpolicy.yaml
kubectl apply -f k8s/hpa.yaml
kubectl apply -f k8s/servicemonitor.yaml
kubectl apply -f k8s/ingress.yaml
```

### Helm Chart

```bash
helm install devsecops ./helm/secure-devsecops-pipeline \
  --namespace secure-devsecops \
  --create-namespace \
  --set secrets.secretKey="$(openssl rand -hex 32)"
```

## Related Documentation

- [Architecture Overview](architecture.md)
- [Threat Model](threat-model.md)
- [Security Controls Catalogue](security-controls.md)
