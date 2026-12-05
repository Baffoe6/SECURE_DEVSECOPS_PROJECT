# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

We take the security of the Secure DevSecOps Pipeline project seriously. If you discover a security vulnerability, please report it responsibly.

### How to Report

1. **Do not** open a public GitHub issue for security vulnerabilities.
2. Email the maintainers with:
   - A description of the vulnerability
   - Steps to reproduce the issue
   - Potential impact assessment
   - Any suggested remediation (optional)
3. Allow up to **72 hours** for an initial response.

### What to Expect

| Timeline | Action |
|----------|--------|
| 72 hours | Acknowledgement of your report |
| 7 days | Initial assessment and severity classification |
| 30 days | Fix developed, tested, and released (target) |

### Severity Classification

| Severity | Description | Example |
|----------|-------------|---------|
| **Critical** | Remote code execution, secret exposure | Hard-coded credentials, container escape |
| **High** | Authentication bypass, data exfiltration | Missing input validation on sensitive endpoints |
| **Medium** | Information disclosure, missing security headers | Verbose error messages in production |
| **Low** | Best-practice deviations with minimal impact | Missing rate limiting |

## Security Controls in This Project

This project implements defence-in-depth security controls:

- **SAST** — Bandit static analysis in CI
- **Dependency scanning** — pip-audit with pinned dependencies
- **Secret scanning** — Gitleaks on every push and pull request
- **Container scanning** — Trivy on built Docker images
- **Secure defaults** — Non-root containers, security headers, environment-driven configuration

See [docs/security-controls.md](docs/security-controls.md) for the full control catalogue.

## Secure Development Guidelines

### For Contributors

- Never commit secrets, API keys, or credentials
- Pin all dependency versions in `app/requirements.txt`
- Run security scans locally before pushing:

  ```bash
  bandit -r app/
  pip-audit -r app/requirements.txt
  pytest
  ```

- Follow the input validation patterns demonstrated in `app/app.py`
- Keep the Docker image running as non-root (`appuser`)

### For Operators

- Set `SECRET_KEY` via a secrets manager — never use the docker-compose default in production
- Configure `ALLOWED_HOSTS` for your deployment domain
- Keep base images and dependencies updated
- Review Trivy and pip-audit reports after every CI run

## Security Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | System design and CI/CD flow |
| [Threat Model](docs/threat-model.md) | Assets, threats, and mitigations |
| [Security Controls](docs/security-controls.md) | Detailed control implementation |
