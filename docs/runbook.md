# Operational Runbook — Secure DevSecOps Pipeline

## Service Overview

| Property | Value |
|----------|-------|
| Application | Secure DevSecOps Pipeline |
| Language | Python 3.12 / Flask / Gunicorn |
| Port | 5000 (HTTP) |
| Health | `GET /health` (liveness) |
| Ready | `GET /ready` (readiness) |
| Metrics | `GET /metrics` (Prometheus) |

## Common Operations

### Check Application Health

```bash
curl -s http://localhost:5000/health | jq .
curl -s http://localhost:5000/ready | jq .
```

### View Metrics

```bash
curl -s http://localhost:5000/metrics | head -20
```

### Kubernetes Status

```bash
kubectl get pods -n secure-devsecops -l app.kubernetes.io/name=secure-devsecops-pipeline
kubectl logs -n secure-devsecops -l app.kubernetes.io/name=secure-devsecops-pipeline --tail=100
kubectl describe hpa -n secure-devsecops secure-devsecops-pipeline
```

### Helm Rollback

```bash
helm history devsecops -n secure-devsecops
helm rollback devsecops <REVISION> -n secure-devsecops
```

### Scale Manually

```bash
kubectl scale deployment secure-devsecops-pipeline -n secure-devsecops --replicas=5
```

## Alert Response

| Alert | Severity | Action |
|-------|----------|--------|
| `HighErrorRate` | Critical | Check logs, recent deployments, rollback if needed |
| `HighLatencyP95` | Warning | Check HPA, resource limits, downstream dependencies |
| `ApplicationDown` | Critical | Verify pods, endpoints, NetworkPolicy, Prometheus scrape config |
| `RateLimitExceeded` | Warning | Investigate source IPs, consider WAF rules |

## Deployment Procedure

1. Verify CI pipeline green on target commit
2. Confirm Cosign signature: `cosign verify <image>`
3. Review Trivy scan — no unresolved CRITICAL CVEs
4. Deploy via Helm: `helm upgrade --install ...`
5. Verify rollout: `kubectl rollout status ...`
6. Smoke test: `/health`, `/ready`, `/metrics`
7. Monitor Grafana dashboard for 15 minutes

## Log Investigation

Logs are JSON-formatted. Filter by request ID:

```bash
kubectl logs -n secure-devsecops -l app.kubernetes.io/name=secure-devsecops-pipeline \
  | jq 'select(.request_id=="CORRELATION-ID")'
```

## Contacts

| Role | Contact |
|------|---------|
| DevSecOps On-call | devsecops-oncall@example.com |
| Platform Team | platform@example.com |
| Security Team | security@example.com |
