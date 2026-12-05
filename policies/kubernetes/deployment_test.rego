package kubernetes

test_deny_root_container {
    deny["Container 'web' must set runAsNonRoot: true"] with input as {
        "kind": "Deployment",
        "spec": {
            "template": {
                "spec": {
                    "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
                    "containers": [{"name": "web", "image": "app:1.0.0"}]
                }
            }
        }
    }
}

test_allow_compliant_deployment {
    count(deny) == 0 with input as {
        "kind": "Deployment",
        "spec": {
            "template": {
                "spec": {
                    "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
                    "containers": [{
                        "name": "web",
                        "image": "app:1.0.0",
                        "securityContext": {"runAsNonRoot": true},
                        "resources": {"limits": {"cpu": "500m", "memory": "256Mi"}}
                    }]
                }
            }
        }
    }
}

test_deny_latest_tag {
    deny["Container 'web' must not use :latest tag in production"] with input as {
        "kind": "Deployment",
        "spec": {
            "template": {
                "spec": {
                    "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
                    "containers": [{
                        "name": "web",
                        "image": "app:latest",
                        "securityContext": {"runAsNonRoot": true},
                        "resources": {"limits": {"cpu": "500m"}}
                    }]
                }
            }
        }
    }
}
