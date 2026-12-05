# Contributing to Secure DevSecOps Pipeline

Thank you for contributing. This project follows enterprise DevSecOps practices — please read this guide before submitting changes.

## Development Setup

```bash
git clone https://github.com/your-org/secure-devsecops-pipeline.git
cd secure-devsecops-pipeline
make install
make pre-commit
```

## Workflow

1. Fork the repository and create a feature branch from `develop`
2. Make changes following existing code conventions
3. Run the full local validation pipeline:

   ```bash
   make all
   ```

4. Submit a pull request using the PR template

## Code Standards

| Area | Standard |
|------|----------|
| Python | PEP 8 via `ruff` |
| Security | Bandit clean at `-ll` severity |
| Tests | pytest with meaningful coverage |
| Dependencies | Exact version pins only |
| Secrets | Never commit — use `.env` locally |

## Security Requirements

- All user input must be validated server-side
- Security headers must remain on all HTTP responses
- New endpoints require threat model review for significant changes
- Container images must run as non-root
- IaC changes must pass Checkov and Conftest policy tests

## Commit Messages

Use conventional commits:

```
feat: add rate limiting to validation endpoint
fix: correct host header validation for probes
docs: update security architecture diagram
ci: upload SARIF reports to GitHub Security
```

## Reporting Vulnerabilities

See [SECURITY.md](SECURITY.md) — do not open public issues for security findings.

## Code Review

All PRs require:

- Passing CI pipeline (all jobs green)
- CODEOWNERS approval for protected paths
- Security checklist completed in PR template
