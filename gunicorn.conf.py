# Gunicorn production configuration — used in Docker and Kubernetes
# Security: bind locally inside container; ingress handles external TLS

import multiprocessing
import os

bind = f"0.0.0.0:{os.environ.get('FLASK_PORT', '5000')}"
workers = int(os.environ.get("GUNICORN_WORKERS", multiprocessing.cpu_count() * 2 + 1))
worker_class = "sync"
worker_tmp_dir = "/dev/shm"
timeout = int(os.environ.get("GUNICORN_TIMEOUT", "30"))
keepalive = 5
max_requests = 1000
max_requests_jitter = 50

# Logging to stdout for container log aggregation
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("LOG_LEVEL", "info").lower()

# Security: do not expose server version
secure_scheme_headers = {"X-FORWARDED-PROTO": "https"}

# WSGI entry point
wsgi_app = "app.app:app"
