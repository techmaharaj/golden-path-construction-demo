#!/usr/bin/env python3
"""
Phase 3: Golden Path — Validation + Standards + kubectl apply
The logic is the same as Phase 2, but now:
- Config is declarative (YAML file, not CLI args)
- Validation rejects bad inputs before anything is deployed
- Environment-aware defaults (dev/staging/prod)
"""
import sys
import re
import subprocess
import yaml

# ── Manifest template ────────────────────────────────────────────────────────

TEMPLATE = """\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}
  namespace: demo
  labels:
    app: {name}
    team: {team}
    environment: {environment}
    managed-by: platform-golden-path
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: {name}
  template:
    metadata:
      labels:
        app: {name}
        team: {team}
        environment: {environment}
        managed-by: platform-golden-path
    spec:
      containers:
      - name: {name}
        image: {image}
        ports:
        - containerPort: 80
        resources:
          requests:
            memory: "{mem_request}"
            cpu: "{cpu_request}"
          limits:
            memory: "{mem_limit}"
            cpu: "{cpu_limit}"
        livenessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 10
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: {name}-service
  namespace: demo
  labels:
    app: {name}
    team: {team}
    managed-by: platform-golden-path
spec:
  selector:
    app: {name}
  ports:
  - port: 80
    targetPort: 80
"""

# ── Environment-aware defaults ────────────────────────────────────────────────

ENV_DEFAULTS = {
    "dev":     {"replicas": 1, "mem_request": "64Mi",  "mem_limit": "128Mi", "cpu_request": "50m",  "cpu_limit": "100m"},
    "staging": {"replicas": 2, "mem_request": "128Mi", "mem_limit": "256Mi", "cpu_request": "100m", "cpu_limit": "200m"},
    "prod":    {"replicas": 3, "mem_request": "256Mi", "mem_limit": "512Mi", "cpu_request": "200m", "cpu_limit": "500m"},
}

# ── Validation ────────────────────────────────────────────────────────────────

def validate(config):
    errors = []

    for field in ["name", "image", "team"]:
        if not config.get(field):
            errors.append(f"❌ '{field}' is required")

    name = config.get("name", "")
    if name and not re.match(r'^[a-z][a-z0-9-]*$', name):
        errors.append(f"❌ 'name' must be lowercase and DNS-compatible (got: '{name}')")

    image = config.get("image", "")
    if image and (":latest" in image or ":" not in image):
        errors.append(f"❌ 'image' must use a specific version tag, not ':latest' (got: '{image}')")

    env = config.get("environment", "dev")
    if env not in ENV_DEFAULTS:
        errors.append(f"❌ 'environment' must be one of {list(ENV_DEFAULTS.keys())} (got: '{env}')")

    return errors

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 golden-path.py <config.yaml>")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        config = yaml.safe_load(f)

    print(f"\n🔍 Validating: {sys.argv[1]}\n")
    errors = validate(config)

    if errors:
        print("Validation FAILED:\n")
        for e in errors:
            print(f"  {e}")
        print("\n💡 Fix the above and try again.")
        sys.exit(1)

    print("✅ Validation passed!\n")

    env = config.get("environment", "dev")
    manifest = TEMPLATE.format(
        name=config["name"],
        image=config["image"],
        team=config["team"],
        environment=env,
        **ENV_DEFAULTS[env]
    )

    print("📝 Generated manifest:\n")
    print(manifest)

    result = subprocess.run(
        ["kubectl", "apply", "-f", "-"],
        input=manifest.encode(),
        capture_output=True
    )
    if result.returncode == 0:
        print("🚀 Deployed!\n")
        print(result.stdout.decode())
    else:
        print("💥 Deploy failed:\n")
        print(result.stderr.decode())
        sys.exit(1)

if __name__ == "__main__":
    main()