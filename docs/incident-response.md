# Incident Response Playbook

## Severity Classification

| Level | Criteria | Response Time | Examples |
|-------|----------|---------------|----------|
| P1 — Critical | Service down, data breach | 15 min | Active exploitation, credential leak |
| P2 — High | Degraded service, vuln exploit | 1 hour | High CVE in production, 5xx spike |
| P3 — Medium | Non-critical vulnerability | 24 hours | Medium CVE, failed security scan |
| P4 — Low | Best-practice deviation | 1 week | Low-severity lint finding |

## Response Workflow

```mermaid
flowchart TD
    DETECT[Detection] --> TRIAGE[Triage & Classify]
    TRIAGE --> CONTAIN[Contain]
    CONTAIN --> ERADICATE[Eradicate]
    ERADICATE --> RECOVER[Recover]
    RECOVER --> REVIEW[Post-Incident Review]
```

## Phase 1 — Detection

Sources:
- Prometheus alerts (`monitoring/prometheus/alerts.yml`)
- GitHub Security tab (SARIF findings)
- Gitleaks / Dependabot notifications
- User reports via SECURITY.md process

## Phase 2 — Containment

### Application Compromise

```bash
# Scale to zero
kubectl scale deployment secure-devsecops-pipeline -n secure-devsecops --replicas=0

# Block ingress
kubectl patch networkpolicy secure-devsecops-pipeline -n secure-devsecops --type merge ...
```

### Credential Leak

1. Rotate `SECRET_KEY` in secrets manager
2. Update Kubernetes secret / ExternalSecret
3. Rolling restart: `kubectl rollout restart deployment/...`
4. Revoke leaked tokens in identity provider

### Container Vulnerability (Critical CVE)

1. Check SBOM: `reports/sbom.spdx.json`
2. Update dependency pin in `requirements.txt`
3. Rebuild and re-scan via CI pipeline
4. Deploy patched image via Helm

## Phase 3 — Eradication

- Remove malicious code / artifacts
- Patch vulnerable dependencies
- Update IaC policies if misconfiguration found
- Re-run full security pipeline before redeployment

## Phase 4 — Recovery

1. Deploy verified clean image
2. Confirm health/ready probes passing
3. Validate metrics normal in Grafana
4. Gradual traffic restoration

## Phase 5 — Post-Incident Review

Document within 48 hours:
- Timeline of events
- Root cause analysis
- Controls that failed / succeeded
- Action items with owners and deadlines
- Threat model updates if needed

## Communication Templates

### Internal Notification

```
INCIDENT [P1/P2/P3]: Secure DevSecOps Pipeline
Status: Investigating / Contained / Resolved
Impact: [description]
Actions: [current steps]
Next update: [time]
```

## Evidence Preservation

- Export CI artifacts before retention expiry
- Snapshot container images: `docker save ...`
- Preserve logs: `kubectl logs ... > incident-logs.txt`
- Save SARIF reports from GitHub Security tab
