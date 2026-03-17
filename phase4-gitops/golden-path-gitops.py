#!/usr/bin/env python3
"""
Phase 4: Golden Path — GitOps edition
Same validation as Phase 3. One change:
  BEFORE: manifest → kubectl apply  (you are the source of truth)
  NOW:    manifest → git push       (Git is the source of truth, ArgoCD deploys)
"""
import sys
import re
import subprocess
import yaml
from pathlib import Path
from datetime import datetime

# ── Reuse same TEMPLATE and ENV_DEFAULTS from phase3 ─────────────────────────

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
        readinessProbe:
          httpGet:
            path: /
            port: 80
          initialDelaySeconds: 5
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

ENV_DEFAULTS = {
    "dev":     {"replicas": 1, "mem_request": "64Mi",  "mem_limit": "128Mi", "cpu_request": "50m",  "cpu_limit": "100m"},
    "staging": {"replicas": 2, "mem_request": "128Mi", "mem_limit": "256Mi", "cpu_request": "100m", "cpu_limit": "200m"},
    "prod":    {"replicas": 3, "mem_request": "256Mi", "mem_limit": "512Mi", "cpu_request": "200m", "cpu_limit": "500m"},
}

APPS_DIR = Path(__file__).parent.parent / "apps"

# ── Validation (identical to phase3) ─────────────────────────────────────────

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

# ── The ONE thing that changed from phase3 ───────────────────────────────────

def git_push(app_name, manifest):
    """Write manifest to apps/<app-name>/ and push. ArgoCD does the rest."""
    app_dir = APPS_DIR / app_name
    app_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = app_dir / "manifest.yaml"

    # Add timestamp so every run produces a real new commit
    timestamped_manifest = manifest + f"\n# deployed: {datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
    manifest_path.write_text(timestamped_manifest)

    print(f"📁 Written: {manifest_path.relative_to(Path(__file__).parent.parent)}\n")

    cmds = [
        ["git", "add", str(manifest_path)],
        ["git", "commit", "-m", f"chore: deploy {app_name} via golden path"],
        ["git", "push"],
    ]

    for cmd in cmds:
        result = subprocess.run(cmd, capture_output=True, text=True)

        # git commit exits with code 1 when nothing to commit — handle gracefully
        if cmd[1] == "commit" and result.returncode == 1 and "nothing to commit" in result.stdout:
            print(f"  ✓ git commit (no changes — already up to date)")
            continue

        if result.returncode != 0:
            print(f"❌ Failed: {' '.join(cmd)}\n{result.stderr}")
            sys.exit(1)

        print(f"  ✓ {' '.join(cmd)}")

    print(f"\n✅ Pushed to Git.")
    print(f"🔄 ArgoCD will detect the change and sync automatically.")
    print(f"👉 Open ArgoCD UI to watch it happen.")

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 golden-path-gitops.py <config.yaml>")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        config = yaml.safe_load(f)

    print(f"\n🔍 Validating: {sys.argv[1]}\n")
    errors = validate(config)
    if errors:
        print("Validation FAILED:\n")
        for e in errors:
            print(f"  {e}")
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

    git_push(config["name"], manifest)

if __name__ == "__main__":
    main()